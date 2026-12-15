# Tests

The AI service tests use standard-library `unittest` and mock GroundingDINO
so they do not download model weights or require a GPU.

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```