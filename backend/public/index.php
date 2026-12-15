<?php

declare(strict_types=1);

require_once __DIR__ . '/../bootstrap.php';

// Une erreur PHP ne doit jamais s'afficher dans la reponse : elle casserait le JSON (et fuiterait des chemins).
ini_set('display_errors', '0');
ini_set('log_errors', '1');

header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Headers: Content-Type, Authorization');
header('Access-Control-Allow-Methods: GET, POST, DELETE, OPTIONS');

if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'OPTIONS') {
    http_response_code(204);
    return;
}

try {
    $request = Request::fromGlobals();
} catch (HttpException $e) {
    Response::json(['error' => $e->getMessage()], $e->status)->send();
    return;
}

App::handle($request)->send();
