# Manual Tests

These are interactive test scripts that require user input.

## Running Manual Tests

Run individual tests directly with Python (NOT with pytest):

```bash
python manual_tests/test_llm_manual.py
python manual_tests/test_generate_manual.py
python manual_tests/test_practice_test_manual.py
```

**Important**: Do NOT run these with pytest as they require stdin input.

## Files

- `test_generate_manual.py` - Test question generation
- `test_llm_manual.py` - Test LLM client
- `test_manager_manual.py` - Test quiz manager
- `test_practice_test_manual.py` - Test practice and test modes
- `test_stats_manage_manual.py` - Test statistics and management

## Note

These tests are excluded from pytest's test collection automatically.
