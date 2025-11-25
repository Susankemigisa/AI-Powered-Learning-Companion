"""
Unit tests for PracticeMode class.
"""

import pytest
from unittest.mock import Mock, patch
from learningcompanion.modes.practice_mode import PracticeMode
from learningcompanion.models import QuizManager, MCQQuestion, FreeformQuestion
from learningcompanion.services import LLMClient


@pytest.fixture
def quiz_manager_with_questions(tmp_path):
    """Create QuizManager with test questions."""
    data_file = tmp_path / "test.json"
    manager = QuizManager(data_file=str(data_file))
    
    # Question with no attempts (new)
    q1 = MCQQuestion(
        id="q1",
        question_text="New question?",
        correct_answer="A",
        options=["A", "B"],
        topic="Test"
    )
    
    # Question with good performance
    q2 = MCQQuestion(
        id="q2",
        question_text="Easy question?",
        correct_answer="B",
        options=["A", "B"],
        topic="Test"
    )
    q2.update_statistics(correct=True, mode="practice")
    q2.update_statistics(correct=True, mode="practice")
    q2.update_statistics(correct=True, mode="practice")
    q2.update_statistics(correct=False, mode="practice")
    
    # Question with poor performance
    q3 = MCQQuestion(
        id="q3",
        question_text="Hard question?",
        correct_answer="C",
        options=["A", "B", "C"],
        topic="Test"
    )
    q3.update_statistics(correct=False, mode="practice")
    q3.update_statistics(correct=False, mode="practice")
    q3.update_statistics(correct=False, mode="practice")
    q3.update_statistics(correct=True, mode="practice")
    
    manager.add_questions([q1, q2, q3])
    return manager


@pytest.fixture
def mock_llm_client():
    """Create mock LLMClient."""
    client = Mock(spec=LLMClient)
    return client


@pytest.fixture
def practice_mode(quiz_manager_with_questions, mock_llm_client):
    """Create PracticeMode instance."""
    return PracticeMode(quiz_manager_with_questions, mock_llm_client)


class TestWeightedSelection:
    """Tests for weighted question selection."""
    
    def test_calculate_weight_new_question(self, practice_mode):
        """Test that new questions get high weight."""
        question = MCQQuestion(
            question_text="New?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        
        weight = practice_mode._calculate_question_weight(question)
        assert weight == 10.0  # Maximum weight for new questions
    
    def test_calculate_weight_high_success(self, practice_mode):
        """Test weight for high success rate."""
        question = MCQQuestion(
            question_text="Test?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        # 90% success rate
        for _ in range(9):
            question.update_statistics(correct=True, mode="practice")
        question.update_statistics(correct=False, mode="practice")
        
        weight = practice_mode._calculate_question_weight(question)
        assert weight == 1.0  # Minimum weight
    
    def test_calculate_weight_low_success(self, practice_mode):
        """Test weight for low success rate."""
        question = MCQQuestion(
            question_text="Test?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        # 10% success rate
        question.update_statistics(correct=True, mode="practice")
        for _ in range(9):
            question.update_statistics(correct=False, mode="practice")
        
        weight = practice_mode._calculate_question_weight(question)
        assert weight == 9.0  # High weight for difficult questions
    
    def test_select_question_weighted(self, practice_mode):
        """Test that weighted selection returns a question."""
        question = practice_mode._select_question_weighted()
        assert question is not None
        assert question.enabled is True


class TestSessionStatistics:
    """Tests for session statistics tracking."""
    
    def test_initial_session_stats(self, practice_mode):
        """Test initial session statistics are zero."""
        assert practice_mode.session_stats["questions_answered"] == 0
        assert practice_mode.session_stats["correct"] == 0
        assert practice_mode.session_stats["incorrect"] == 0
    
    def test_update_session_stats_correct(self, practice_mode):
        """Test updating stats for correct answer."""
        practice_mode._update_session_stats(True)
        
        assert practice_mode.session_stats["questions_answered"] == 1
        assert practice_mode.session_stats["correct"] == 1
        assert practice_mode.session_stats["incorrect"] == 0
    
    def test_update_session_stats_incorrect(self, practice_mode):
        """Test updating stats for incorrect answer."""
        practice_mode._update_session_stats(False)
        
        assert practice_mode.session_stats["questions_answered"] == 1
        assert practice_mode.session_stats["correct"] == 0
        assert practice_mode.session_stats["incorrect"] == 1
    
    def test_multiple_stat_updates(self, practice_mode):
        """Test multiple statistics updates."""
        practice_mode._update_session_stats(True)
        practice_mode._update_session_stats(True)
        practice_mode._update_session_stats(False)
        
        assert practice_mode.session_stats["questions_answered"] == 3
        assert practice_mode.session_stats["correct"] == 2
        assert practice_mode.session_stats["incorrect"] == 1


class TestAnswerInput:
    """Tests for answer input handling."""
    
    @patch('builtins.input', return_value='2')
    def test_get_mcq_answer_by_number(self, mock_input, practice_mode):
        """Test getting MCQ answer by number."""
        question = MCQQuestion(
            question_text="Test?",
            correct_answer="B",
            options=["A", "B", "C"],
            topic="Test"
        )
        
        answer = practice_mode._get_mcq_answer(question)
        assert answer == "B"
    
    @patch('builtins.input', return_value='quit')
    def test_get_mcq_answer_quit(self, mock_input, practice_mode):
        """Test quitting from MCQ."""
        question = MCQQuestion(
            question_text="Test?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        
        answer = practice_mode._get_mcq_answer(question)
        assert answer == "quit"
    
    @patch('builtins.input', return_value='My freeform answer')
    def test_get_freeform_answer(self, mock_input, practice_mode):
        """Test getting freeform answer."""
        answer = practice_mode._get_freeform_answer()
        assert answer == "My freeform answer"


class TestAnswerEvaluation:
    """Tests for answer evaluation."""
    
    def test_evaluate_mcq_correct(self, practice_mode):
        """Test evaluating correct MCQ answer."""
        question = MCQQuestion(
            question_text="Test?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        
        is_correct, feedback = practice_mode._evaluate_answer(question, "A")
        
        assert is_correct is True
        assert "correct answer" in feedback.lower()
    
    def test_evaluate_mcq_incorrect(self, practice_mode):
        """Test evaluating incorrect MCQ answer."""
        question = MCQQuestion(
            question_text="Test?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        
        is_correct, feedback = practice_mode._evaluate_answer(question, "B")
        
        assert is_correct is False
    
    def test_evaluate_freeform_with_llm(self, practice_mode, mock_llm_client):
        """Test evaluating freeform answer with LLM."""
        question = FreeformQuestion(
            question_text="Test?",
            correct_answer="Answer",
            topic="Test"
        )
        
        # Mock LLM response
        mock_llm_client.evaluate_freeform_answer.return_value = (True, "Good answer")
        
        is_correct, feedback = practice_mode._evaluate_answer(question, "User answer")
        
        assert is_correct is True
        assert feedback == "Good answer"
        mock_llm_client.evaluate_freeform_answer.assert_called_once()
    
    def test_evaluate_freeform_llm_failure(self, practice_mode, mock_llm_client):
        """Test handling LLM evaluation failure."""
        question = FreeformQuestion(
            question_text="Test?",
            correct_answer="Answer",
            topic="Test"
        )
        
        # Mock LLM failure
        mock_llm_client.evaluate_freeform_answer.side_effect = Exception("API error")
        
        is_correct, feedback = practice_mode._evaluate_answer(question, "User answer")
        
        # Should mark as incorrect when LLM fails
        assert is_correct is False


class TestDisplay:
    """Tests for display methods."""
    
    def test_present_question_new(self, practice_mode, capsys):
        """Test presenting a new question."""
        question = MCQQuestion(
            question_text="New question?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        
        practice_mode._present_question(question)
        
        captured = capsys.readouterr()
        assert "NEW QUESTION" in captured.out
        assert "New question?" in captured.out
    
    def test_present_question_with_stats(self, practice_mode, capsys):
        """Test presenting question with previous attempts."""
        question = MCQQuestion(
            question_text="Old question?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        question.update_statistics(correct=True, mode="practice")
        question.update_statistics(correct=False, mode="practice")
        
        practice_mode._present_question(question)
        
        captured = capsys.readouterr()
        assert "Your stats" in captured.out
        assert "50%" in captured.out
    
    def test_show_success_bar(self, practice_mode, capsys):
        """Test displaying success bar."""
        practice_mode._show_success_bar(75.0)
        
        captured = capsys.readouterr()
        assert "█" in captured.out
        assert "░" in captured.out
        assert "75.0%" in captured.out