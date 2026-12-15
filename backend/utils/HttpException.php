<?php

declare(strict_types=1);

/** Erreur destinee au client : statut HTTP, message lisible et erreurs par champ. */
final class HttpException extends RuntimeException
{
    /** @param array<string,string> $fields */
    public function __construct(
        public readonly int $status,
        string $message,
        public readonly array $fields = [],
    ) {
        parent::__construct($message);
    }
}
