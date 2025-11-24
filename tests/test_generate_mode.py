"""
Unit tests for GenerateMode class.

Tests the question generation workflow without actual user interaction.
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from learningcompanion.modes.generate_mode import GenerateMode
from learningcompanion.models import MCQQuestion, FreeformQuestion, QuizManager
from learningcompanion.services import LLMClient


@pytest.fixture
def mock_quiz_manager(tmp_path):
    """Create a mock QuizManager."""
    data_file = tmp_path / "test_questions.json"
    manager = QuizManager(data_file=str(data_file))
    return manager


@pytest.fixture
def mock_llm_client():
    """Create a mock LLMClient."""
    client = Mock(spec=LLMClient)
    client.model = "gpt-4o-mini"
    return client


@pytest.fixture
def generate_mode(mock_quiz_manager, mock_llm_client):
    """Create a GenerateMode instance."""
    return GenerateMode(mock_quiz_manager, mock_llm_client)


class TestGenerateModeDisplay:
    """Tests for display methods."""
    
    def test_display_mcq_question(self, generate_mode, capsys):
        """Test displaying an MCQ question."""
        question = MCQQuestion(
            question_text="What is 2 + 2?",
            correct_answer="4",
            options=["2", "3", "4", "5"],
            topic="Math"
        )
        
        generate_mode._display_question(question)
        
        captured = capsys.readouterr()
        assert "What is 2 + 2?" in captured.out
        assert "MCQ" in captured.out
        assert "Math" in captured.out
        assert "4" in captured.out
        assert "✓" in captured.out  # Shows correct answer marker
    
    def test_display_freeform_question(self, generate_mode, capsys):
        """Test displaying a freeform question."""
        question = FreeformQuestion(
            question_text="Explain recursion",
            correct_answer="A function that calls itself",
            topic="Python"
        )
        
        generate_mode._display_question(question)
        
        captured = capsys.readouterr()
        assert "Explain recursion" in captured.out
        assert "FREEFORM" in captured.out
        assert "Python" in captured.out
        assert "A function that calls itself" in captured.out


class TestGenerateModeInputValidation:
    """Tests for input validation methods."""
    
    @patch('builtins.input', return_value='Python Lists')
    def test_get_topic_valid(self, mock_input, generate_mode):
        """Test getting a valid topic."""
        topic = generate_mode._get_topic()
        assert topic == "Python Lists"
    
    @patch('builtins.input', return_value='cancel')
    def test_get_topic_cancel(self, mock_input, generate_mode):
        """Test cancelling topic entry."""
        topic = generate_mode._get_topic()
        assert topic == ""
    
    @patch('builtins.input', return_value='   ')
    def test_get_topic_empty(self, mock_input, generate_mode):
        """Test empty topic."""
        topic = generate_mode._get_topic()
        assert topic == ""
    
    @patch('builtins.input', return_value='5')
    def test_get_number_of_questions_valid(self, mock_input, generate_mode):
        """Test getting valid number of questions."""
        num = generate_mode._get_number_of_questions()
        assert num == 5
    
    @patch('builtins.input', return_value='25')
    def test_get_number_of_questions_too_high(self, mock_input, generate_mode):
        """Test number too high."""
        num = generate_mode._get_number_of_questions()
        assert num == 0
    
    @patch('builtins.input', return_value='0')
    def test_get_number_of_questions_too_low(self, mock_input, generate_mode):
        """Test number too low."""
        num = generate_mode._get_number_of_questions()
        assert num == 0
    
    @patch('builtins.input', return_value='abc')
    def test_get_number_of_questions_invalid(self, mock_input, generate_mode):
        """Test invalid number."""
        num = generate_mode._get_number_of_questions()
        assert num == 0


class TestGenerateModeDistribution:
    """Tests for question distribution logic."""
    
    @patch('builtins.input', return_value='1')
    def test_balanced_distribution(self, mock_input, generate_mode):
        """Test balanced distribution (60/40)."""
        num_mcq, num_freeform = generate_mode._get_question_distribution(10)
        assert num_mcq == 6
        assert num_freeform == 4
    
    @patch('builtins.input', return_value='2')
    def test_mostly_mcq_distribution(self, mock_input, generate_mode):
        """Test mostly MCQ distribution (80/20)."""
        num_mcq, num_freeform = generate_mode._get_question_distribution(10)
        assert num_mcq == 8
        assert num_freeform == 2
    
    @patch('builtins.input', return_value='3')
    def test_mostly_freeform_distribution(self, mock_input, generate_mode):
        """Test mostly freeform distribution (20/80)."""
        num_mcq, num_freeform = generate_mode._get_question_distribution(10)
        assert num_mcq == 2
        assert num_freeform == 8
    
    @patch('builtins.input', side_effect=['4', '7', 'y'])
    def test_custom_distribution(self, mock_input, generate_mode):
        """Test custom distribution."""
        num_mcq, num_freeform = generate_mode._get_question_distribution(10)
        assert num_mcq == 7
        assert num_freeform == 3


class TestGenerateModeSaving:
    """Tests for saving questions."""
    
    def test_save_questions_success(self, generate_mode, mock_quiz_manager):
        """Test successfully saving questions."""
        questions = [
            MCQQuestion(
                question_text="Q1?",
                correct_answer="A",
                options=["A", "B"],
                topic="Test"
            ),
            FreeformQuestion(
                question_text="Q2?",
                correct_answer="Answer",
                topic="Test"
            )
        ]
        
        initial_count = len(mock_quiz_manager)
        generate_mode._save_questions(questions)
        
        assert len(mock_quiz_manager) == initial_count + 2
    
    def test_save_empty_list(self, generate_mode, mock_quiz_manager):
        """Test saving empty question list."""
        initial_count = len(mock_quiz_manager)
        generate_mode._save_questions([])
        
        assert len(mock_quiz_manager) == initial_count


class TestGenerateModeEditing:
    """Tests for question editing."""
    
    @patch('builtins.input', side_effect=['', '', '', '', '', '', ''])
    def test_edit_mcq_keeps_all_values(self, mock_input, generate_mode):
        """Test editing MCQ but keeping all values."""
        question = MCQQuestion(
            question_text="Original question?",
            correct_answer="B",
            options=["A", "B", "C", "D"],
            topic="Test"
        )
        
        edited = generate_mode._edit_mcq_question(question)
        
        assert edited.question_text == "Original question?"
        assert edited.correct_answer == "B"
        assert len(edited.options) == 4
    
    @patch('builtins.input', side_effect=['New answer'])
    def test_edit_freeform_answer(self, mock_input, generate_mode):
        """Test editing freeform answer."""
        question = FreeformQuestion(
            question_text="Question?",
            correct_answer="Old answer",
            topic="Test"
        )
        
        edited = generate_mode._edit_freeform_question(question)
        
        assert edited.correct_answer == "New answer"
    
    @patch('builtins.input', return_value='')
    def test_edit_freeform_keeps_answer(self, mock_input, generate_mode):
        """Test editing freeform but keeping answer."""
        question = FreeformQuestion(
            question_text="Question?",
            correct_answer="Original answer",
            topic="Test"
        )
        
        edited = generate_mode._edit_freeform_question(question)
        
        assert edited.correct_answer == "Original answer"


class TestGenerateModeIntegration:
    """Integration tests for the full workflow."""
    
    @patch('builtins.input', side_effect=[
        'Python Lists',  # Topic
        '2',             # Number of questions
        '1',             # Distribution (balanced)
        'a',             # Accept first question
        'r'              # Reject second question
    ])
    def test_full_workflow_with_mock_generation(
        self, 
        mock_input, 
        mock_quiz_manager,
        mock_llm_client
    ):
        """Test full workflow with mocked generation."""
        # Mock the LLM client to return test questions
        test_questions = [
            MCQQuestion(
                question_text="Test Q1?",
                correct_answer="A",
                options=["A", "B"],
                topic="Python Lists"
            ),
            FreeformQuestion(
                question_text="Test Q2?",
                correct_answer="Answer",
                topic="Python Lists"
            )
        ]
        mock_llm_client.generate_questions.return_value = test_questions
        
        # Create mode and run
        mode = GenerateMode(mock_quiz_manager, mock_llm_client)
        mode.run()
        
        # Verify LLM was called correctly
        mock_llm_client.generate_questions.assert_called_once()
        
        # Verify one question was saved (accepted), one was not (rejected)
        assert len(mock_quiz_manager) == 1


class TestGenerateModeReviewActions:
    """Tests for review action handling."""
    
    @patch('builtins.input', return_value='a')
    def test_get_review_action_accept(self, mock_input, generate_mode):
        """Test accepting a question."""
        action = generate_mode._get_review_action()
        assert action == 'a'
    
    @patch('builtins.input', return_value='r')
    def test_get_review_action_reject(self, mock_input, generate_mode):
        """Test rejecting a question."""
        action = generate_mode._get_review_action()
        assert action == 'r'
    
    @patch('builtins.input', return_value='e')
    def test_get_review_action_edit(self, mock_input, generate_mode):
        """Test editing a question."""
        action = generate_mode._get_review_action()
        assert action == 'e'
    
    @patch('builtins.input', return_value='q')
    def test_get_review_action_quit(self, mock_input, generate_mode):
        """Test quitting review."""
        action = generate_mode._get_review_action()
        assert action == 'q'
    
    @patch('builtins.input', side_effect=['x', 'a'])
    def test_get_review_action_invalid_then_valid(self, mock_input, generate_mode):
        """Test invalid input followed by valid."""
        action = generate_mode._get_review_action()
        assert action == 'a'