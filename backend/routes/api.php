<?php

declare(strict_types=1);

$router = new Router();

$router->add('GET', '/health', static fn (): Response => Response::json(['status' => 'ok']));

// Authentification
$router->add('POST', '/auth/register', static fn (Request $r): Response => (new AuthController())->register($r));
$router->add('POST', '/auth/login', static fn (Request $r): Response => (new AuthController())->login($r));
$router->add('GET', '/auth/me', static fn (Request $r): Response => (new AuthController())->me($r));
$router->add('DELETE', '/auth/me', static fn (Request $r): Response => (new AuthController())->deleteAccount($r));

// Cartes (catalogue public)
$router->add('GET', '/meta', static fn (): Response => (new CardController())->meta());
$router->add('GET', '/cards', static fn (Request $r): Response => (new CardController())->index($r));
$router->add('GET', '/cards/{slug}', static fn (Request $r, array $p): Response => (new CardController())->show($r, $p));

// Collection du joueur connecte
$router->add('GET', '/collection', static fn (Request $r): Response => (new CollectionController())->show($r));

// Scan : identification, correction manuelle ; detection brute (contrat d'origine de l'equipe)
$router->add('POST', '/scan', static fn (Request $r): Response => (new ScanController())->scan($r));
$router->add('POST', '/scan/detect', static fn (Request $r): Response => (new ScanController())->detect($r));
$router->add('POST', '/scans/{id}/resolve', static fn (Request $r, array $p): Response => (new ScanController())->resolve($r, $p));

return $router;
