<?php

declare(strict_types=1);

final class CardController
{
    public function index(Request $request): Response
    {
        $q = $request->query;
        $cards = Card::search([
            'family' => isset($q['family']) ? (string) $q['family'] : null,
            'rarity' => isset($q['rarity']) ? (string) $q['rarity'] : null,
            'q' => isset($q['q']) ? trim((string) $q['q']) : null,
            'sort' => isset($q['sort']) ? (string) $q['sort'] : null,
        ]);
        return Response::json(['count' => count($cards), 'cards' => $cards]);
    }

    /** @param array<string,string> $params */
    public function show(Request $request, array $params): Response
    {
        $card = Card::findBySlug($params['slug']);
        if ($card === null) {
            throw new HttpException(404, 'Carte introuvable');
        }
        return Response::json(['card' => $card]);
    }

    public function meta(): Response
    {
        return Response::json(Card::meta());
    }
}
