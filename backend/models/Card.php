<?php

declare(strict_types=1);

final class Card
{
    private const SELECT = 'SELECT c.*, f.slug AS family_slug, f.name AS family_name, f.color AS family_color,
            f.icon AS family_icon, r.label AS rarity_label, r.rank AS rarity_rank, r.color AS rarity_color
        FROM cards c
        JOIN card_families f ON f.id = c.family_id
        JOIN rarities r ON r.code = c.rarity';

    private const SORTS = [
        'name' => 'c.name ASC',
        'rarity' => 'r.rank ASC, c.name ASC',
        'rarity_desc' => 'r.rank DESC, c.name ASC',
        'degradation' => 'c.degradation_years DESC, c.name ASC',
        'pollution' => 'c.pollution_level DESC, c.name ASC',
    ];

    /**
     * @param array{family?:?string,rarity?:?string,q?:?string,sort?:?string} $filters
     * @return list<array<string,mixed>>
     */
    public static function search(array $filters): array
    {
        $where = [];
        $params = [];
        if (!empty($filters['family'])) {
            $where[] = 'f.slug = :family';
            $params['family'] = $filters['family'];
        }
        if (!empty($filters['rarity'])) {
            $where[] = 'c.rarity = :rarity';
            $params['rarity'] = $filters['rarity'];
        }
        if (!empty($filters['q'])) {
            $where[] = '(c.name ILIKE :q OR c.description ILIKE :q)';
            $params['q'] = '%' . addcslashes((string) $filters['q'], '%_\\') . '%';
        }
        $order = self::SORTS[$filters['sort'] ?? 'name'] ?? self::SORTS['name'];

        $sql = self::SELECT . ($where ? ' WHERE ' . implode(' AND ', $where) : '') . ' ORDER BY ' . $order;
        $st = Database::connection()->prepare($sql);
        $st->execute($params);
        return array_map([self::class, 'format'], $st->fetchAll());
    }

    /** @return array<string,mixed>|null */
    public static function findBySlug(string $slug): ?array
    {
        $st = Database::connection()->prepare(self::SELECT . ' WHERE c.slug = :s');
        $st->execute(['s' => $slug]);
        $row = $st->fetch();
        return $row ? self::format($row) : null;
    }

    /** @return array{families:list<array<string,mixed>>,rarities:list<array<string,mixed>>} */
    public static function meta(): array
    {
        $pdo = Database::connection();
        $families = $pdo->query(
            'SELECT f.slug, f.name, f.color, f.icon, count(c.id)::int AS "cardCount"
             FROM card_families f LEFT JOIN cards c ON c.family_id = f.id
             GROUP BY f.id ORDER BY f.name'
        )->fetchAll();
        $rarities = $pdo->query(
            'SELECT r.code, r.label, r.rank, r.color, r.share_pct AS "sharePct", count(c.id)::int AS "cardCount"
             FROM rarities r LEFT JOIN cards c ON c.rarity = r.code
             GROUP BY r.code ORDER BY r.rank'
        )->fetchAll();
        return ['families' => $families, 'rarities' => $rarities];
    }

    /**
     * @param array<string,mixed> $row
     * @return array<string,mixed>
     */
    public static function format(array $row): array
    {
        return [
            'id' => (int) $row['id'],
            'slug' => $row['slug'],
            'name' => $row['name'],
            'icon' => $row['icon'],
            'description' => $row['description'],
            'family' => [
                'slug' => $row['family_slug'],
                'name' => $row['family_name'],
                'color' => $row['family_color'],
                'icon' => $row['family_icon'],
            ],
            'rarity' => [
                'code' => $row['rarity'],
                'label' => $row['rarity_label'],
                'rank' => (int) $row['rarity_rank'],
                'color' => $row['rarity_color'],
            ],
            'degradation' => ['label' => $row['degradation_label'], 'years' => (float) $row['degradation_years']],
            'pollution' => ['level' => (int) $row['pollution_level'], 'text' => $row['pollution_text']],
            'bin' => ['code' => $row['bin_code'], 'label' => $row['bin_label']],
            'recyclingTip' => $row['recycling_tip'],
        ];
    }
}
