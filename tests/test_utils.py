import pytest
from src.utils.input_validation import InputValidator, ValidationResult

def test_input_validator_basic():
    validator = InputValidator()

    # Valid prompt
    res = validator.validate("Hello, how are you?")
    assert res.is_valid is True
    assert res.sanitized_text == "Hello, how are you?"

    # Empty prompt
    res = validator.validate("   ")
    assert res.is_valid is False
    assert "cannot be empty" in res.error_message

    # Non-string input
    res = validator.validate(123) # type: ignore
    assert res.is_valid is False
    assert "must be a string" in res.error_message

def test_input_validator_length():
    validator = InputValidator(min_length=5, max_length=10)

    # Too short
    res = validator.validate("Hi")
    assert res.is_valid is False
    assert "too short" in res.error_message

    # Too long (should be valid but truncated with warning)
    res = validator.validate("This is a very long prompt")
    assert res.is_valid is True
    assert len(res.sanitized_text) == 10
    assert "truncated" in res.warning_message
