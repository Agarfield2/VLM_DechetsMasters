<?php

declare(strict_types=1);

/** Client HTTP du service IA Python (FastAPI). Base du code d'Armand, etendue avec /predict. */
class PythonService implements AiClient
{
    private string $baseUrl;
    private int $timeout;

    public function __construct(?string $baseUrl = null, ?int $timeout = null)
    {
        $this->baseUrl = rtrim($baseUrl ?? Env::get('AI_SERVICE_URL', 'http://127.0.0.1:8000'), '/');
        $this->timeout = $timeout ?? (int) Env::get('AI_SERVICE_TIMEOUT', '60');
    }

    /** Contrat Sprint 3 : label, confiance et slug de carte. */
    public function predict(string $file, string $mimeType, string $filename): array
    {
        $result = $this->post('/predict', $file, $mimeType, $filename);
        if (!isset($result['label'], $result['confidence']) || !is_numeric($result['confidence'])) {
            throw new RuntimeException('Réponse inattendue du service de reconnaissance');
        }
        return [
            'label' => (string) $result['label'],
            'confidence' => max(0.0, min(1.0, (float) $result['confidence'])),
            'slug' => isset($result['slug']) && is_string($result['slug']) ? $result['slug'] : null,
        ];
    }

    /** Detection brute avec boites (GroundingDINO), contrat d'origine de l'equipe. */
    public function detect(string $temporaryFile, string $mimeType, string $filename, ?string $categories = null): array
    {
        return $this->post('/detect', $temporaryFile, $mimeType, $filename, $categories);
    }

    /** @return array<string,mixed> */
    private function post(string $endpoint, string $file, string $mimeType, string $filename, ?string $categories = null): array
    {
        if (!is_file($file)) {
            throw new RuntimeException('The uploaded temporary file is unavailable');
        }
        if (!function_exists('curl_init')) {
            throw new RuntimeException('The PHP curl extension is required');
        }

        $fields = ['file' => new CURLFile($file, $mimeType, $filename)];
        if ($categories !== null && trim($categories) !== '') {
            $fields['categories'] = trim($categories);
        }

        $ch = curl_init($this->baseUrl . $endpoint);
        curl_setopt_array($ch, [
            CURLOPT_POST => true,
            CURLOPT_POSTFIELDS => $fields,
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_CONNECTTIMEOUT => 5,
            CURLOPT_TIMEOUT => $this->timeout,
            CURLOPT_HTTPHEADER => ['Accept: application/json'],
        ]);

        $body = curl_exec($ch);
        if ($body === false) {
            $message = curl_error($ch);
            throw new RuntimeException('AI service connection failed: ' . $message);
        }
        $status = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);

        $result = json_decode((string) $body, true);
        if (!is_array($result)) {
            throw new RuntimeException('The AI service returned an invalid response');
        }
        if ($status >= 400) {
            $detail = $result['detail'] ?? 'AI service rejected the image';
            throw new RuntimeException(is_string($detail) ? $detail : 'AI service rejected the image');
        }
        return $result;
    }
}
