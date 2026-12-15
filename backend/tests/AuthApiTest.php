<?php

declare(strict_types=1);

final class AuthApiTest extends ApiTestCase
{
    public function testRegisterCreatesAccountAndNeverLeaksHash(): void
    {
        [$status, $data] = $this->call('POST', '/api/auth/register', [
            'email' => 'Joueur@Example.com', 'username' => 'joueur', 'password' => 'motdepasse1', 'consent' => true,
        ]);
        $this->assertSame(201, $status);
        $this->assertNotEmpty($data['token']);
        $this->assertSame('joueur', $data['user']['username']);
        $this->assertArrayNotHasKey('password_hash', $data['user']);
        $this->assertStringNotContainsString('motdepasse1', json_encode($data));

        $hash = Database::connection()->query('SELECT password_hash FROM users')->fetchColumn();
        $this->assertNotSame('motdepasse1', $hash);
        $this->assertTrue(password_verify('motdepasse1', $hash));
        $this->assertNotNull(Database::connection()->query('SELECT consent_at FROM users')->fetchColumn());
    }

    public function testRegisterRejectsInvalidFieldsWithPerFieldErrors(): void
    {
        [$status, $data] = $this->call('POST', '/api/auth/register', [
            'email' => 'pas-un-email', 'username' => 'a', 'password' => 'court', 'consent' => true,
        ]);
        $this->assertSame(422, $status);
        $this->assertEqualsCanonicalizing(['email', 'username', 'password'], array_keys($data['fields']));
    }

    public function testRegisterRequiresConsent(): void
    {
        [$status, $data] = $this->call('POST', '/api/auth/register', [
            'email' => 'a@b.fr', 'username' => 'joueur', 'password' => 'motdepasse1',
        ]);
        $this->assertSame(422, $status);
        $this->assertArrayHasKey('consent', $data['fields']);
        $this->assertSame(0, (int) Database::connection()->query('SELECT count(*) FROM users')->fetchColumn());
    }

    public function testDuplicateEmailIsRejectedCaseInsensitively(): void
    {
        $this->registerUser('joueur@example.com', 'premier');
        [$status, $data] = $this->call('POST', '/api/auth/register', [
            'email' => 'JOUEUR@example.com', 'username' => 'second', 'password' => 'motdepasse1', 'consent' => true,
        ]);
        $this->assertSame(409, $status);
        $this->assertArrayHasKey('email', $data['fields']);
    }

    public function testDuplicateUsernameIsRejected(): void
    {
        $this->registerUser('a@example.com', 'Joueur');
        [$status, $data] = $this->call('POST', '/api/auth/register', [
            'email' => 'b@example.com', 'username' => 'joueur', 'password' => 'motdepasse1', 'consent' => true,
        ]);
        $this->assertSame(409, $status);
        $this->assertArrayHasKey('username', $data['fields']);
    }

    public function testLoginSucceedsWithGoodCredentials(): void
    {
        $this->registerUser();
        [$status, $data] = $this->call('POST', '/api/auth/login', ['email' => 'JOUEUR@example.com', 'password' => 'motdepasse1']);
        $this->assertSame(200, $status);
        $this->assertNotEmpty($data['token']);
    }

    public function testLoginFailuresAreIndistinguishable(): void
    {
        $this->registerUser();
        [$s1, $wrongPassword] = $this->call('POST', '/api/auth/login', ['email' => 'joueur@example.com', 'password' => 'mauvais-mdp']);
        [$s2, $unknownEmail] = $this->call('POST', '/api/auth/login', ['email' => 'inconnu@example.com', 'password' => 'motdepasse1']);
        $this->assertSame(401, $s1);
        $this->assertSame(401, $s2);
        $this->assertSame($wrongPassword, $unknownEmail, 'Meme message pour ne pas reveler les emails existants');
    }

    public function testMeReturnsCurrentUser(): void
    {
        [$token] = $this->registerUser();
        [$status, $data] = $this->call('GET', '/api/auth/me', headers: ['Authorization' => "Bearer $token"]);
        $this->assertSame(200, $status);
        $this->assertSame('joueur@example.com', $data['user']['email']);
    }

    public function testMeRequiresToken(): void
    {
        [$status] = $this->call('GET', '/api/auth/me');
        $this->assertSame(401, $status);
    }

    public function testMeRejectsTamperedToken(): void
    {
        [$token] = $this->registerUser();
        [$status] = $this->call('GET', '/api/auth/me', headers: ['Authorization' => 'Bearer ' . $token . 'x']);
        $this->assertSame(401, $status);
    }

    public function testMeRejectsTokenOfDeletedAccount(): void
    {
        [$token] = $this->registerUser();
        Database::connection()->exec('TRUNCATE users RESTART IDENTITY CASCADE');
        [$status] = $this->call('GET', '/api/auth/me', headers: ['Authorization' => "Bearer $token"]);
        $this->assertSame(401, $status);
    }

    public function testUnknownRouteAndWrongMethod(): void
    {
        [$notFound] = $this->call('GET', '/api/nimporte-quoi');
        [$wrongMethod] = $this->call('GET', '/api/auth/login');
        $this->assertSame(404, $notFound);
        $this->assertSame(405, $wrongMethod);
    }
}
