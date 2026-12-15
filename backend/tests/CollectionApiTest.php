<?php

declare(strict_types=1);

final class CollectionApiTest extends ApiTestCase
{
    use ScanHelpers;

    /** @return array{int,array<string,mixed>} */
    private function collection(string $token): array
    {
        return $this->call('GET', '/api/collection', headers: ['authorization' => "Bearer $token"]);
    }

    /** @return array<string,mixed>|null */
    private function entry(array $collection, string $slug): ?array
    {
        foreach ($collection['cards'] as $card) {
            if ($card['slug'] === $slug) {
                return $card;
            }
        }
        return null;
    }

    private function identify(string $token, string $slug, string $label = 'x'): array
    {
        $this->ai($label, 0.95, $slug);
        [, $data] = $this->scan($token);
        return $data;
    }

    public function testNewPlayerHasAnEmptyCollectionWithTheFullCatalogue(): void
    {
        [$token] = $this->registerUser();
        [$status, $data] = $this->collection($token);

        $this->assertSame(200, $status);
        $this->assertSame(['owned' => 0, 'total' => 30, 'percent' => 0, 'duplicates' => 0, 'totalCards' => 0], $data['progress']);
        $this->assertCount(30, $data['cards']);
        $this->assertCount(7, $data['families']);
        $this->assertCount(4, $data['rarities']);
        $this->assertSame(0, $this->entry($data, 'megot')['quantity']);
        $this->assertNull($this->entry($data, 'megot')['firstObtainedAt']);
    }

    public function testCollectionRequiresAuthentication(): void
    {
        [$status] = $this->call('GET', '/api/collection');
        $this->assertSame(401, $status);
    }

    public function testIdentifiedScanAddsANewCard(): void
    {
        [$token] = $this->registerUser();
        $scan = $this->identify($token, 'megot');

        $this->assertSame(['isNew' => true, 'quantity' => 1], $scan['collection']);
        [, $data] = $this->collection($token);
        $this->assertSame(1, $this->entry($data, 'megot')['quantity']);
        $this->assertNotNull($this->entry($data, 'megot')['firstObtainedAt']);
        $this->assertSame(1, $data['progress']['owned']);
        $this->assertSame(3, $data['progress']['percent']);
    }

    public function testScanningTheSameCardAgainCreatesADuplicate(): void
    {
        [$token] = $this->registerUser();
        $this->identify($token, 'megot');
        $second = $this->identify($token, 'megot');

        $this->assertSame(['isNew' => false, 'quantity' => 2], $second['collection']);
        [, $data] = $this->collection($token);
        $this->assertSame(2, $this->entry($data, 'megot')['quantity']);
        $this->assertSame(1, $data['progress']['owned'], 'une seule carte distincte');
        $this->assertSame(1, $data['progress']['duplicates']);
        $this->assertSame(2, $data['progress']['totalCards']);
    }

    public function testUncertainAndUnknownScansAddNothingUntilResolved(): void
    {
        [$token] = $this->registerUser();
        $this->ai('cigarette butt', 0.41, 'megot');
        [, $uncertain] = $this->scan($token);
        $this->ai('spaceship', 0.9, null);
        [, $unknown] = $this->scan($token);
        $this->assertNull($uncertain['collection']);
        $this->assertNull($unknown['collection']);
        $this->assertSame(0, $this->collection($token)[1]['progress']['owned']);

        [, $confirmed] = $this->resolve($token, $uncertain['scan']['id'], ['slug' => 'megot']);
        $this->assertSame(['isNew' => true, 'quantity' => 1], $confirmed['collection']);
        $this->resolve($token, $unknown['scan']['id'], ['slug' => 'pile']);

        [, $data] = $this->collection($token);
        $this->assertSame(2, $data['progress']['owned']);
        $this->assertSame(1, $this->entry($data, 'pile')['quantity']);
    }

    public function testCorrectingAnIdentifiedScanMovesTheCard(): void
    {
        [$token] = $this->registerUser();
        $scan = $this->identify($token, 'bouteille-plastique');
        [, $corrected] = $this->resolve($token, $scan['scan']['id'], ['slug' => 'bouteille-verre']);

        $this->assertSame(['isNew' => true, 'quantity' => 1], $corrected['collection']);
        [, $data] = $this->collection($token);
        $this->assertSame(0, $this->entry($data, 'bouteille-plastique')['quantity'], 'la mauvaise carte est retiree');
        $this->assertSame(1, $this->entry($data, 'bouteille-verre')['quantity']);
        $this->assertSame(1, $data['progress']['owned']);
    }

    public function testCorrectionOnlyRemovesOneCopyOfADuplicate(): void
    {
        [$token] = $this->registerUser();
        $this->identify($token, 'bouteille-plastique');
        $second = $this->identify($token, 'bouteille-plastique');
        $this->resolve($token, $second['scan']['id'], ['slug' => 'canette-aluminium']);

        [, $data] = $this->collection($token);
        $this->assertSame(1, $this->entry($data, 'bouteille-plastique')['quantity']);
        $this->assertSame(1, $this->entry($data, 'canette-aluminium')['quantity']);
    }

    public function testResolvingWithTheSameCardTwiceDoesNotDuplicate(): void
    {
        [$token] = $this->registerUser();
        $scan = $this->identify($token, 'megot');
        [, $again] = $this->resolve($token, $scan['scan']['id'], ['slug' => 'megot']);
        $this->assertSame(['isNew' => false, 'quantity' => 1], $again['collection']);
        $this->assertSame(1, $this->entry($this->collection($token)[1], 'megot')['quantity']);
    }

    public function testQuantityAlwaysEqualsTheNumberOfRetainedScans(): void
    {
        [$token] = $this->registerUser();
        $a = $this->identify($token, 'megot');
        $b = $this->identify($token, 'megot');
        $this->identify($token, 'pile');
        $this->resolve($token, $a['scan']['id'], ['slug' => 'pile']);
        $this->resolve($token, $b['scan']['id'], ['slug' => 'pneu']);

        $rows = Database::connection()->query(
            'SELECT uc.card_id, uc.quantity,
                    (SELECT count(*) FROM scans s WHERE s.user_id = uc.user_id AND s.card_id = uc.card_id) AS scans
             FROM user_cards uc'
        )->fetchAll();
        $this->assertNotEmpty($rows);
        foreach ($rows as $row) {
            $this->assertSame((int) $row['scans'], (int) $row['quantity'], 'carte ' . $row['card_id']);
        }
        $orphans = (int) Database::connection()->query(
            'SELECT count(*) FROM scans s WHERE s.card_id IS NOT NULL AND NOT EXISTS
               (SELECT 1 FROM user_cards uc WHERE uc.user_id = s.user_id AND uc.card_id = s.card_id)'
        )->fetchColumn();
        $this->assertSame(0, $orphans, 'tout scan retenu a sa carte dans la collection');
    }

    public function testPlayersCollectionsAreIsolated(): void
    {
        [$alice] = $this->registerUser('alice@example.com', 'alice');
        [$bob] = $this->registerUser('bob@example.com', 'bob');
        $this->identify($alice, 'megot');

        $this->assertSame(1, $this->collection($alice)[1]['progress']['owned']);
        $this->assertSame(0, $this->collection($bob)[1]['progress']['owned']);
    }

    public function testProgressIsReportedPerFamilyAndPerRarity(): void
    {
        [$token] = $this->registerUser();
        $this->identify($token, 'bouteille-verre');
        $this->identify($token, 'bocal-verre');
        $this->identify($token, 'filet-peche');
        [, $data] = $this->collection($token);

        $families = array_column($data['families'], null, 'slug');
        $this->assertSame(['owned' => 2, 'total' => 3], ['owned' => $families['verre']['owned'], 'total' => $families['verre']['total']]);
        $this->assertSame(1, $families['plastique']['owned']);
        $this->assertSame(0, $families['metal']['owned']);

        $rarities = array_column($data['rarities'], null, 'code');
        $this->assertSame(2, $rarities['commune']['owned']);
        $this->assertSame(1, $rarities['legendaire']['owned']);
        $this->assertSame(3, $rarities['legendaire']['total']);
        $this->assertSame(['commune', 'peu_commune', 'rare', 'legendaire'], array_column($data['rarities'], 'code'));
    }

    public function testFailedScanLeavesNoPartialData(): void
    {
        [$token] = $this->registerUser();
        // Le slug existe mais la carte est supprimee en cours de route : la transaction doit tout annuler
        $this->ai('x', 0.95, 'megot');
        Database::connection()->exec('CREATE OR REPLACE FUNCTION fail_on_collection() RETURNS trigger AS $$ BEGIN RAISE EXCEPTION \'boom\'; END; $$ LANGUAGE plpgsql');
        Database::connection()->exec('CREATE TRIGGER fail_collection BEFORE INSERT ON user_cards FOR EACH ROW EXECUTE FUNCTION fail_on_collection()');
        try {
            [$status] = $this->scan($token);
            $this->assertSame(500, $status);
        } finally {
            Database::connection()->exec('DROP TRIGGER fail_collection ON user_cards');
            Database::connection()->exec('DROP FUNCTION fail_on_collection()');
        }
        $this->assertSame(0, (int) Database::connection()->query('SELECT count(*) FROM scans')->fetchColumn(), 'pas de scan orphelin');
    }

    // ----- RGPD : suppression du compte -----

    /** @return array{int,array<string,mixed>} */
    private function deleteAccount(string $token, array $body): array
    {
        return $this->call('DELETE', '/api/auth/me', $body, headers: ['authorization' => "Bearer $token"]);
    }

    public function testDeletingTheAccountRemovesEverythingOfThePlayer(): void
    {
        [$token] = $this->registerUser('alice@example.com', 'alice');
        [$bob] = $this->registerUser('bob@example.com', 'bob');
        $this->identify($token, 'megot');
        $this->identify($bob, 'pile');

        [$status, $data] = $this->deleteAccount($token, ['password' => 'motdepasse1']);
        $this->assertSame(200, $status);
        $this->assertTrue($data['deleted']);

        $count = static fn (string $sql): int => (int) Database::connection()->query($sql)->fetchColumn();
        $this->assertSame(1, $count('SELECT count(*) FROM users'));
        $this->assertSame(1, $count('SELECT count(*) FROM scans'), 'seuls les scans de Bob restent');
        $this->assertSame(1, $count('SELECT count(*) FROM user_cards'), 'seule la collection de Bob reste');
        [$me] = $this->call('GET', '/api/auth/me', headers: ['authorization' => "Bearer $token"]);
        $this->assertSame(401, $me, 'le jeton de l\'ancien compte ne marche plus');
    }

    public function testDeletingTheAccountRequiresTheRightPassword(): void
    {
        [$token] = $this->registerUser();
        $this->assertSame(422, $this->deleteAccount($token, [])[0]);
        $this->assertSame(403, $this->deleteAccount($token, ['password' => 'mauvais-mot-de-passe'])[0]);
        $this->assertSame(1, (int) Database::connection()->query('SELECT count(*) FROM users')->fetchColumn(), 'compte intact');
    }

    public function testDeletingTheAccountRequiresAuthentication(): void
    {
        [$status] = $this->call('DELETE', '/api/auth/me', ['password' => 'motdepasse1']);
        $this->assertSame(401, $status);
    }
}
