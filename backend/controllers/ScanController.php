<?php

declare(strict_types=1);

/**
 * Scan d'un dechet : photo -> service IA -> carte, avec repli sur la correction manuelle.
 * Reprend la validation d'image d'Armand. La photo n'est jamais conservee.
 */
final class ScanController
{
    private const MAX_UPLOAD_SIZE = 10 * 1024 * 1024;
    private const ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp'];

    public function scan(Request $request): Response
    {
        $user = AuthMiddleware::user($request);
        $this->requireConsent($request);
        [$tmp, $mime, $name] = $this->validatedUpload($request);

        $warning = null;
        try {
            $prediction = Services::ai()->predict($tmp, $mime, $name);
        } catch (Throwable $e) {
            // Le parcours doit marcher meme si l'IA est en panne : on passe en choix manuel.
            error_log('[dechetsmasters] service IA : ' . $e->getMessage());
            $prediction = ['label' => 'unavailable', 'confidence' => 0.0, 'slug' => null];
            $warning = 'Le service de reconnaissance est indisponible. Choisis la carte à la main.';
        } finally {
            @unlink($tmp); // RGPD : la photo n'est pas conservee au-dela de l'analyse
        }

        $card = $prediction['slug'] !== null ? Card::findBySlug($prediction['slug']) : null;
        $threshold = self::threshold();
        $confident = $prediction['confidence'] >= $threshold;
        $status = $card === null ? 'unknown' : ($confident ? 'identified' : 'uncertain');

        // Le scan et l'ajout a la collection sont indissociables : tout ou rien
        [$scan, $collection] = Database::transaction(static function () use ($user, $prediction, $status, $card): array {
            $scan = Scan::create(
                (int) $user['id'],
                $prediction['label'],
                $prediction['confidence'],
                $status,
                $card['id'] ?? null,
                $status === 'identified' ? $card['id'] : null,
            );
            $collection = $status === 'identified' ? Collection::add((int) $user['id'], (int) $card['id']) : null;
            return [$scan, $collection];
        });

        $payload = [
            'scan' => [
                'id' => (int) $scan['id'],
                'status' => $status,
                'label' => $prediction['label'],
                'confidence' => $prediction['confidence'],
                'threshold' => $threshold,
            ],
            'card' => $status === 'identified' ? $card : null,
            'suggestion' => $status === 'uncertain' ? $card : null,
            'collection' => $collection,
        ];
        if ($warning !== null) {
            $payload['warning'] = $warning;
        }
        return Response::json($payload, 201);
    }

    /**
     * Correction manuelle : le joueur confirme la suggestion ou choisit une autre carte.
     * @param array<string,string> $params
     */
    public function resolve(Request $request, array $params): Response
    {
        $user = AuthMiddleware::user($request);
        $scan = ctype_digit($params['id']) ? Scan::findForUser((int) $params['id'], (int) $user['id']) : null;
        if ($scan === null) {
            throw new HttpException(404, 'Scan introuvable');
        }

        $slug = $request->body['slug'] ?? null;
        if (!is_string($slug) || $slug === '') {
            throw new HttpException(422, 'Choisis une carte', ['slug' => 'La carte est obligatoire']);
        }
        $card = Card::findBySlug($slug);
        if ($card === null) {
            throw new HttpException(404, 'Carte introuvable');
        }

        $userId = (int) $user['id'];
        $cardId = (int) $card['id'];
        $current = $scan['card_id'] !== null ? (int) $scan['card_id'] : null;
        if ($current === $cardId) { // deja la bonne carte : rien a changer
            return Response::json([
                'scan' => $this->view($scan),
                'card' => $card,
                'collection' => ['isNew' => false, 'quantity' => Collection::quantity($userId, $cardId)],
            ]);
        }

        $status = (int) ($scan['suggested_card_id'] ?? 0) === $cardId ? 'confirmed' : 'corrected';
        // La carte precedente (si le scan en avait une) quitte la collection, la nouvelle y entre
        $collection = Database::transaction(static function () use ($scan, $userId, $cardId, $current, $status): array {
            if ($current !== null) {
                Collection::remove($userId, $current);
            }
            $added = Collection::add($userId, $cardId);
            Scan::resolve((int) $scan['id'], $cardId, $status);
            return $added;
        });

        $scan['status'] = $status;
        return Response::json(['scan' => $this->view($scan), 'card' => $card, 'collection' => $collection]);
    }

    /** Detection brute avec boites (contrat d'origine de l'equipe), reservee aux joueurs connectes. */
    public function detect(Request $request): Response
    {
        AuthMiddleware::user($request);
        [$tmp, $mime, $name] = $this->validatedUpload($request);
        try {
            $categories = isset($request->body['categories']) ? (string) $request->body['categories'] : null;
            return Response::json((new PythonService())->detect($tmp, $mime, $name, $categories));
        } catch (Throwable $error) {
            return Response::json(['error' => $error->getMessage()], 502);
        } finally {
            @unlink($tmp);
        }
    }

    public static function threshold(): float
    {
        $value = Env::get('AI_CONFIDENCE_THRESHOLD', '0.6');
        return is_numeric($value) ? max(0.0, min(1.0, (float) $value)) : 0.6;
    }

    private function requireConsent(Request $request): void
    {
        $consent = $request->body['consent'] ?? null;
        if (!in_array($consent, [true, 'true', '1', 1], true)) {
            throw new HttpException(422, 'Le consentement est obligatoire avant d\'envoyer une photo', [
                'consent' => 'Accepte l\'analyse de ta photo pour continuer',
            ]);
        }
    }

    /** @return array{string,string,string} chemin temporaire, type MIME reel, nom d'origine */
    private function validatedUpload(Request $request): array
    {
        $upload = $request->files['image'] ?? null;
        if (!is_array($upload) || !isset($upload['tmp_name']) || !$this->isUploaded((string) $upload['tmp_name'])) {
            throw new HttpException(400, 'Une image est requise');
        }
        if (($upload['error'] ?? UPLOAD_ERR_OK) !== UPLOAD_ERR_OK) {
            throw new HttpException(400, 'Le téléversement de l’image a échoué');
        }
        if (($upload['size'] ?? 0) > self::MAX_UPLOAD_SIZE) {
            throw new HttpException(413, 'L’image dépasse la taille maximale de 10 Mo');
        }

        $tmp = (string) $upload['tmp_name'];
        // Type deduit du contenu reel, jamais du nom ou du type declare par le navigateur
        $mime = mime_content_type($tmp) ?: 'application/octet-stream';
        if (!in_array($mime, self::ALLOWED_TYPES, true)) {
            @unlink($tmp);
            throw new HttpException(415, 'Formats acceptés : JPEG, PNG et WebP');
        }
        return [$tmp, $mime, (string) ($upload['name'] ?? 'waste.jpg')];
    }

    private function isUploaded(string $path): bool
    {
        // En test, il n'y a pas de vrai envoi HTTP : un fichier local est accepte
        return is_uploaded_file($path) || (Env::get('APP_ENV') === 'test' && is_file($path));
    }

    /**
     * @param array<string,mixed> $scan
     * @return array<string,mixed>
     */
    private function view(array $scan): array
    {
        return [
            'id' => (int) $scan['id'],
            'status' => $scan['status'],
            'label' => $scan['predicted_label'],
            'confidence' => (float) $scan['confidence'],
        ];
    }
}
