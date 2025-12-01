"""
Structured logging configuration for Learning Companion.

Provides consistent logging across all modules with proper formatting,
log levels, and optional file output.
"""

import logging
import sys
from pathlib import Path


def setup_logger(
    name: str, level: str = "INFO", log_to_file: bool = True, log_file: str | None = None
) -> logging.Logger:
    """
    Configure and return a logger with console and optional file handlers.

    Args:
        name: Logger name (typically __name__ of the module)
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_to_file: Whether to log to file in addition to console
        log_file: Custom log file path (default: logs/app.log)

    Returns:
        Configured logger instance

    Example:
        >>> logger = setup_logger(__name__)
        >>> logger.info("Application started")
        >>> logger.error("An error occurred", exc_info=True)
    """
    logger = logging.getLogger(name)

    # Set the base level
    logger.setLevel(getattr(logging, level.upper()))

    # Avoid adding duplicate handlers if logger already configured
    if logger.handlers:
        return logger

    # Create formatters
    detailed_formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)-25s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )

    simple_formatter = logging.Formatter(fmt="%(levelname)-8s | %(message)s")

    # Console Handler (user-friendly, less verbose)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)  # Only INFO and above to console
    console_handler.setFormatter(simple_formatter)
    logger.addHandler(console_handler)

    # File Handler (detailed, all levels)
    if log_to_file:
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)

        if log_file is None:
            log_file = log_dir / "app.log"
        else:
            log_file = Path(log_file)

        file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)  # Log everything to file
        file_handler.setFormatter(detailed_formatter)
        logger.addHandler(file_handler)

    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Get an existing logger or create a new one with default settings.

    Args:
        name: Logger name (typically __name__)

    Returns:
        Logger instance
    """
    return logging.getLogger(name) if logging.getLogger(name).handlers else setup_logger(name)


# Convenience function for disabling API key logging
def sanitize_for_log(data: dict, sensitive_keys: list = None) -> dict:
    """
    Remove sensitive information from data before logging.

    Args:
        data: Dictionary that may contain sensitive info
        sensitive_keys: Keys to redact (default: API keys, passwords, tokens)

    Returns:
        Sanitized copy of the data
    """
    if sensitive_keys is None:
        sensitive_keys = ["api_key", "password", "token", "secret", "apikey"]

    sanitized = data.copy()
    for key in sanitized:
        if any(sensitive in key.lower() for sensitive in sensitive_keys):
            sanitized[key] = "***REDACTED***"

    return sanitized
