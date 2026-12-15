<?php

declare(strict_types=1);

final class ScanApiTest extends ApiTestCase
{
    private const PNG = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==';

    /** @return array{string,array<string,mixed>} */
    private function uploadFile(string $content, string $name = 'photo.png'): array
    {
        $tmp = tempnam(sys_get_temp_dir(), 'dm-test-');
        file_put_contents($tmp, $content);
        return [$tmp, ['image' => ['tmp_name' => $tmp, 'name' => $name, 'error' => UPLOAD_ERR_OK, 'size' => strlen($content)]]];
    }

    /**
     * @param array<string,mixed> $body
     * @return array{int,array<string,mixed>,string} statut, reponse, chemin du fichier temporaire
     */
    private function scan(?string $token, array $body = ['consent' => 'true'], ?string $content = null, string $name = 'photo.png'): array
    {
        [$tmp, $files] = $this->uploadFile($content ?? base64_decode(self::PNG), $name);
        $headers = $token ? ['authorization' => "Bearer $token"] : [];
        $response = App::handle(new Request('POST', '/api/scan', [], $body, $headers, $files));
        return [$response->status, json_decode(json_encode($response->data), true), $tmp];
    }

    private function ai(string $label, float $confidence, ?string $slug): FakeAi
    {
        $ai = new FakeAi(['label' => $label, 'confidence' => $confidence, 'slug' => $slug]);
        Services::setAi($ai);
        return $ai;
    }

    private function scanRow(int $id): array
    {
        return Database::connection()->query("SELECT * FROM scans WHERE id = $id")->fetch();
    }

    public function testConfidentPredictionIdentifiesTheCard(): void
    {
        [$token] = $this->registerUser();
        $this->ai('plastic bottle', 0.91, 'bouteille-plastique');
        [$status, $data] = $this->scan($token);

        $this->assertSame(201, $status);
        $this->assertSame('identified', $data['scan']['status']);
        $this->assertSame('bouteille-plastique', $data['card']['slug']);
        $this->assertNull($data['suggestion']);
        $row = $this->scanRow($data['scan']['id']);
        $this->assertSame('identified', $row['status']);
        $this->assertNotNull($row['card_id']);
    }

    public function testLowConfidenceAsksForConfirmationWithASuggestion(): void
    {
        [$token] = $this->registerUser();
        $this->ai('cigarette butt', 0.41, 'megot');
        [, $data] = $this->scan($token);

        $this->assertSame('uncertain', $data['scan']['status']);
        $this->assertNull($data['card']);
        $this->assertSame('megot', $data['suggestion']['slug']);
        $this->assertNull($this->scanRow($data['scan']['id'])['card_id']);
    }

    public function testThresholdIsInclusiveAndConfigurable(): void
    {
        [$token] = $this->registerUser();
        $this->ai('battery', 0.6, 'pile');
        [, $atThreshold] = $this->scan($token);
        $this->assertSame('identified', $atThreshold['scan']['status'], 'exactement le seuil : identifie');

        putenv('AI_CONFIDENCE_THRESHOLD=0.9');
        try {
            [, $stricter] = $this->scan($token);
            $this->assertSame('uncertain', $stricter['scan']['status']);
            $this->assertSame(0.9, $stricter['scan']['threshold']);
        } finally {
            putenv('AI_CONFIDENCE_THRESHOLD=0.6');
        }
    }

    public function testUnmappedClassIsUnknown(): void
    {
        [$token] = $this->registerUser();
        $this->ai('spaceship', 0.95, null);
        [, $data] = $this->scan($token);
        $this->assertSame('unknown', $data['scan']['status']);
        $this->assertNull($data['card']);
        $this->assertNull($data['suggestion']);
    }

    public function testSlugAbsentFromTheDatabaseIsUnknown(): void
    {
        [$token] = $this->registerUser();
        $this->ai('mystery', 0.99, 'carte-qui-nexiste-pas');
        [, $data] = $this->scan($token);
        $this->assertSame('unknown', $data['scan']['status']);
    }

    public function testAiOutageFallsBackToManualChoice(): void
    {
        [$token] = $this->registerUser();
        Services::setAi(new FakeAi(new RuntimeException('connexion refusee')));
        [$status, $data] = $this->scan($token);

        $this->assertSame(201, $status, 'le parcours continue meme si l\'IA est en panne');
        $this->assertSame('unknown', $data['scan']['status']);
        $this->assertStringContainsString('indisponible', $data['warning']);
        $this->assertStringNotContainsString('connexion refusee', json_encode($data), 'pas de detail interne');
    }

    public function testConsentIsRequiredBeforeAnythingIsSent(): void
    {
        [$token] = $this->registerUser();
        $ai = $this->ai('battery', 0.9, 'pile');
        [$status, $data, $tmp] = $this->scan($token, []);

        $this->assertSame(422, $status);
        $this->assertArrayHasKey('consent', $data['fields']);
        $this->assertSame(0, $ai->calls, 'la photo ne doit pas partir vers l\'IA sans consentement');
        @unlink($tmp);
    }

    public function testConsentFalseIsRefused(): void
    {
        [$token] = $this->registerUser();
        $ai = $this->ai('battery', 0.9, 'pile');
        [$status, , $tmp] = $this->scan($token, ['consent' => 'false']);
        $this->assertSame(422, $status);
        $this->assertSame(0, $ai->calls);
        @unlink($tmp);
    }

    public function testAuthenticationIsRequired(): void
    {
        $ai = $this->ai('battery', 0.9, 'pile');
        [$status, , $tmp] = $this->scan(null);
        $this->assertSame(401, $status);
        $this->assertSame(0, $ai->calls);
        @unlink($tmp);
    }

    public function testThePhotoIsNotKeptAfterAnalysis(): void
    {
        [$token] = $this->registerUser();
        $this->ai('battery', 0.9, 'pile');
        [, , $tmp] = $this->scan($token);
        $this->assertFileDoesNotExist($tmp);
    }

    public function testNothingButThePredictionIsStored(): void
    {
        [$token] = $this->registerUser();
        $this->ai('battery', 0.9, 'pile');
        $this->scan($token);
        $columns = Database::connection()->query(
            "SELECT column_name FROM information_schema.columns WHERE table_name = 'scans'"
        )->fetchAll(PDO::FETCH_COLUMN);
        foreach ($columns as $column) {
            $this->assertDoesNotMatchRegularExpression('/image|photo|blob|path|file/i', $column);
        }
    }

    public function testFileTypeIsDetectedFromContentNotFromTheName(): void
    {
        [$token] = $this->registerUser();
        $ai = $this->ai('battery', 0.9, 'pile');
        [$status, , $tmp] = $this->scan($token, ['consent' => 'true'], '<?php echo "pas une image";', 'photo.png');
        $this->assertSame(415, $status);
        $this->assertSame(0, $ai->calls);
        $this->assertFileDoesNotExist($tmp);
    }

    public function testMissingImageIsRejected(): void
    {
        [$token] = $this->registerUser();
        $response = App::handle(new Request('POST', '/api/scan', [], ['consent' => 'true'], ['authorization' => "Bearer $token"], []));
        $this->assertSame(400, $response->status);
    }

    public function testOversizedImageIsRejected(): void
    {
        [$token] = $this->registerUser();
        $ai = $this->ai('battery', 0.9, 'pile');
        [$tmp, $files] = $this->uploadFile(base64_decode(self::PNG));
        $files['image']['size'] = 11 * 1024 * 1024;
        $response = App::handle(new Request('POST', '/api/scan', [], ['consent' => 'true'], ['authorization' => "Bearer $token"], $files));
        $this->assertSame(413, $response->status);
        $this->assertSame(0, $ai->calls);
        @unlink($tmp);
    }

    public function testFilenameIsForwardedToTheAi(): void
    {
        [$token] = $this->registerUser();
        $ai = $this->ai('cigarette butt', 0.93, 'megot');
        $this->scan($token, ['consent' => 'true'], null, 'megot.png');
        $this->assertSame('megot.png', $ai->lastFilename);
    }

    // ----- correction manuelle -----

    /** @return array<string,mixed> */
    private function resolve(string $token, int $scanId, array $body): array
    {
        $response = App::handle(new Request('POST', "/api/scans/$scanId/resolve", [], $body, ['authorization' => "Bearer $token"]));
        return [$response->status, json_decode(json_encode($response->data), true)];
    }

    public function testConfirmingTheSuggestionMarksTheScanConfirmed(): void
    {
        [$token] = $this->registerUser();
        $this->ai('cigarette butt', 0.41, 'megot');
        [, $scan] = $this->scan($token);
        [$status, $data] = $this->resolve($token, $scan['scan']['id'], ['slug' => 'megot']);

        $this->assertSame(200, $status);
        $this->assertSame('megot', $data['card']['slug']);
        $this->assertSame('confirmed', $data['scan']['status']);
        $this->assertNotNull($this->scanRow($scan['scan']['id'])['resolved_at']);
    }

    public function testPickingAnotherCardMarksTheScanCorrected(): void
    {
        [$token] = $this->registerUser();
        $this->ai('cigarette butt', 0.41, 'megot');
        [, $scan] = $this->scan($token);
        [, $data] = $this->resolve($token, $scan['scan']['id'], ['slug' => 'chewing-gum']);

        $this->assertSame('corrected', $data['scan']['status']);
        $row = $this->scanRow($scan['scan']['id']);
        $this->assertSame('corrected', $row['status']);
        $this->assertNotSame($row['suggested_card_id'], $row['card_id']);
    }

    public function testUnknownScanCanBeResolvedByManualChoice(): void
    {
        [$token] = $this->registerUser();
        $this->ai('spaceship', 0.9, null);
        [, $scan] = $this->scan($token);
        [$status, $data] = $this->resolve($token, $scan['scan']['id'], ['slug' => 'pile']);
        $this->assertSame(200, $status);
        $this->assertSame('corrected', $data['scan']['status']);
    }

    public function testAnIdentifiedScanCanStillBeCorrected(): void
    {
        [$token] = $this->registerUser();
        $this->ai('plastic bottle', 0.95, 'bouteille-plastique');
        [, $scan] = $this->scan($token);
        [, $data] = $this->resolve($token, $scan['scan']['id'], ['slug' => 'bouteille-verre']);
        $this->assertSame('bouteille-verre', $data['card']['slug']);
        $this->assertSame('corrected', $data['scan']['status']);
    }

    public function testResolvingWithTheCurrentCardChangesNothing(): void
    {
        [$token] = $this->registerUser();
        $this->ai('plastic bottle', 0.95, 'bouteille-plastique');
        [, $scan] = $this->scan($token);
        [$status, $data] = $this->resolve($token, $scan['scan']['id'], ['slug' => 'bouteille-plastique']);
        $this->assertSame(200, $status);
        $this->assertSame('identified', $data['scan']['status']);
    }

    public function testResolveValidatesTheCard(): void
    {
        [$token] = $this->registerUser();
        $this->ai('spaceship', 0.9, null);
        [, $scan] = $this->scan($token);
        $id = $scan['scan']['id'];
        $this->assertSame(422, $this->resolve($token, $id, [])[0]);
        $this->assertSame(404, $this->resolve($token, $id, ['slug' => 'nexiste-pas'])[0]);
    }

    public function testAPlayerCannotResolveSomeoneElsesScan(): void
    {
        [$alice] = $this->registerUser('alice@example.com', 'alice');
        [$bob] = $this->registerUser('bob@example.com', 'bob');
        $this->ai('spaceship', 0.9, null);
        [, $scan] = $this->scan($alice);
        $this->assertSame(404, $this->resolve($bob, $scan['scan']['id'], ['slug' => 'pile'])[0]);
        $this->assertNull($this->scanRow($scan['scan']['id'])['card_id']);
    }

    public function testResolveRequiresAuthenticationAndAValidId(): void
    {
        $response = App::handle(new Request('POST', '/api/scans/1/resolve', [], ['slug' => 'pile']));
        $this->assertSame(401, $response->status);
        [$token] = $this->registerUser();
        $this->assertSame(404, $this->resolve($token, 999, ['slug' => 'pile'])[0]);
        $bad = App::handle(new Request('POST', '/api/scans/abc/resolve', [], ['slug' => 'pile'], ['authorization' => "Bearer $token"]));
        $this->assertSame(404, $bad->status);
    }
}
