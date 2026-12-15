<?php

declare(strict_types=1);

/** JWT HS256 minimal. Rejette tout autre algorithme (dont "none"). */
final class Jwt
{
    private static function b64(string $raw): string
    {
        return rtrim(strtr(base64_encode($raw), '+/', '-_'), '=');
    }

    private static function unb64(string $text): string|false
    {
        return base64_decode(strtr($text, '-_', '+/'), true);
    }

    /** @param array<string,mixed> $claims */
    public static function encode(array $claims, string $secret, int $ttlSeconds, ?int $now = null): string
    {
        self::assertSecret($secret);
        $now ??= time();
        $claims['iat'] = $now;
        $claims['exp'] = $now + $ttlSeconds;

        $head = self::b64(json_encode(['alg' => 'HS256', 'typ' => 'JWT'], JSON_THROW_ON_ERROR));
        $body = self::b64(json_encode($claims, JSON_THROW_ON_ERROR));
        $sig = self::b64(hash_hmac('sha256', "$head.$body", $secret, true));
        return "$head.$body.$sig";
    }

    /**
     * @return array<string,mixed>
     * @throws InvalidArgumentException si le jeton est invalide ou expire
     */
    public static function decode(string $token, string $secret, ?int $now = null): array
    {
        self::assertSecret($secret);
        $parts = explode('.', $token);
        if (count($parts) !== 3) {
            throw new InvalidArgumentException('Jeton mal formé');
        }
        [$head, $body, $sig] = $parts;

        $header = json_decode((string) self::unb64($head), true);
        if (!is_array($header) || ($header['alg'] ?? null) !== 'HS256') {
            throw new InvalidArgumentException('Algorithme non accepté');
        }

        $expected = self::b64(hash_hmac('sha256', "$head.$body", $secret, true));
        if (!hash_equals($expected, $sig)) {
            throw new InvalidArgumentException('Signature invalide');
        }

        $claims = json_decode((string) self::unb64($body), true);
        if (!is_array($claims) || !isset($claims['exp']) || !is_int($claims['exp'])) {
            throw new InvalidArgumentException('Charge utile invalide');
        }
        if ($claims['exp'] < ($now ?? time())) {
            throw new InvalidArgumentException('Jeton expiré');
        }
        return $claims;
    }

    private static function assertSecret(string $secret): void
    {
        if (strlen($secret) < 32) {
            throw new RuntimeException('JWT_SECRET doit contenir au moins 32 caractères');
        }
    }
}
