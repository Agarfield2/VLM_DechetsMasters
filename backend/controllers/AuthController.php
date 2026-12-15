<?php

declare(strict_types=1);

final class AuthController
{
    public function register(Request $request): Response
    {
        $b = $request->body;
        $errors = array_filter([
            'email' => Validator::email($b['email'] ?? null),
            'username' => Validator::username($b['username'] ?? null),
            'password' => Validator::password($b['password'] ?? null),
            'consent' => Validator::consent($b['consent'] ?? null),
        ]);
        if ($errors !== []) {
            throw new HttpException(422, 'Certains champs sont invalides', $errors);
        }

        $email = trim((string) $b['email']);
        $username = (string) $b['username'];
        $taken = [];
        if (User::findByEmail($email) !== null) {
            $taken['email'] = 'Cet email est déjà utilisé';
        }
        if (User::usernameTaken($username)) {
            $taken['username'] = 'Ce pseudo est déjà pris';
        }
        if ($taken !== []) {
            throw new HttpException(409, 'Compte déjà existant', $taken);
        }

        try {
            $user = User::create($email, $username, password_hash((string) $b['password'], PASSWORD_DEFAULT));
        } catch (PDOException $e) {
            if ($e->getCode() === '23505') { // course entre deux inscriptions simultanees
                throw new HttpException(409, 'Compte déjà existant');
            }
            throw $e;
        }
        return Response::json(['token' => $this->token($user), 'user' => User::publicView($user)], 201);
    }

    public function login(Request $request): Response
    {
        $email = $request->body['email'] ?? null;
        $password = $request->body['password'] ?? null;
        if (!is_string($email) || !is_string($password) || $email === '' || $password === '') {
            throw new HttpException(422, 'Email et mot de passe obligatoires');
        }

        $user = User::findByEmail($email);
        if ($user === null) {
            // Meme cout de calcul que pour un vrai compte : on ne revele pas quels emails existent par le temps de reponse.
            password_hash($password, PASSWORD_DEFAULT);
            throw new HttpException(401, 'Email ou mot de passe incorrect');
        }
        if (!password_verify($password, $user['password_hash'])) {
            throw new HttpException(401, 'Email ou mot de passe incorrect');
        }
        return Response::json(['token' => $this->token($user), 'user' => User::publicView($user)]);
    }

    public function me(Request $request): Response
    {
        return Response::json(['user' => User::publicView(AuthMiddleware::user($request))]);
    }

    /** Droit a l'effacement (RGPD) : supprime le compte, les scans et la collection apres confirmation du mot de passe. */
    public function deleteAccount(Request $request): Response
    {
        $user = AuthMiddleware::user($request);
        $password = $request->body['password'] ?? null;
        if (!is_string($password) || $password === '') {
            throw new HttpException(422, 'Confirme ton mot de passe pour supprimer ton compte', ['password' => 'Le mot de passe est obligatoire']);
        }
        if (!password_verify($password, $user['password_hash'])) {
            throw new HttpException(403, 'Mot de passe incorrect');
        }
        User::delete((int) $user['id']);
        return Response::json(['deleted' => true]);
    }

    /** @param array<string,mixed> $user */
    private function token(array $user): string
    {
        $ttl = (int) (Env::get('JWT_TTL_SECONDS', '86400') ?? 86400);
        return Jwt::encode(['sub' => (int) $user['id']], AuthMiddleware::secret(), $ttl);
    }
}
