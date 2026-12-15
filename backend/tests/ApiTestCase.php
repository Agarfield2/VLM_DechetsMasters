<?php

declare(strict_types=1);

use PHPUnit\Framework\TestCase;

/** Appelle l'application en memoire (sans serveur HTTP) sur la base de test. */
abstract class ApiTestCase extends TestCase
{
    public static function setUpBeforeClass(): void
    {
        // Garde-fou : ces tests vident la table users. Jamais sur une base de dev ou de production.
        $db = Env::get('POSTGRES_DB', '') ?? '';
        if (!str_ends_with($db, '_test')) {
            throw new RuntimeException(
                "Refus de lancer les tests sur la base '$db' : leur nom doit se terminer par _test "
                . '(voir scripts/local-db.sh, qui cree dechetsmasters_test).'
            );
        }
    }

    protected function setUp(): void
    {
        Database::connection()->exec('TRUNCATE users RESTART IDENTITY CASCADE');
        Services::setAi(null);
    }

    /**
     * @param array<string,mixed> $body
     * @param array<string,mixed> $query
     * @param array<string,string> $headers
     * @return array{int,array<string,mixed>}
     */
    protected function call(string $method, string $path, array $body = [], array $query = [], array $headers = []): array
    {
        $response = App::handle(new Request($method, $path, $query, $body, array_change_key_case($headers)));
        return [$response->status, json_decode(json_encode($response->data), true)];
    }

    /** @return array{string,array<string,mixed>} token et utilisateur */
    protected function registerUser(string $email = 'joueur@example.com', string $username = 'joueur', string $password = 'motdepasse1'): array
    {
        [$status, $data] = $this->call('POST', '/api/auth/register', [
            'email' => $email, 'username' => $username, 'password' => $password, 'consent' => true,
        ]);
        $this->assertSame(201, $status);
        return [$data['token'], $data['user']];
    }
}
