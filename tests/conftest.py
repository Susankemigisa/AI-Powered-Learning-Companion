"""
Pytest configuration and shared fixtures.

This file contains fixtures that are available to all tests.
"""

import os
import pytest
import tempfile
from pathlib import Path
from unittest.mock import patch


@pytest.fixture(autouse=True)
def mock_env_variables():
    """Mock environment variables for all tests."""
    with patch.dict(os.environ, {
        'OPENAI_API_KEY': 'test-key-for-testing-only',
    }, clear=False):
        yield


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def temp_json_file(temp_dir):
    """Create a temporary JSON file for testing."""
    json_file = temp_dir / "test_questions.json"
    json_file.write_text('[]')
    return json_file


@pytest.fixture
def sample_mcq_data():
    """Sample MCQ question data."""
    return {
        "type": "mcq",
        "question": "What is 2 + 2?",
        "options": ["3", "4", "5", "6"],
        "correct_answer": "4",
        "topic": "Math",
        "source": "test"
    }


@pytest.fixture
def sample_freeform_data():
    """Sample freeform question data."""
    return {
        "type": "freeform",
        "question": "Explain photosynthesis.",
        "correct_answer": "The process by which plants convert light into energy.",
        "topic": "Biology",
        "source": "test"
    }


@pytest.fixture
def sample_prompts_yaml():
    """Sample prompts YAML content for testing."""
    return """
system_prompts:
  question_generator:
    role: "You are an expert educational content creator."
    objectives:
      - "Generate high-quality questions"
      - "Test understanding"
    constraints:
      - "Be factually accurate"
    output_format:
      - "Return valid JSON"
    safety:
      - "Avoid harmful content"

  answer_evaluator:
    role: "You are an expert teacher."
    objectives:
      - "Evaluate answers fairly"
    constraints:
      - "Be thorough"
    output_format:
      - "Follow VERDICT/FEEDBACK structure"
    safety:
      - "Never accept harmful answers"

user_prompts:
  generate_questions: |
    Generate {num_questions} questions about: {topic}
    Create {num_mcq} MCQ and {num_freeform} freeform questions.
  
  evaluate_freeform: |
    Question: {question_text}
    Reference: {correct_answer}
    Student's Answer: {user_answer}
    
    Respond with VERDICT and FEEDBACK.

metadata:
  version: "1.0.0"
"""


@pytest.fixture
def prompts_file(temp_dir, sample_prompts_yaml):
    """Create a temporary prompts.yaml file."""
    prompts_path = temp_dir / "prompts.yaml"
    prompts_path.write_text(sample_prompts_yaml)
    return prompts_path


# Markers for categorizing tests
def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line("markers", "unit: Unit tests")
    config.addinivalue_line("markers", "integration: Integration tests")
    config.addinivalue_line("markers", "slow: Slow tests")
    config.addinivalue_line("markers", "llm: LLM-dependent tests")
    config.addinivalue_line("markers", "database: Database tests")


# Custom test collection
def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers automatically."""
    for item in items:
        # Add 'unit' marker to all tests by default
        if not any(marker in item.keywords for marker in ['integration', 'slow', 'llm']):
            item.add_marker(pytest.mark.unit)
        
        # Add 'llm' marker to tests that use LLM fixtures
        if 'llm_client' in getattr(item, 'fixturenames', []):
            item.add_marker(pytest.mark.llm)