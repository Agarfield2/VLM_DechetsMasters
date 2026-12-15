<?php

declare(strict_types=1);

/** Assemble les routes et transforme toute erreur en reponse JSON propre. */
final class App
{
    public static function router(): Router
    {
        return require __DIR__ . '/../routes/api.php';
    }

    public static function handle(Request $request): Response
    {
        try {
            return self::router()->dispatch($request);
        } catch (HttpException $e) {
            $payload = ['error' => $e->getMessage()];
            if ($e->fields !== []) {
                $payload['fields'] = $e->fields;
            }
            return Response::json($payload, $e->status);
        } catch (Throwable $e) {
            error_log('[dechetsmasters] ' . $e::class . ': ' . $e->getMessage());
            return Response::json(['error' => 'Erreur interne du serveur'], 500);
        }
    }
}
