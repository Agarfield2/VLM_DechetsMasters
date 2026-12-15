<?php

declare(strict_types=1);

// Chargement automatique minimal : une classe = un fichier du meme nom dans un de ces dossiers.
spl_autoload_register(static function (string $class): void {
    foreach (['utils', 'config', 'models', 'middleware', 'services', 'controllers'] as $dir) {
        $file = __DIR__ . '/' . $dir . '/' . $class . '.php';
        if (is_file($file)) {
            require_once $file;
            return;
        }
    }
});
