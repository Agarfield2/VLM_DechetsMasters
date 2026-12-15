<?php

require_once __DIR__ . '/../services/PythonService.php';
require_once __DIR__ . '/../utils/Response.php';

class ScanController
{
    private const MAX_UPLOAD_SIZE = 10 * 1024 * 1024;
    private const ALLOWED_TYPES = [
        'image/jpeg',
        'image/png',
        'image/webp',
    ];

    public function scan(): void
    {
        if (!isset($_FILES['image']) || !is_uploaded_file($_FILES['image']['tmp_name'])) {
            Response::json(['error' => 'Une image est requise'], 400);
            return;
        }

        $upload = $_FILES['image'];
        if ($upload['error'] !== UPLOAD_ERR_OK) {
            Response::json(['error' => 'Le téléversement de l’image a échoué'], 400);
            return;
        }
        if ($upload['size'] > self::MAX_UPLOAD_SIZE) {
            Response::json(['error' => 'L’image dépasse la taille maximale de 10 Mo'], 413);
            return;
        }

        $mimeType = mime_content_type($upload['tmp_name']) ?: 'application/octet-stream';
        if (!in_array($mimeType, self::ALLOWED_TYPES, true)) {
            Response::json(['error' => 'Formats acceptés : JPEG, PNG et WebP'], 415);
            return;
        }

        try {
            $categories = isset($_POST['categories']) ? (string) $_POST['categories'] : null;
            $service = new PythonService();
            $result = $service->detect(
                $upload['tmp_name'],
                $mimeType,
                $upload['name'] ?? 'waste.jpg',
                $categories
            );
            Response::json($result);
        } catch (Throwable $error) {
            Response::json(['error' => $error->getMessage()], 502);
        }
    }
}