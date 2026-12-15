<?php

declare(strict_types=1);

use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

final class ValidatorTest extends TestCase
{
    /** @return array<string,array{mixed,bool}> */
    public static function emails(): array
    {
        return [
            'valide' => ['joueur@example.com', true],
            'sans arobase' => ['joueur.example.com', false],
            'vide' => ['', false],
            'pas une chaine' => [42, false],
            'trop long' => [str_repeat('a', 250) . '@x.fr', false],
        ];
    }

    #[DataProvider('emails')]
    public function testEmail(mixed $value, bool $valid): void
    {
        $this->assertSame($valid, Validator::email($value) === null);
    }

    /** @return array<string,array{mixed,bool}> */
    public static function usernames(): array
    {
        return [
            'valide' => ['Maelstrom_29', true],
            'trop court' => ['ab', false],
            'caracteres interdits' => ['a b<script>', false],
            'trop long' => [str_repeat('a', 31), false],
        ];
    }

    #[DataProvider('usernames')]
    public function testUsername(mixed $value, bool $valid): void
    {
        $this->assertSame($valid, Validator::username($value) === null);
    }

    public function testPasswordRules(): void
    {
        $this->assertNull(Validator::password('longenough'));
        $this->assertNotNull(Validator::password('court'));
        $this->assertNotNull(Validator::password(''));
        $this->assertNotNull(Validator::password(str_repeat('a', 73)), 'bcrypt tronque au-dela de 72 octets');
        $this->assertNull(Validator::password(str_repeat('a', 72)));
    }

    public function testConsentMustBeExplicitTrue(): void
    {
        $this->assertNull(Validator::consent(true));
        $this->assertNotNull(Validator::consent(false));
        $this->assertNotNull(Validator::consent('true'));
        $this->assertNotNull(Validator::consent(null));
    }
}
