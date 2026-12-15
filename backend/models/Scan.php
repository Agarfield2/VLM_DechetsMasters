<?php

declare(strict_types=1);

final class Scan
{
    /** @return array<string,mixed> */
    public static function create(int $userId, string $label, float $confidence, string $status, ?int $suggestedCardId, ?int $cardId): array
    {
        $st = Database::connection()->prepare(
            'INSERT INTO scans (user_id, predicted_label, confidence, status, suggested_card_id, card_id)
             VALUES (:u, :l, :c, :s, :sg, :cd) RETURNING *'
        );
        $st->execute(['u' => $userId, 'l' => $label, 'c' => $confidence, 's' => $status, 'sg' => $suggestedCardId, 'cd' => $cardId]);
        return $st->fetch();
    }

    /** @return array<string,mixed>|null */
    public static function findForUser(int $id, int $userId): ?array
    {
        $st = Database::connection()->prepare('SELECT * FROM scans WHERE id = :id AND user_id = :u');
        $st->execute(['id' => $id, 'u' => $userId]);
        return $st->fetch() ?: null;
    }

    public static function resolve(int $id, int $cardId, string $status): void
    {
        $st = Database::connection()->prepare(
            'UPDATE scans SET card_id = :c, status = :s, resolved_at = now() WHERE id = :id'
        );
        $st->execute(['c' => $cardId, 's' => $status, 'id' => $id]);
    }
}
