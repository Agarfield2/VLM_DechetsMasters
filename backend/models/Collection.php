<?php

declare(strict_types=1);

final class Collection
{
    /**
     * Ajoute un exemplaire de la carte au joueur.
     * @return array{isNew:bool,quantity:int}
     */
    public static function add(int $userId, int $cardId): array
    {
        $st = Database::connection()->prepare(
            'INSERT INTO user_cards (user_id, card_id, quantity) VALUES (:u, :c, 1)
             ON CONFLICT (user_id, card_id)
             DO UPDATE SET quantity = user_cards.quantity + 1, last_obtained_at = now()
             RETURNING quantity'
        );
        $st->execute(['u' => $userId, 'c' => $cardId]);
        $quantity = (int) $st->fetchColumn();
        return ['isNew' => $quantity === 1, 'quantity' => $quantity];
    }

    /** Retire un exemplaire (correction d'un scan) ; la ligne disparait quand c'etait le dernier. */
    public static function remove(int $userId, int $cardId): void
    {
        $pdo = Database::connection();
        // On decremente seulement s'il en reste au moins deux : la contrainte impose quantity >= 1
        $st = $pdo->prepare('UPDATE user_cards SET quantity = quantity - 1 WHERE user_id = :u AND card_id = :c AND quantity > 1');
        $st->execute(['u' => $userId, 'c' => $cardId]);
        if ($st->rowCount() === 0) {
            $pdo->prepare('DELETE FROM user_cards WHERE user_id = :u AND card_id = :c')->execute(['u' => $userId, 'c' => $cardId]);
        }
    }

    public static function quantity(int $userId, int $cardId): int
    {
        $st = Database::connection()->prepare('SELECT quantity FROM user_cards WHERE user_id = :u AND card_id = :c');
        $st->execute(['u' => $userId, 'c' => $cardId]);
        return (int) ($st->fetchColumn() ?: 0);
    }

    /** @return array<int,array{quantity:int,first:string}> indexe par id de carte */
    public static function owned(int $userId): array
    {
        $st = Database::connection()->prepare('SELECT card_id, quantity, first_obtained_at FROM user_cards WHERE user_id = :u');
        $st->execute(['u' => $userId]);
        $owned = [];
        foreach ($st->fetchAll() as $row) {
            $owned[(int) $row['card_id']] = [
                'quantity' => (int) $row['quantity'],
                'first' => date(DATE_ATOM, (int) strtotime((string) $row['first_obtained_at'])),
            ];
        }
        return $owned;
    }

    /**
     * Toutes les cartes du catalogue avec la quantite possedee, et la progression.
     * @return array<string,mixed>
     */
    public static function summary(int $userId): array
    {
        $owned = self::owned($userId);
        $cards = [];
        $families = [];
        $rarities = [];
        $duplicates = 0;
        $totalScans = 0;

        foreach (Card::search(['sort' => 'name']) as $card) {
            $mine = $owned[$card['id']] ?? null;
            $quantity = $mine['quantity'] ?? 0;
            $cards[] = $card + ['quantity' => $quantity, 'firstObtainedAt' => $mine['first'] ?? null];

            $f = $card['family']['slug'];
            $families[$f] ??= $card['family'] + ['owned' => 0, 'total' => 0];
            $families[$f]['total']++;

            $r = $card['rarity']['code'];
            $rarities[$r] ??= $card['rarity'] + ['owned' => 0, 'total' => 0];
            $rarities[$r]['total']++;

            if ($quantity > 0) {
                $families[$f]['owned']++;
                $rarities[$r]['owned']++;
                $duplicates += $quantity - 1;
                $totalScans += $quantity;
            }
        }

        $total = count($cards);
        $ownedCount = count($owned);
        usort($rarities, static fn (array $a, array $b): int => $a['rank'] <=> $b['rank']);
        usort($families, static fn (array $a, array $b): int => strcmp($a['name'], $b['name']));

        return [
            'progress' => [
                'owned' => $ownedCount,
                'total' => $total,
                'percent' => $total > 0 ? (int) round(100 * $ownedCount / $total) : 0,
                'duplicates' => $duplicates,
                'totalCards' => $totalScans,
            ],
            'families' => array_values($families),
            'rarities' => array_values($rarities),
            'cards' => $cards,
        ];
    }
}
