<?php

require_once __DIR__ . '/../controllers/ScanController.php';

$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
$uri = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH);
$path = rtrim($uri, '/');
if ($path === '') {
    $path = '/';
}

if ($method === 'POST' && ($path === '/api/scan' || $path === '/scan')) {
    (new ScanController())->scan();
    return;
}

if ($method === 'GET' && ($path === '/api/health' || $path === '/health')) {
    Response::json(['status' => 'ok']);
    return;
}

Response::json(['error' => 'Endpoint introuvable'], 404);