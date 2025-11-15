# Documentation: tests/applications/cli/test_collection_consent.py

## File Metadata
- **Path**: `tests/applications/cli/test_collection_consent.py`
- **Size**: 3521 bytes
- **Lines**: 104
- **Last Modified**: 2025-11-15T12:43:50.114295

## Original Source

```python
"""
Tests for the revised data collection consent mechanism in the cli/learning module.
"""

from pathlib import Path
from unittest.mock import patch

import pytest

from gpt_engineer.applications.cli.learning import (
    ask_collection_consent,
    check_collection_consent,
)


# Use a fixture to clean up created files after each test
@pytest.fixture
def cleanup():
    yield
    if Path(".gpte_consent").exists():
        Path(".gpte_consent").unlink()


"""
Test the following 4 scenarios for check_collection_consent():
    * The .gpte_consent file exists and its content is "true".
    * The .gpte_consent file exists but its content is not "true".
    * The .gpte_consent file does not exist and the user gives consent when asked.
    * The .gpte_consent file does not exist and the user does not give consent when asked.
"""


def test_check_consent_file_exists_and_true(cleanup):
    Path(".gpte_consent").write_text("true")
    assert check_collection_consent() is True


def test_check_consent_file_exists_and_false(cleanup):
    Path(".gpte_consent").write_text("false")
    with patch("builtins.input", side_effect=["n"]):
        assert check_collection_consent() is False


def test_check_consent_file_not_exists_and_user_says_yes(cleanup):
    with patch("builtins.input", side_effect=["y"]):
        assert check_collection_consent() is True
    assert Path(".gpte_consent").exists()
    assert Path(".gpte_consent").read_text() == "true"


def test_check_consent_file_not_exists_and_user_says_no(cleanup):
    with patch("builtins.input", side_effect=["n"]):
        assert check_collection_consent() is False
    assert not Path(".gpte_consent").exists()


"""
Test the following 4 scenarios for ask_collection_consent():
    1. The user immediately gives consent with "y":
        * The .gpte_consent file is created with content "true".
        * The function returns True.
    2. The user immediately denies consent with "n":
        * The .gpte_consent file is not created.
        * The function returns False.
    3. The user first provides an invalid response, then gives consent with "y":
        * The user is re-prompted after the invalid input.
        * The .gpte_consent file is created with content "true".
        * The function returns True.
    4. The user first provides an invalid response, then denies consent with "n":
        * The user is re-prompted after the invalid input.
        * The .gpte_consent file is not created.
        * The function returns False.
"""


def test_ask_collection_consent_yes(cleanup):
    with patch("builtins.input", side_effect=["y"]):
        result = ask_collection_consent()
    assert Path(".gpte_consent").exists()
    assert Path(".gpte_consent").read_text() == "true"
    assert result is True


def test_ask_collection_consent_no(cleanup):
    with patch("builtins.input", side_effect=["n"]):
        result = ask_collection_consent()
    assert not Path(".gpte_consent").exists()
    assert result is False


def test_ask_collection_consent_invalid_then_yes(cleanup):
    with patch("builtins.input", side_effect=["invalid", "y"]):
        result = ask_collection_consent()
    assert Path(".gpte_consent").exists()
    assert Path(".gpte_consent").read_text() == "true"
    assert result is True


def test_ask_collection_consent_invalid_then_no(cleanup):
    with patch("builtins.input", side_effect=["invalid", "n"]):
        result = ask_collection_consent()
    assert not Path(".gpte_consent").exists()
    assert result is False

```

## High-Level Overview

This Python module contains:
- 0 class(es)
- 9 function(s)
- 7 import statement(s)

**Module Docstring:**
Tests for the revised data collection consent mechanism in the cli/learning module.


## Detailed Analysis

### Function: `cleanup`

Defined at approximate position 355

### Function: `test_check_consent_file_exists_and_true`

Defined at approximate position 837

### Function: `test_check_consent_file_exists_and_false`

Defined at approximate position 984

### Function: `test_check_consent_file_not_exists_and_user_says_yes`

Defined at approximate position 1191

### Function: `test_check_consent_file_not_exists_and_user_says_no`

Defined at approximate position 1460

### Function: `test_ask_collection_consent_yes`

Defined at approximate position 2513

### Function: `test_ask_collection_consent_no`

Defined at approximate position 2779

### Function: `test_ask_collection_consent_invalid_then_yes`

Defined at approximate position 2994

### Function: `test_ask_collection_consent_invalid_then_no`

Defined at approximate position 3284



## Usage Examples

```python
# Import from tests/applications/cli/test_collection_consent.py
from tests.applications.cli.test_collection_consent import ClassName
```


## Related Files

No explicit file relationships detected.


## Performance & Security Notes

No specific performance or security concerns identified in automated analysis.


## Testing

Expected test file: `tests/applications/cli/test_collection_consent_test.py`


---
*Generated by Repo Book Generator v1.0.0*
