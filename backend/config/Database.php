<?php

declare(strict_types=1);

final class Database
{
    private static ?PDO $pdo = null;

    public static function connection(): PDO
    {
        if (self::$pdo === null) {
            $dsn = sprintf(
                'pgsql:host=%s;port=%s;dbname=%s',
                Env::get('POSTGRES_HOST', 'localhost'),
                Env::get('POSTGRES_PORT', '5432'),
                Env::get('POSTGRES_DB', 'dechetsmasters'),
            );
            self::$pdo = new PDO(
                $dsn,
                Env::get('POSTGRES_USER', 'dechets'),
                Env::get('POSTGRES_PASSWORD', ''),
                [
                    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                    PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
                    PDO::ATTR_EMULATE_PREPARES => false,
                ],
            );
        }
        return self::$pdo;
    }

    /**
     * Execute $work dans une transaction : tout est valide ou tout est annule.
     * @template T
     * @param callable():T $work
     * @return T
     */
    public static function transaction(callable $work): mixed
    {
        $pdo = self::connection();
        $pdo->beginTransaction();
        try {
            $result = $work();
            $pdo->commit();
            return $result;
        } catch (Throwable $e) {
            if ($pdo->inTransaction()) {
                $pdo->rollBack();
            }
            throw $e;
        }
    }
}
