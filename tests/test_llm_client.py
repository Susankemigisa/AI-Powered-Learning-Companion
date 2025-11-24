"""
Unit tests for LLMClient class.

NOTE: These tests do NOT call the real OpenAI API.
They test the internal logic and parsing methods.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from learningcompanion.services.llm_client import LLMClient
from learningcompanion.models.question import MCQQuestion, FreeformQuestion


class TestLLMClientInitialization:
    """Tests for LLMClient initialization."""
    
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key-123'})
    def test_initialization_with_env_key(self):
        """Test initializing with API key from environment."""
        client = LLMClient()
        assert client.api_key == 'test-key-123'
        assert client.model == 'gpt-4o-mini'
    
    @patch.dict('os.environ', {}, clear=True)
    def test_initialization_with_parameter_key(self):
        """Test initializing with API key as parameter."""
        client = LLMClient(api_key='param-key-456')
        assert client.api_key == 'param-key-456'
    
    @patch('learningcompanion.services.llm_client.load_dotenv')
    @patch.dict('os.environ', {}, clear=True)
    def test_initialization_without_key_raises_error(self, mock_load_dotenv):
        """Test that missing API key raises ValueError."""
        with pytest.raises(ValueError) as excinfo:
            LLMClient()
        
        assert "API key not found" in str(excinfo.value)
    
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_custom_model(self):
        """Test initializing with custom model."""
        client = LLMClient(model='gpt-4')
        assert client.model == 'gpt-4'


class TestPromptBuilding:
    """Tests for prompt construction."""
    
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_build_question_generation_prompt(self):
        """Test building the question generation prompt."""
        client = LLMClient()
        
        prompt = client._build_question_generation_prompt(
            topic="Python Lists",
            num_mcq=3,
            num_freeform=2
        )
        
        assert "Python Lists" in prompt
        assert "3 multiple choice" in prompt
        assert "2 freeform" in prompt
        assert "JSON" in prompt
        assert "type" in prompt
        assert "question" in prompt
    
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_build_evaluation_prompt(self):
        """Test building the evaluation prompt."""
        client = LLMClient()
        
        question = FreeformQuestion(
            question_text="What is recursion?",
            correct_answer="A function that calls itself",
            topic="Programming"
        )
        
        prompt = client._build_evaluation_prompt(
            question=question,
            user_answer="A function that invokes itself"
        )
        
        assert "What is recursion?" in prompt
        assert "A function that calls itself" in prompt
        assert "A function that invokes itself" in prompt
        assert "VERDICT" in prompt
        assert "FEEDBACK" in prompt


class TestResponseParsing:
    """Tests for parsing LLM responses."""
    
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_parse_valid_json_response(self):
        """Test parsing a valid JSON response."""
        client = LLMClient()
        
        response_text = '''[
            {
                "type": "mcq",
                "question": "What is 2 + 2?",
                "options": ["2", "3", "4", "5"],
                "correct_answer": "4"
            },
            {
                "type": "freeform",
                "question": "Explain addition",
                "correct_answer": "Combining numbers"
            }
        ]'''
        
        questions = client._parse_question_response(response_text, "Math")
        
        assert len(questions) == 2
        assert isinstance(questions[0], MCQQuestion)
        assert isinstance(questions[1], FreeformQuestion)
        assert questions[0].question_text == "What is 2 + 2?"
        assert questions[0].topic == "Math"
        assert questions[0].source == "llm"
    
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_parse_json_with_markdown_blocks(self):
        """Test parsing JSON wrapped in markdown code blocks."""
        client = LLMClient()
        
        response_text = '''```json
        [
            {
                "type": "mcq",
                "question": "Test?",
                "options": ["A", "B"],
                "correct_answer": "A"
            }
        ]
        ```'''
        
        questions = client._parse_question_response(response_text, "Test")
        
        assert len(questions) == 1
        assert questions[0].question_text == "Test?"
    
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_parse_invalid_json_raises_error(self):
        """Test that invalid JSON raises ValueError."""
        client = LLMClient()
        
        response_text = "This is not valid JSON at all!"
        
        with pytest.raises(ValueError) as excinfo:
            client._parse_question_response(response_text, "Test")
        
        assert "Invalid JSON" in str(excinfo.value)
    
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_parse_evaluation_correct(self):
        """Test parsing a CORRECT evaluation."""
        client = LLMClient()
        
        response_text = """VERDICT: CORRECT
FEEDBACK: Your answer demonstrates good understanding."""
        
        is_correct, feedback = client._parse_evaluation_response(response_text)
        
        assert is_correct is True
        assert "demonstrates good understanding" in feedback
    
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_parse_evaluation_incorrect(self):
        """Test parsing an INCORRECT evaluation."""
        client = LLMClient()
        
        response_text = """VERDICT: INCORRECT
FEEDBACK: You missed the key concept."""
        
        is_correct, feedback = client._parse_evaluation_response(response_text)
        
        assert is_correct is False
        assert "missed the key concept" in feedback
    
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_parse_evaluation_fallback(self):
        """Test fallback parsing when format is not followed."""
        client = LLMClient()
        
        response_text = "The answer is correct because it covers the main points."
        
        is_correct, feedback = client._parse_evaluation_response(response_text)
        
        # Should detect "correct" in text
        assert is_correct is True
        assert len(feedback) > 0


class TestModelInfo:
    """Tests for utility methods."""
    
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key-123456789'})
    def test_get_model_info(self):
        """Test getting model information."""
        client = LLMClient()
        
        info = client.get_model_info()
        
        assert info["model"] == "gpt-4o-mini"
        assert info["api_key_set"] is True
        assert "test-key-1" in info["api_key_prefix"]  # First 10 chars + "..."
    
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_repr(self):
        """Test string representation."""
        client = LLMClient()
        
        repr_str = repr(client)
        
        assert "LLMClient" in repr_str
        assert "gpt-4o-mini" in repr_str


class TestErrorHandling:
    """Tests for error handling."""
    
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_parse_empty_json_array(self):
        """Test handling empty JSON array."""
        client = LLMClient()
        
        response_text = "[]"
        questions = client._parse_question_response(response_text, "Test")
        
        assert len(questions) == 0
    
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_parse_with_unknown_question_type(self):
        """Test handling unknown question types."""
        client = LLMClient()
        
        response_text = '''[
            {
                "type": "unknown_type",
                "question": "Test?",
                "correct_answer": "Answer"
            },
            {
                "type": "mcq",
                "question": "Valid?",
                "options": ["A", "B"],
                "correct_answer": "A"
            }
        ]'''
        
        questions = client._parse_question_response(response_text, "Test")
        
        # Should skip unknown type but include valid MCQ
        assert len(questions) == 1
        assert questions[0].question_text == "Valid?"
    
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'})
    def test_parse_with_missing_fields(self):
        """Test handling questions with missing required fields."""
        client = LLMClient()
        
        response_text = '''[
            {
                "type": "mcq",
                "question": "Missing options"
            },
            {
                "type": "mcq",
                "question": "Valid?",
                "options": ["A", "B"],
                "correct_answer": "A"
            }
        ]'''
        
        questions = client._parse_question_response(response_text, "Test")
        
        # Should skip invalid question but include valid one
        assert len(questions) == 1


# NOTE: We do NOT test actual API calls to avoid:
# 1. Requiring real API keys in CI/CD
# 2. Incurring API costs
# 3. Slow tests
# 4. Network dependency
#
# The actual API integration should be tested manually or in integration tests.