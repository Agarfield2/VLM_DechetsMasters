<?php

declare(strict_types=1);

/** Contrat du service de reconnaissance : permet de le remplacer dans les tests. */
interface AiClient
{
    /**
     * @return array{label:string,confidence:float,slug:?string}
     * @throws RuntimeException si le service est injoignable ou refuse l'image
     */
    public function predict(string $file, string $mimeType, string $filename): array;
}
