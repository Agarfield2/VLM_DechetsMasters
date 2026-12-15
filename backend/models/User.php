<?php

declare(strict_types=1);

final class User
{
    /** @return array<string,mixed>|null */
    public static function findByEmail(string $email): ?array
    {
        $st = Database::connection()->prepare('SELECT * FROM users WHERE lower(email) = lower(:e)');
        $st->execute(['e' => trim($email)]);
        return $st->fetch() ?: null;
    }

    /** @return array<string,mixed>|null */
    public static function findById(int $id): ?array
    {
        $st = Database::connection()->prepare('SELECT * FROM users WHERE id = :id');
        $st->execute(['id' => $id]);
        return $st->fetch() ?: null;
    }

    /** Supprime le compte ; les scans et la collection partent en cascade (RGPD : droit a l'effacement). */
    public static function delete(int $id): void
    {
        $st = Database::connection()->prepare('DELETE FROM users WHERE id = :id');
        $st->execute(['id' => $id]);
    }

    public static function usernameTaken(string $username): bool
    {
        $st = Database::connection()->prepare('SELECT 1 FROM users WHERE lower(username) = lower(:u)');
        $st->execute(['u' => $username]);
        return (bool) $st->fetchColumn();
    }

    /** @return array<string,mixed> */
    public static function create(string $email, string $username, string $passwordHash): array
    {
        $st = Database::connection()->prepare(
            'INSERT INTO users (email, username, password_hash, consent_at)
             VALUES (:e, :u, :p, now()) RETURNING *'
        );
        $st->execute(['e' => trim($email), 'u' => $username, 'p' => $passwordHash]);
        return $st->fetch();
    }

    /**
     * Ne jamais renvoyer password_hash au client.
     * @param array<string,mixed> $row
     * @return array<string,mixed>
     */
    public static function publicView(array $row): array
    {
        return [
            'id' => (int) $row['id'],
            'email' => $row['email'],
            'username' => $row['username'],
            'createdAt' => date(DATE_ATOM, (int) strtotime((string) $row['created_at'])),
        ];
    }
}
