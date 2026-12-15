<?php

declare(strict_types=1);

final class Env
{
    public static function get(string $key, ?string $default = null): ?string
    {
        $value = getenv($key);
        if ($value === false || $value === '') {
            return $_ENV[$key] ?? $default;
        }
        return $value;
    }
}
