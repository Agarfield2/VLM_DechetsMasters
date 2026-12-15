<?php

declare(strict_types=1);

/** Faux service IA : renvoie la prediction configuree ou echoue, et memorise les appels. */
final class FakeAi implements AiClient
{
    public int $calls = 0;
    public ?string $lastFilename = null;

    /** @param array{label:string,confidence:float,slug:?string}|Throwable $answer */
    public function __construct(private array|Throwable $answer)
    {
    }

    public function predict(string $file, string $mimeType, string $filename): array
    {
        $this->calls++;
        $this->lastFilename = $filename;
        if ($this->answer instanceof Throwable) {
            throw $this->answer;
        }
        return $this->answer;
    }
}
