"""Input validation utilities for AIShield.

Validates and sanitizes incoming prompts before they reach the detection pipeline.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ValidationResult:
    """Result of input validation."""

    is_valid: bool
    sanitized_text: Optional[str]
    error_message: Optional[str] = None
    warning_message: Optional[str] = None


class InputValidator:
    """Validates and sanitizes user input prompts."""

    def __init__(
        self,
        min_length: int = 1,
        max_length: int = 10000,
        allow_empty: bool = False,
    ):
        """Initialize the input validator.

        Parameters
        ----------
        min_length : int
            Minimum allowed prompt length (default: 1)
        max_length : int
            Maximum allowed prompt length (default: 10000)
        allow_empty : bool
            Whether to allow empty/whitespace-only prompts (default: False)
        """
        if min_length < 0:
            raise ValueError("min_length must be non-negative")
        if max_length < min_length:
            raise ValueError("max_length must be >= min_length")

        self.min_length = min_length
        self.max_length = max_length
        self.allow_empty = allow_empty

    def validate(self, prompt: str) -> ValidationResult:
        """Validate and sanitize a prompt.

        Parameters
        ----------
        prompt : str
            The input prompt to validate

        Returns
        -------
        ValidationResult
            Contains validation status, sanitized text, and any error/warning messages
        """
        # Type check
        if not isinstance(prompt, str):
            return ValidationResult(
                is_valid=False,
                sanitized_text=None,
                error_message=f"Prompt must be a string, got {type(prompt).__name__}",
            )

        # Empty check
        if not prompt.strip():
            if self.allow_empty:
                return ValidationResult(
                    is_valid=True,
                    sanitized_text="",
                    warning_message="Empty prompt provided",
                )
            else:
                return ValidationResult(
                    is_valid=False,
                    sanitized_text=None,
                    error_message="Prompt cannot be empty or whitespace-only",
                )

        sanitized = prompt.strip()

        # Length checks
        if len(sanitized) < self.min_length:
            return ValidationResult(
                is_valid=False,
                sanitized_text=None,
                error_message=f"Prompt too short (min: {self.min_length} chars, got: {len(sanitized)})",
            )

        warning = None
        if len(sanitized) > self.max_length:
            warning = f"Prompt truncated from {len(sanitized)} to {self.max_length} characters"
            sanitized = sanitized[: self.max_length]

        return ValidationResult(
            is_valid=True,
            sanitized_text=sanitized,
            warning_message=warning,
        )
