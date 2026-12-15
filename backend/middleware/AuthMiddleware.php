<?php

declare(strict_types=1);

final class AuthMiddleware
{
    /**
     * Renvoie l'utilisateur authentifie ou leve une 401.
     * @return array<string,mixed>
     */
    public static function user(Request $request): array
    {
        $token = $request->bearerToken();
        if ($token === null) {
            throw new HttpException(401, 'Authentification requise');
        }
        try {
            $claims = Jwt::decode($token, self::secret());
        } catch (InvalidArgumentException) {
            throw new HttpException(401, 'Session invalide ou expirée');
        }
        $user = User::findById((int) ($claims['sub'] ?? 0));
        if ($user === null) {
            throw new HttpException(401, 'Compte introuvable');
        }
        return $user;
    }

    public static function secret(): string
    {
        return Env::get('JWT_SECRET', '') ?? '';
    }
}
