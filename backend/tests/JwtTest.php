<?php

declare(strict_types=1);

use PHPUnit\Framework\TestCase;

final class JwtTest extends TestCase
{
    private const SECRET = 'a-very-long-secret-of-at-least-32-chars!!';

    public function testRoundTrip(): void
    {
        $token = Jwt::encode(['sub' => 7], self::SECRET, 60, 1000);
        $claims = Jwt::decode($token, self::SECRET, 1030);
        $this->assertSame(7, $claims['sub']);
        $this->assertSame(1060, $claims['exp']);
    }

    public function testExpiredTokenIsRejected(): void
    {
        $token = Jwt::encode(['sub' => 7], self::SECRET, 60, 1000);
        $this->expectException(InvalidArgumentException::class);
        Jwt::decode($token, self::SECRET, 1061);
    }

    public function testTamperedPayloadIsRejected(): void
    {
        [$h, $b, $s] = explode('.', Jwt::encode(['sub' => 7], self::SECRET, 60));
        $forged = rtrim(strtr(base64_encode('{"sub":1,"exp":9999999999}'), '+/', '-_'), '=');
        $this->expectException(InvalidArgumentException::class);
        Jwt::decode("$h.$forged.$s", self::SECRET);
    }

    public function testWrongSecretIsRejected(): void
    {
        $token = Jwt::encode(['sub' => 7], self::SECRET, 60);
        $this->expectException(InvalidArgumentException::class);
        Jwt::decode($token, 'another-secret-that-is-also-long-enough-123');
    }

    public function testAlgNoneIsRejected(): void
    {
        $b64 = static fn (string $s): string => rtrim(strtr(base64_encode($s), '+/', '-_'), '=');
        $token = $b64('{"alg":"none","typ":"JWT"}') . '.' . $b64('{"sub":1,"exp":9999999999}') . '.';
        $this->expectException(InvalidArgumentException::class);
        Jwt::decode($token, self::SECRET);
    }

    public function testShortSecretIsRefused(): void
    {
        $this->expectException(RuntimeException::class);
        Jwt::encode(['sub' => 1], 'short', 60);
    }

    public function testGarbageIsRejected(): void
    {
        $this->expectException(InvalidArgumentException::class);
        Jwt::decode('pas-un-jeton', self::SECRET);
    }
}
