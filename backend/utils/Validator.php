<?php

declare(strict_types=1);

/** Validations des champs de formulaire. Chaque fonction renvoie un message d'erreur ou null. */
final class Validator
{
    public static function email(mixed $value): ?string
    {
        if (!is_string($value) || trim($value) === '') {
            return 'L\'email est obligatoire';
        }
        if (strlen($value) > 254 || filter_var(trim($value), FILTER_VALIDATE_EMAIL) === false) {
            return 'L\'email n\'est pas valide';
        }
        return null;
    }

    public static function username(mixed $value): ?string
    {
        if (!is_string($value) || trim($value) === '') {
            return 'Le pseudo est obligatoire';
        }
        if (preg_match('/^[A-Za-z0-9_-]{3,30}$/', $value) !== 1) {
            return 'Le pseudo doit faire 3 à 30 caractères (lettres, chiffres, _ ou -)';
        }
        return null;
    }

    public static function password(mixed $value): ?string
    {
        if (!is_string($value) || $value === '') {
            return 'Le mot de passe est obligatoire';
        }
        if (mb_strlen($value) < 8) {
            return 'Le mot de passe doit faire au moins 8 caractères';
        }
        // bcrypt ignore tout ce qui depasse 72 octets : on refuse plutot que de tronquer en silence
        if (strlen($value) > 72) {
            return 'Le mot de passe est trop long (72 octets maximum)';
        }
        return null;
    }

    public static function consent(mixed $value): ?string
    {
        return $value === true ? null : 'Le consentement est obligatoire pour créer un compte';
    }
}
