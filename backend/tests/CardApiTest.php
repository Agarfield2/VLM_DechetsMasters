<?php

declare(strict_types=1);

final class CardApiTest extends ApiTestCase
{
    public function testListReturnsAllSeededCards(): void
    {
        [$status, $data] = $this->call('GET', '/api/cards');
        $this->assertSame(200, $status);
        $this->assertSame(30, $data['count']);
        $first = $data['cards'][0];
        foreach (['slug', 'name', 'icon', 'family', 'rarity', 'degradation', 'pollution', 'bin', 'recyclingTip'] as $key) {
            $this->assertArrayHasKey($key, $first);
        }
    }

    public function testFilterByFamily(): void
    {
        [, $data] = $this->call('GET', '/api/cards', query: ['family' => 'verre']);
        $this->assertSame(3, $data['count']);
        foreach ($data['cards'] as $card) {
            $this->assertSame('verre', $card['family']['slug']);
        }
    }

    public function testFilterByRarity(): void
    {
        [, $data] = $this->call('GET', '/api/cards', query: ['rarity' => 'legendaire']);
        $this->assertSame(3, $data['count']);
        $this->assertContains('filet-peche', array_column($data['cards'], 'slug'));
    }

    public function testSearchIsCaseAndAccentTolerantOnName(): void
    {
        [, $data] = $this->call('GET', '/api/cards', query: ['q' => 'BOUTEILLE']);
        $slugs = array_column($data['cards'], 'slug');
        $this->assertContains('bouteille-plastique', $slugs);
        $this->assertContains('bouteille-verre', $slugs);
    }

    public function testSortByRarityPutsLegendaryLastAndRareFirstWhenDescending(): void
    {
        [, $asc] = $this->call('GET', '/api/cards', query: ['sort' => 'rarity']);
        [, $desc] = $this->call('GET', '/api/cards', query: ['sort' => 'rarity_desc']);
        $this->assertSame('commune', $asc['cards'][0]['rarity']['code']);
        $this->assertSame('legendaire', end($asc['cards'])['rarity']['code']);
        $this->assertSame('legendaire', $desc['cards'][0]['rarity']['code']);
    }

    public function testUnknownSortFallsBackToNameWithoutError(): void
    {
        [$status, $data] = $this->call('GET', '/api/cards', query: ['sort' => 'name; DROP TABLE cards']);
        $this->assertSame(200, $status);
        $this->assertSame(30, $data['count']);
    }

    public function testSqlInjectionAttemptInSearchIsHarmless(): void
    {
        [$status, $data] = $this->call('GET', '/api/cards', query: ['q' => "'; DROP TABLE cards; --"]);
        $this->assertSame(200, $status);
        $this->assertSame(0, $data['count']);
        [, $all] = $this->call('GET', '/api/cards');
        $this->assertSame(30, $all['count']);
    }

    public function testPercentSignInSearchIsLiteral(): void
    {
        [, $data] = $this->call('GET', '/api/cards', query: ['q' => '%']);
        // Seule la carte « Bouteille en verre » contient un « % » dans son nom ou sa description (« 100 % ») ;
        // si % etait un joker SQL, les 30 cartes remonteraient.
        $this->assertSame(['bouteille-verre'], array_column($data['cards'], 'slug'));
    }

    public function testShowReturnsFullCard(): void
    {
        [$status, $data] = $this->call('GET', '/api/cards/megot');
        $this->assertSame(200, $status);
        $card = $data['card'];
        $this->assertSame('Mégot de cigarette', $card['name']);
        $this->assertSame('commune', $card['rarity']['code']);
        $this->assertSame(5, $card['pollution']['level']);
        $this->assertSame('ordures', $card['bin']['code']);
    }

    public function testShowUnknownCardIs404(): void
    {
        [$status, $data] = $this->call('GET', '/api/cards/carte-inexistante');
        $this->assertSame(404, $status);
        $this->assertSame('Carte introuvable', $data['error']);
    }

    public function testMetaListsFamiliesAndFourRarities(): void
    {
        [$status, $data] = $this->call('GET', '/api/meta');
        $this->assertSame(200, $status);
        $this->assertCount(7, $data['families']);
        $this->assertSame(['commune', 'peu_commune', 'rare', 'legendaire'], array_column($data['rarities'], 'code'));
        $this->assertSame(30, array_sum(array_column($data['rarities'], 'cardCount')));
    }
}
