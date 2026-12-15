<?php

class PythonService
{
    private string $baseUrl;
    private int $timeout;

    public function __construct(?string $baseUrl = null, ?int $timeout = null)
    {
        $this->baseUrl = rtrim(
            $baseUrl
                ?? (getenv('AI_SERVICE_URL') ?: ($_ENV['AI_SERVICE_URL'] ?? 'http://127.0.0.1:8000')),
            '/'
        );
        $this->timeout = $timeout
            ?? (int) (getenv('AI_SERVICE_TIMEOUT') ?: ($_ENV['AI_SERVICE_TIMEOUT'] ?? 60));
    }

    public function detect(string $temporaryFile, string $mimeType, string $filename, ?string $categories = null): array
    {
        if (!is_file($temporaryFile)) {
            throw new RuntimeException('The uploaded temporary file is unavailable');
        }
        if (!function_exists('curl_init')) {
            throw new RuntimeException('The PHP curl extension is required');
        }

        $fields = [
            'file' => new CURLFile($temporaryFile, $mimeType, $filename),
        ];
        if ($categories !== null && trim($categories) !== '') {
            $fields['categories'] = trim($categories);
        }

        $ch = curl_init($this->baseUrl . '/detect');
        curl_setopt_array($ch, [
            CURLOPT_POST => true,
            CURLOPT_POSTFIELDS => $fields,
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_TIMEOUT => $this->timeout,
            CURLOPT_HTTPHEADER => ['Accept: application/json'],
        ]);

        $body = curl_exec($ch);
        if ($body === false) {
            $message = curl_error($ch);
            curl_close($ch);
            throw new RuntimeException('AI service connection failed: ' . $message);
        }

        $status = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
        curl_close($ch);

        $result = json_decode($body, true);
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