<?php

declare(strict_types=1);

/**
 * Scan d'un dechet (code de l'equipe, adapte au nouveau socle : Request / Response).
 * Au Sprint 3 : passage a /predict, mapping vers les cartes, correction manuelle.
 */
final class ScanController
{
    private const MAX_UPLOAD_SIZE = 10 * 1024 * 1024;
    private const ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp'];

    public function scan(Request $request): Response
    {
        $upload = $request->files['image'] ?? null;
        if (!is_array($upload) || !isset($upload['tmp_name']) || !is_uploaded_file($upload['tmp_name'])) {
            return Response::json(['error' => 'Une image est requise'], 400);
        }
        if ($upload['error'] !== UPLOAD_ERR_OK) {
            return Response::json(['error' => 'Le téléversement de l’image a échoué'], 400);
        }
        if ($upload['size'] > self::MAX_UPLOAD_SIZE) {
            return Response::json(['error' => 'L’image dépasse la taille maximale de 10 Mo'], 413);
        }

        $mimeType = mime_content_type($upload['tmp_name']) ?: 'application/octet-stream';
        if (!in_array($mimeType, self::ALLOWED_TYPES, true)) {
            return Response::json(['error' => 'Formats acceptés : JPEG, PNG et WebP'], 415);
        }

        try {
            $categories = isset($request->body['categories']) ? (string) $request->body['categories'] : null;
            $result = (new PythonService())->detect(
                $upload['tmp_name'],
                $mimeType,
                $upload['name'] ?? 'waste.jpg',
                $categories
            );
            return Response::json($result);
        } catch (Throwable $error) {
            return Response::json(['error' => $error->getMessage()], 502);
        }
    }
}
