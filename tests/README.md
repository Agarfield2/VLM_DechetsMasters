# Tests

The AI service unit and HTTP API tests use `unittest` and mock GroundingDINO.
They do not download model weights or require a GPU. Install the AI service
requirements before running them.

Coverage includes health and detection endpoints, multipart uploads, invalid
files and categories, upload size limits, the response contract, and
sanitized inference errors.

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```