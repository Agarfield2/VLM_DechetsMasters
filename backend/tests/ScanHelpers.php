<?php

declare(strict_types=1);

/** Aides communes aux tests qui envoient une photo et corrigent un scan. */
trait ScanHelpers
{
    private const PNG = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==';

    /** @return array{string,array<string,mixed>} */
    protected function uploadFile(string $content, string $name = 'photo.png'): array
    {
        $tmp = tempnam(sys_get_temp_dir(), 'dm-test-');
        file_put_contents($tmp, $content);
        return [$tmp, ['image' => ['tmp_name' => $tmp, 'name' => $name, 'error' => UPLOAD_ERR_OK, 'size' => strlen($content)]]];
    }

    /**
     * @param array<string,mixed> $body
     * @return array{int,array<string,mixed>,string} statut, reponse, chemin du fichier temporaire
     */
    protected function scan(?string $token, array $body = ['consent' => 'true'], ?string $content = null, string $name = 'photo.png'): array
    {
        [$tmp, $files] = $this->uploadFile($content ?? base64_decode(self::PNG), $name);
        $headers = $token ? ['authorization' => "Bearer $token"] : [];
        $response = App::handle(new Request('POST', '/api/scan', [], $body, $headers, $files));
        return [$response->status, json_decode(json_encode($response->data), true), $tmp];
    }

    protected function ai(string $label, float $confidence, ?string $slug): FakeAi
    {
        $ai = new FakeAi(['label' => $label, 'confidence' => $confidence, 'slug' => $slug]);
        Services::setAi($ai);
        return $ai;
    }

    protected function scanRow(int $id): array
    {
        return Database::connection()->query("SELECT * FROM scans WHERE id = $id")->fetch();
    }

    /** @return array<string,mixed> */
    protected function resolve(string $token, int $scanId, array $body): array
    {
        $response = App::handle(new Request('POST', "/api/scans/$scanId/resolve", [], $body, ['authorization' => "Bearer $token"]));
        return [$response->status, json_decode(json_encode($response->data), true)];
    }

}
