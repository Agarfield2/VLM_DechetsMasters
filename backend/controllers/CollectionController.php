<?php

declare(strict_types=1);

final class CollectionController
{
    public function show(Request $request): Response
    {
        $user = AuthMiddleware::user($request);
        return Response::json(Collection::summary((int) $user['id']));
    }
}
