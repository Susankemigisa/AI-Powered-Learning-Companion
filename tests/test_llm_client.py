"""
Tests for LLMClient - AI question generation and evaluation.
"""

import json
import pytest
from unittest.mock import Mock, patch, MagicMock
from learningcompanion.services.llm_client import LLMClient
from learningcompanion.models.question import FreeformQuestion, MCQQuestion


@pytest.fixture
def mock_openai_client():
    """Mock OpenAI client to avoid actual API calls."""
    with patch('learningcompanion.services.llm_client.OpenAI') as mock:
        yield mock


@pytest.fixture
def llm_client(mock_openai_client):
    """Create LLMClient with mocked OpenAI."""
    with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key-123'}):
        client = LLMClient(api_key='test-key-123')
        return client


class TestLLMClientInitialization:
    """Test LLMClient initialization and configuration."""
    
    def test_init_with_api_key(self, mock_openai_client):
        """Test initialization with explicit API key."""
        client = LLMClient(api_key='test-key-123')
        assert client.api_key == 'test-key-123'
        assert client.model == 'gpt-4o-mini'
    
    def test_init_with_custom_model(self, mock_openai_client):
        """Test initialization with custom model."""
        client = LLMClient(api_key='test-key', model='gpt-4')
        assert client.model == 'gpt-4'
    
    def test_init_without_api_key_raises_error(self, mock_openai_client):
        """Test that missing API key raises ValueError."""
        # Clear environment and prevent .env loading
        with patch.dict('os.environ', {}, clear=True):
            with patch('learningcompanion.services.llm_client.load_dotenv'):  # Prevent .env loading
                with pytest.raises(ValueError, match="OpenAI API key not found"):
                    LLMClient()
    
    def test_init_loads_prompt_manager(self, mock_openai_client):
        """Test that PromptManager is loaded on initialization."""
        client = LLMClient(api_key='test-key')
        assert client.prompt_manager is not None


class TestQuestionGeneration:
    """Test AI question generation."""
    
    def test_generate_questions_success(self, llm_client):
        """Test successful question generation."""
        # Mock API response
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = json.dumps([
            {
                "type": "mcq",
                "question": "What is Python?",
                "options": ["A language", "A snake", "A tool", "A framework"],
                "correct_answer": "A language"
            },
            {
                "type": "freeform",
                "question": "Explain list comprehension.",
                "correct_answer": "A concise way to create lists in Python"
            }
        ])
        
        llm_client.client.chat.completions.create = Mock(return_value=mock_response)
        
        questions = llm_client.generate_questions("Python basics", num_questions=2, num_mcq=1, num_freeform=1)
        
        assert len(questions) == 2
        assert isinstance(questions[0], MCQQuestion)
        assert isinstance(questions[1], FreeformQuestion)
        assert questions[0].question_text == "What is Python?"
        assert questions[1].question_text == "Explain list comprehension."
    
    def test_generate_questions_validates_counts(self, llm_client):
        """Test that question counts are validated."""
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = json.dumps([
            {
                "type": "mcq",
                "question": "Test?",
                "options": ["A", "B", "C", "D"],
                "correct_answer": "A"
            }
        ])
        
        llm_client.client.chat.completions.create = Mock(return_value=mock_response)
        
        # If num_mcq + num_freeform != num_questions, it should adjust
        questions = llm_client.generate_questions("Test", num_questions=5, num_mcq=2, num_freeform=2)
        
        # Should have called the API with adjusted counts
        assert llm_client.client.chat.completions.create.called
    
    def test_generate_questions_handles_api_error(self, llm_client):
        """Test handling of API errors."""
        llm_client.client.chat.completions.create = Mock(side_effect=Exception("API Error"))
        
        with pytest.raises(Exception, match="API Error"):
            llm_client.generate_questions("Test topic")
    
    def test_generate_questions_with_markdown_response(self, llm_client):
        """Test parsing response with markdown code blocks."""
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = """```json
        [
            {
                "type": "mcq",
                "question": "Test?",
                "options": ["A", "B", "C", "D"],
                "correct_answer": "A"
            }
        ]
        ```"""
        
        llm_client.client.chat.completions.create = Mock(return_value=mock_response)
        
        questions = llm_client.generate_questions("Test", num_questions=1, num_mcq=1, num_freeform=0)
        
        assert len(questions) == 1
        assert questions[0].question_text == "Test?"


class TestResponseParsing:
    """Test parsing of LLM responses."""
    
    def test_parse_question_response_valid_json(self, llm_client):
        """Test parsing valid JSON response."""
        response_text = json.dumps([
            {
                "type": "mcq",
                "question": "What is 2+2?",
                "options": ["3", "4", "5", "6"],
                "correct_answer": "4"
            }
        ])
        
        questions = llm_client._parse_question_response(response_text, "Math")
        
        assert len(questions) == 1
        assert questions[0].question_text == "What is 2+2?"
        assert questions[0].correct_answer == "4"
    
    def test_parse_question_response_invalid_json(self, llm_client):
        """Test handling of invalid JSON."""
        with pytest.raises(ValueError, match="Invalid JSON response"):
            llm_client._parse_question_response("Not valid JSON", "Topic")
    
    def test_parse_question_response_unknown_type(self, llm_client):
        """Test handling of unknown question types."""
        response_text = json.dumps([
            {
                "type": "unknown",
                "question": "Test?",
                "correct_answer": "Answer"
            }
        ])
        
        questions = llm_client._parse_question_response(response_text, "Topic")
        
        # Should skip unknown types
        assert len(questions) == 0
    
    def test_parse_question_response_mixed_types(self, llm_client):
        """Test parsing response with mixed question types."""
        response_text = json.dumps([
            {
                "type": "mcq",
                "question": "MCQ?",
                "options": ["A", "B", "C", "D"],
                "correct_answer": "A"
            },
            {
                "type": "freeform",
                "question": "Freeform?",
                "correct_answer": "Answer"
            }
        ])
        
        questions = llm_client._parse_question_response(response_text, "Topic")
        
        assert len(questions) == 2
        assert isinstance(questions[0], MCQQuestion)
        assert isinstance(questions[1], FreeformQuestion)


class TestFreeformEvaluation:
    """Test freeform answer evaluation."""
    
    def test_evaluate_freeform_correct(self, llm_client):
        """Test evaluation of correct answer."""
        question = FreeformQuestion(
            question_text="What is Python?",
            correct_answer="A programming language",
            topic="Programming"
        )
        
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "VERDICT: CORRECT\nFEEDBACK: Good answer!"
        
        llm_client.client.chat.completions.create = Mock(return_value=mock_response)
        
        is_correct, feedback = llm_client.evaluate_freeform_answer(question, "A programming language")
        
        assert is_correct is True
        assert "Good answer" in feedback
    
    def test_evaluate_freeform_incorrect(self, llm_client):
        """Test evaluation of incorrect answer."""
        question = FreeformQuestion(
            question_text="What is Python?",
            correct_answer="A programming language",
            topic="Programming"
        )
        
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "VERDICT: INCORRECT\nFEEDBACK: Not quite right."
        
        llm_client.client.chat.completions.create = Mock(return_value=mock_response)
        
        is_correct, feedback = llm_client.evaluate_freeform_answer(question, "A snake")
        
        assert is_correct is False
        assert "Not quite right" in feedback
    
    def test_evaluate_handles_api_error(self, llm_client):
        """Test handling of API error during evaluation."""
        question = FreeformQuestion(
            question_text="Test?",
            correct_answer="Answer",
            topic="Test"
        )
        
        llm_client.client.chat.completions.create = Mock(side_effect=Exception("API Error"))
        
        with pytest.raises(Exception, match="API Error"):
            llm_client.evaluate_freeform_answer(question, "User answer")


class TestEvaluationParsing:
    """Test parsing of evaluation responses."""
    
    def test_parse_evaluation_standard_format(self, llm_client):
        """Test parsing standard VERDICT/FEEDBACK format."""
        response = "VERDICT: CORRECT\nFEEDBACK: Great job!"
        
        is_correct, feedback = llm_client._parse_evaluation_response(response)
        
        assert is_correct is True
        assert feedback == "Great job!"
    
    def test_parse_evaluation_case_insensitive(self, llm_client):
        """Test parsing is case-insensitive."""
        response = "verdict: incorrect\nfeedback: Try again."
        
        is_correct, feedback = llm_client._parse_evaluation_response(response)
        
        assert is_correct is False
        assert feedback == "Try again."
    
    def test_parse_evaluation_fallback_correct(self, llm_client):
        """Test fallback parsing for correct answers."""
        response = "The answer is correct because it matches the concept."
        
        is_correct, feedback = llm_client._parse_evaluation_response(response)
        
        assert is_correct is True
    
    def test_parse_evaluation_fallback_incorrect(self, llm_client):
        """Test fallback parsing for incorrect answers."""
        response = "The answer is incorrect because it's wrong."
        
        is_correct, feedback = llm_client._parse_evaluation_response(response)
        
        assert is_correct is False
    
    def test_parse_evaluation_malformed(self, llm_client):
        """Test handling of malformed evaluation response."""
        response = "Some random text without verdict"
        
        is_correct, feedback = llm_client._parse_evaluation_response(response)
        
        # Should default to False with raw response as feedback
        assert is_correct is False
        assert feedback == response


class TestConnectionAndInfo:
    """Test connection testing and info methods."""
    
    def test_test_connection_success(self, llm_client):
        """Test successful API connection."""
        mock_response = MagicMock()
        llm_client.client.chat.completions.create = Mock(return_value=mock_response)
        
        result = llm_client.test_connection()
        
        assert result is True
        assert llm_client.client.chat.completions.create.called
    
    def test_test_connection_failure(self, llm_client):
        """Test failed API connection."""
        llm_client.client.chat.completions.create = Mock(side_effect=Exception("Connection failed"))
        
        result = llm_client.test_connection()
        
        assert result is False
    
    def test_get_model_info(self, llm_client):
        """Test getting model information."""
        info = llm_client.get_model_info()
        
        assert info['model'] == 'gpt-4o-mini'
        assert info['api_key_set'] is True
        assert info['api_key_prefix'] == 'test-key-1...'
    
    def test_repr(self, llm_client):
        """Test string representation."""
        repr_str = repr(llm_client)
        
        assert 'LLMClient' in repr_str
        assert 'gpt-4o-mini' in repr_str