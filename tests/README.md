# Tests

The AI service tests use `unittest` and mock GroundingDINO so they do not
download model weights or require a GPU. Install the AI service requirements
before running them.

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```