"""
Tests for utility modules - logging and prompt management.
"""

import pytest
import logging
import tempfile
from pathlib import Path
from unittest.mock import patch, mock_open

from learningcompanion.utils.logger import (
    setup_logger,
    get_logger,
    sanitize_for_log
)
from learningcompanion.utils.prompts import PromptManager, get_prompt_manager


class TestLogger:
    """Test logging configuration."""
    
    def test_setup_logger_basic(self):
        """Test basic logger setup."""
        logger = setup_logger("test_logger", level="INFO", log_to_file=False)
        
        assert logger.name == "test_logger"
        assert logger.level == logging.INFO
        assert len(logger.handlers) > 0
    
    def test_setup_logger_different_levels(self):
        """Test logger with different log levels."""
        for level in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]:
            logger = setup_logger(f"test_{level}", level=level, log_to_file=False)
            assert logger.level == getattr(logging, level)
    
    def test_setup_logger_with_file(self):
        """Test logger with file output."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "test.log"
            logger = setup_logger("test_file", log_to_file=True, log_file=str(log_file))
            
            logger.info("Test message")
            
            # Close all handlers before checking file (Windows requirement)
            handlers = logger.handlers[:]
            for handler in handlers:
                handler.close()
                logger.removeHandler(handler)
            
            assert log_file.exists()
            content = log_file.read_text()
            assert "Test message" in content
    
    def test_setup_logger_no_duplicate_handlers(self):
        """Test that duplicate handlers are not added."""
        logger = setup_logger("test_duplicate", log_to_file=False)
        initial_handlers = len(logger.handlers)
        
        # Call setup again
        logger = setup_logger("test_duplicate", log_to_file=False)
        
        assert len(logger.handlers) == initial_handlers
    
    def test_get_logger_creates_if_not_exists(self):
        """Test get_logger creates logger if it doesn't exist."""
        logger = get_logger("test_new_logger")
        assert logger is not None
        assert logger.name == "test_new_logger"
    
    def test_sanitize_for_log_removes_sensitive_keys(self):
        """Test sanitization of sensitive data."""
        data = {
            "api_key": "secret123",
            "password": "pass123",
            "token": "token123",
            "username": "user123"
        }
        
        sanitized = sanitize_for_log(data)
        
        assert sanitized["api_key"] == "***REDACTED***"
        assert sanitized["password"] == "***REDACTED***"
        assert sanitized["token"] == "***REDACTED***"
        assert sanitized["username"] == "user123"  # Not sensitive
    
    def test_sanitize_for_log_custom_keys(self):
        """Test sanitization with custom sensitive keys."""
        data = {
            "credit_card": "1234-5678",
            "email": "test@example.com"
        }
        
        sanitized = sanitize_for_log(data, sensitive_keys=["credit_card"])
        
        assert sanitized["credit_card"] == "***REDACTED***"
        assert sanitized["email"] == "test@example.com"
    
    def test_sanitize_for_log_case_insensitive(self):
        """Test sanitization is case-insensitive."""
        data = {
            "API_KEY": "secret",
            "ApiKey": "secret2",
            "APIKEY": "secret3"
        }
        
        sanitized = sanitize_for_log(data)
        
        assert all(v == "***REDACTED***" for v in sanitized.values())


class TestPromptManager:
    """Test prompt template management."""
    
    @pytest.fixture
    def sample_prompts_yaml(self):
        """Sample prompts YAML content."""
        return """
system_prompts:
  test_system:
    role: "You are a test assistant."
    objectives:
      - "Objective 1"
      - "Objective 2"
    constraints:
      - "Constraint 1"
    output_format:
      - "Format 1"
    safety:
      - "Safety 1"

user_prompts:
  test_user: "Generate {count} questions about {topic}."
  test_simple: "Simple prompt without variables."

metadata:
  version: "1.0.0"
"""
    
    def test_init_loads_prompts(self, sample_prompts_yaml):
        """Test PromptManager initialization."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(sample_prompts_yaml)
            f.flush()
            
            manager = PromptManager(prompts_file=f.name)
            
            assert manager._prompts is not None
            assert "system_prompts" in manager._prompts
            assert "user_prompts" in manager._prompts
    
    def test_init_file_not_found(self):
        """Test initialization with non-existent file."""
        with pytest.raises(FileNotFoundError, match="Prompts file not found"):
            PromptManager(prompts_file="nonexistent.yaml")
    
    def test_init_empty_file(self):
        """Test initialization with empty file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("")
            f.flush()
            
            with pytest.raises(ValueError, match="empty or invalid"):
                PromptManager(prompts_file=f.name)
    
    def test_get_system_prompt_basic(self, sample_prompts_yaml):
        """Test getting a system prompt."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(sample_prompts_yaml)
            f.flush()
            
            manager = PromptManager(prompts_file=f.name)
            prompt = manager.get_system_prompt("test_system")
            
            assert "You are a test assistant" in prompt
            assert "Objective 1" in prompt
            assert "Constraint 1" in prompt
            assert "Format 1" in prompt
            assert "Safety 1" in prompt
    
    def test_get_system_prompt_not_found(self, sample_prompts_yaml):
        """Test getting non-existent system prompt."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(sample_prompts_yaml)
            f.flush()
            
            manager = PromptManager(prompts_file=f.name)
            
            with pytest.raises(KeyError, match="System prompt .* not found"):
                manager.get_system_prompt("nonexistent")
    
    def test_get_user_prompt_with_variables(self, sample_prompts_yaml):
        """Test getting user prompt with variable substitution."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(sample_prompts_yaml)
            f.flush()
            
            manager = PromptManager(prompts_file=f.name)
            prompt = manager.get_user_prompt("test_user", count=5, topic="Python")
            
            assert "Generate 5 questions about Python" in prompt
    
    def test_get_user_prompt_without_variables(self, sample_prompts_yaml):
        """Test getting user prompt without variables."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(sample_prompts_yaml)
            f.flush()
            
            manager = PromptManager(prompts_file=f.name)
            prompt = manager.get_user_prompt("test_simple")
            
            assert prompt == "Simple prompt without variables."
    
    def test_get_user_prompt_missing_variable(self, sample_prompts_yaml):
        """Test error when required variable is missing."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(sample_prompts_yaml)
            f.flush()
            
            manager = PromptManager(prompts_file=f.name)
            
            with pytest.raises(ValueError, match="Missing required variable"):
                manager.get_user_prompt("test_user", count=5)  # Missing 'topic'
    
    def test_get_user_prompt_not_found(self, sample_prompts_yaml):
        """Test getting non-existent user prompt."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(sample_prompts_yaml)
            f.flush()
            
            manager = PromptManager(prompts_file=f.name)
            
            with pytest.raises(KeyError, match="User prompt .* not found"):
                manager.get_user_prompt("nonexistent")
    
    def test_get_prompt_manager_singleton(self, sample_prompts_yaml):
        """Test that get_prompt_manager returns singleton."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(sample_prompts_yaml)
            f.flush()
            
            manager1 = get_prompt_manager(prompts_file=f.name)
            manager2 = get_prompt_manager(prompts_file=f.name)
            
            # Should be the same instance (cached)
            assert manager1 is manager2
    
    def test_system_prompt_formatting_with_all_sections(self, sample_prompts_yaml):
        """Test that all sections are formatted correctly."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(sample_prompts_yaml)
            f.flush()
            
            manager = PromptManager(prompts_file=f.name)
            prompt = manager.get_system_prompt("test_system")
            
            # Check all sections are present and formatted
            assert "You are a test assistant." in prompt
            assert "Objectives:" in prompt
            assert "- Objective 1" in prompt
            assert "Constraints:" in prompt
            assert "- Constraint 1" in prompt
            assert "Output Format:" in prompt
            assert "- Format 1" in prompt
            assert "Safety Guidelines:" in prompt
            assert "- Safety 1" in prompt
    
    def test_system_prompt_with_partial_sections(self):
        """Test system prompt with only some sections."""
        yaml_content = """
system_prompts:
  partial:
    role: "Test role."
    objectives:
      - "Objective 1"
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(yaml_content)
            f.flush()
            
            manager = PromptManager(prompts_file=f.name)
            prompt = manager.get_system_prompt("partial")
            
            assert "Test role." in prompt
            assert "Objectives:" in prompt
            assert "Constraints:" not in prompt  # Should not appear