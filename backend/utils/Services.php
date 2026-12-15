<?php

declare(strict_types=1);

/** Point unique pour obtenir le client IA ; les tests y injectent un faux client. */
final class Services
{
    private static ?AiClient $ai = null;

    public static function ai(): AiClient
    {
        return self::$ai ??= new PythonService();
    }

    public static function setAi(?AiClient $client): void
    {
        self::$ai = $client;
    }
}
