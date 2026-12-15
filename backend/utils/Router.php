<?php

declare(strict_types=1);

final class Router
{
    /** @var list<array{string,string,callable}> */
    private array $routes = [];

    /** @param callable(Request,array<string,string>):Response $handler */
    public function add(string $method, string $pattern, callable $handler): void
    {
        $regex = '#^' . preg_replace('#\{(\w+)\}#', '(?P<$1>[^/]+)', $pattern) . '$#';
        $this->routes[] = [strtoupper($method), $regex, $handler];
    }

    public function dispatch(Request $request): Response
    {
        $path = '/' . trim(preg_replace('#^/api(?=/|$)#', '', $request->path) ?? '', '/');
        $pathMatched = false;

        foreach ($this->routes as [$method, $regex, $handler]) {
            if (preg_match($regex, $path, $matches) !== 1) {
                continue;
            }
            $pathMatched = true;
            if ($method !== $request->method) {
                continue;
            }
            $params = array_filter($matches, 'is_string', ARRAY_FILTER_USE_KEY);
            return $handler($request, array_map('urldecode', $params));
        }

        if ($pathMatched) {
            return Response::json(['error' => 'Méthode non autorisée'], 405);
        }
        return Response::json(['error' => 'Endpoint introuvable'], 404);
    }
}
