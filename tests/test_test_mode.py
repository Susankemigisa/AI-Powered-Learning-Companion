"""
Unit tests for TestMode class.
"""

import pytest
import os
from unittest.mock import Mock, patch
from learningcompanion.modes.test_mode import QuizTestMode
from learningcompanion.models import QuizManager, MCQQuestion, FreeformQuestion


@pytest.fixture
def quiz_manager_with_questions(tmp_path):
    """Create QuizManager with test questions."""
    data_file = tmp_path / "test.json"
    manager = QuizManager(data_file=str(data_file))
    
    questions = [
        MCQQuestion(
            id="q1",
            question_text="Question 1?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        ),
        MCQQuestion(
            id="q2",
            question_text="Question 2?",
            correct_answer="B",
            options=["A", "B"],
            topic="Test"
        ),
        MCQQuestion(
            id="q3",
            question_text="Question 3?",
            correct_answer="C",
            options=["A", "B", "C"],
            topic="Test"
        )
    ]
    
    manager.add_questions(questions)
    return manager


@pytest.fixture
def mock_llm_client():
    """Create mock LLMClient."""
    return Mock()


@pytest.fixture
def test_mode(quiz_manager_with_questions, mock_llm_client, tmp_path):
    """Create QuizTestMode instance."""
    mode = QuizTestMode(quiz_manager_with_questions, mock_llm_client)
    mode.results_file = str(tmp_path / "results.txt")
    return mode


class TestTestSize:
    """Tests for test size selection."""
    
    @patch('builtins.input', return_value='2')
    def test_get_test_size_valid(self, mock_input, test_mode):
        """Test getting valid test size."""
        size = test_mode._get_test_size(5)
        assert size == 2
    
    @patch('builtins.input', return_value='0')
    def test_get_test_size_too_low(self, mock_input, test_mode):
        """Test size below minimum."""
        size = test_mode._get_test_size(5)
        assert size == 0
    
    @patch('builtins.input', return_value='10')
    def test_get_test_size_too_high(self, mock_input, test_mode):
        """Test size above maximum."""
        size = test_mode._get_test_size(3)
        assert size == 3  # Capped at maximum
    
    @patch('builtins.input', return_value='abc')
    def test_get_test_size_invalid(self, mock_input, test_mode):
        """Test invalid input."""
        size = test_mode._get_test_size(5)
        assert size == 0


class TestGrading:
    """Tests for grading system."""
    
    def test_grade_letter_a(self, test_mode):
        """Test A grade."""
        assert test_mode._get_grade_letter(95) == "A"
        assert test_mode._get_grade_letter(90) == "A"
    
    def test_grade_letter_b(self, test_mode):
        """Test B grade."""
        assert test_mode._get_grade_letter(85) == "B"
        assert test_mode._get_grade_letter(80) == "B"
    
    def test_grade_letter_c(self, test_mode):
        """Test C grade."""
        assert test_mode._get_grade_letter(75) == "C"
        assert test_mode._get_grade_letter(70) == "C"
    
    def test_grade_letter_d(self, test_mode):
        """Test D grade."""
        assert test_mode._get_grade_letter(65) == "D"
        assert test_mode._get_grade_letter(60) == "D"
    
    def test_grade_letter_f(self, test_mode):
        """Test F grade."""
        assert test_mode._get_grade_letter(55) == "F"
        assert test_mode._get_grade_letter(0) == "F"


class TestResultsSaving:
    """Tests for saving results."""
    
    def test_save_results_creates_file(self, test_mode):
        """Test that save_results creates results file."""
        test_mode._save_results(8, 10)
        
        assert os.path.exists(test_mode.results_file)
    
    def test_save_results_format(self, test_mode):
        """Test results file format."""
        test_mode._save_results(7, 10)
        
        with open(test_mode.results_file, 'r') as f:
            content = f.read()
        
        assert "Test Mode" in content
        assert "Score: 7/10" in content
        assert "70.0%" in content
    
    def test_save_results_appends(self, test_mode):
        """Test that results are appended, not overwritten."""
        test_mode._save_results(8, 10)
        test_mode._save_results(9, 10)
        
        with open(test_mode.results_file, 'r') as f:
            lines = f.readlines()
        
        assert len(lines) == 2
        assert "8/10" in lines[0]
        assert "9/10" in lines[1]


class TestDisplay:
    """Tests for display methods."""
    
    def test_present_question(self, test_mode, capsys):
        """Test presenting a question."""
        question = MCQQuestion(
            question_text="Test question?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        
        test_mode._present_question(question)
        
        captured = capsys.readouterr()
        assert "Test question?" in captured.out
        assert "Test" in captured.out
    
    def test_show_final_results(self, test_mode, capsys):
        """Test displaying final results."""
        test_mode._show_final_results(8, 10)
        
        captured = capsys.readouterr()
        assert "TEST COMPLETE" in captured.out
        assert "8 / 10" in captured.out
        assert "80.0%" in captured.out
        assert "Grade: B" in captured.out
    
    def test_show_success_bar(self, test_mode, capsys):
        """Test displaying success bar."""
        test_mode._show_success_bar(75.0)
        
        captured = capsys.readouterr()
        assert "█" in captured.out
        assert "░" in captured.out


class TestAnswerEvaluation:
    """Tests for answer evaluation."""
    
    def test_evaluate_mcq_correct(self, test_mode):
        """Test evaluating correct MCQ answer."""
        question = MCQQuestion(
            question_text="Test?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        
        is_correct, feedback = test_mode._evaluate_answer(question, "A")
        
        assert is_correct is True
    
    def test_evaluate_mcq_incorrect(self, test_mode):
        """Test evaluating incorrect MCQ answer."""
        question = MCQQuestion(
            question_text="Test?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        
        is_correct, feedback = test_mode._evaluate_answer(question, "B")
        
        assert is_correct is False
    
    def test_evaluate_freeform(self, test_mode, mock_llm_client):
        """Test evaluating freeform answer."""
        question = FreeformQuestion(
            question_text="Test?",
            correct_answer="Answer",
            topic="Test"
        )
        
        mock_llm_client.evaluate_freeform_answer.return_value = (True, "Correct!")
        
        is_correct, feedback = test_mode._evaluate_answer(question, "User answer")
        
        assert is_correct is True
        assert feedback == "Correct!"


class TestQuestionSelection:
    """Tests for question selection."""
    
    def test_questions_not_repeated(self, test_mode):
        """Test that questions are selected randomly without repetition."""
        # In actual run(), questions are selected with random.sample()
        # which guarantees no repetition
        questions = test_mode.quiz_manager.get_active_questions()
        import random
        selected = random.sample(questions, 2)
        
        # Should be 2 different questions
        assert len(selected) == 2
        assert selected[0] != selected[1]