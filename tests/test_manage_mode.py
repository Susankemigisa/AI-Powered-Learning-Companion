"""
Unit tests for ManageMode class.
"""

import pytest
from unittest.mock import patch
from learningcompanion.modes.manage_mode import ManageMode
from learningcompanion.models import QuizManager, MCQQuestion, FreeformQuestion


@pytest.fixture
def quiz_manager_with_data(tmp_path):
    """Create a QuizManager with sample data."""
    data_file = tmp_path / "test_questions.json"
    manager = QuizManager(data_file=str(data_file))
    
    # Add sample questions
    q1 = MCQQuestion(
        id="test-id-1",
        question_text="Question 1?",
        correct_answer="A",
        options=["A", "B", "C"],
        topic="Topic A"
    )
    
    q2 = FreeformQuestion(
        id="test-id-2",
        question_text="Question 2?",
        correct_answer="Answer",
        topic="Topic B"
    )
    q2.enabled = False
    
    manager.add_questions([q1, q2])
    
    return manager


@pytest.fixture
def manage_mode(quiz_manager_with_data):
    """Create a ManageMode instance."""
    return ManageMode(quiz_manager_with_data)


class TestManageModeDisplay:
    """Tests for display methods."""
    
    def test_display_question_summary(self, manage_mode, capsys):
        """Test displaying question summary."""
        question = MCQQuestion(
            id="test-123",
            question_text="Test question?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        
        manage_mode._display_question_summary(question, 1)
        
        captured = capsys.readouterr()
        assert "Test" in captured.out
        assert "test-123" in captured.out
        assert "Test question?" in captured.out
    
    def test_display_question_full(self, manage_mode, capsys):
        """Test displaying full question details."""
        question = MCQQuestion(
            id="test-123",
            question_text="Full question?",
            correct_answer="B",
            options=["A", "B", "C"],
            topic="Test"
        )
        question.update_statistics(correct=True, mode="practice")
        
        manage_mode._display_question_full(question)
        
        captured = capsys.readouterr()
        assert "test-123" in captured.out
        assert "Full question?" in captured.out
        assert "ACTIVE" in captured.out
        assert "Statistics:" in captured.out


class TestManageModeList:
    """Tests for listing questions."""
    
    def test_list_questions(self, manage_mode, capsys):
        """Test listing all questions."""
        manage_mode.list_questions()
        
        captured = capsys.readouterr()
        assert "ALL QUESTIONS" in captured.out
        assert "Total: 2 questions" in captured.out
        assert "ACTIVE QUESTIONS" in captured.out
        assert "DISABLED QUESTIONS" in captured.out
        assert "Question 1?" in captured.out
        assert "Question 2?" in captured.out
    
    def test_list_questions_empty(self, tmp_path, capsys):
        """Test listing questions with empty database."""
        data_file = tmp_path / "empty.json"
        manager = QuizManager(data_file=str(data_file))
        mode = ManageMode(manager)
        
        mode.list_questions()
        
        captured = capsys.readouterr()
        assert "No questions in database" in captured.out


class TestManageModeEnable:
    """Tests for enabling questions."""
    
    @patch('builtins.input', side_effect=['test-id-2', 'y'])
    def test_enable_question_success(self, mock_input, manage_mode, capsys):
        """Test successfully enabling a question."""
        manage_mode.enable_question()
        
        # Check question is now enabled
        question = manage_mode.quiz_manager.get_question_by_id('test-id-2')
        assert question.enabled is True
        
        captured = capsys.readouterr()
        assert "enabled successfully" in captured.out
    
    @patch('builtins.input', side_effect=['test-id-2', 'n'])
    def test_enable_question_cancelled(self, mock_input, manage_mode):
        """Test cancelling enable operation."""
        manage_mode.enable_question()
        
        # Question should still be disabled
        question = manage_mode.quiz_manager.get_question_by_id('test-id-2')
        assert question.enabled is False
    
    @patch('builtins.input', return_value='test-id-1')
    def test_enable_already_enabled(self, mock_input, manage_mode, capsys):
        """Test trying to enable an already enabled question."""
        manage_mode.enable_question()
        
        captured = capsys.readouterr()
        assert "already enabled" in captured.out
    
    @patch('builtins.input', return_value='nonexistent-id')
    def test_enable_nonexistent(self, mock_input, manage_mode, capsys):
        """Test trying to enable a nonexistent question."""
        manage_mode.enable_question()
        
        captured = capsys.readouterr()
        assert "not found" in captured.out


class TestManageModeDisable:
    """Tests for disabling questions."""
    
    @patch('builtins.input', side_effect=['test-id-1', 'y'])
    def test_disable_question_success(self, mock_input, manage_mode, capsys):
        """Test successfully disabling a question."""
        manage_mode.disable_question()
        
        # Check question is now disabled
        question = manage_mode.quiz_manager.get_question_by_id('test-id-1')
        assert question.enabled is False
        
        captured = capsys.readouterr()
        assert "disabled successfully" in captured.out
    
    @patch('builtins.input', side_effect=['test-id-1', 'n'])
    def test_disable_question_cancelled(self, mock_input, manage_mode):
        """Test cancelling disable operation."""
        manage_mode.disable_question()
        
        # Question should still be enabled
        question = manage_mode.quiz_manager.get_question_by_id('test-id-1')
        assert question.enabled is True
    
    @patch('builtins.input', return_value='test-id-2')
    def test_disable_already_disabled(self, mock_input, manage_mode, capsys):
        """Test trying to disable an already disabled question."""
        manage_mode.disable_question()
        
        captured = capsys.readouterr()
        assert "already disabled" in captured.out


class TestManageModeToggle:
    """Tests for toggling question status."""
    
    @patch('builtins.input', side_effect=['test-id-1', 'y'])
    def test_toggle_enabled_to_disabled(self, mock_input, manage_mode):
        """Test toggling an enabled question to disabled."""
        manage_mode.toggle_question()
        
        question = manage_mode.quiz_manager.get_question_by_id('test-id-1')
        assert question.enabled is False
    
    @patch('builtins.input', side_effect=['test-id-2', 'y'])
    def test_toggle_disabled_to_enabled(self, mock_input, manage_mode):
        """Test toggling a disabled question to enabled."""
        manage_mode.toggle_question()
        
        question = manage_mode.quiz_manager.get_question_by_id('test-id-2')
        assert question.enabled is True
    
    @patch('builtins.input', side_effect=['test-id-1', 'n'])
    def test_toggle_cancelled(self, mock_input, manage_mode):
        """Test cancelling toggle operation."""
        original_status = manage_mode.quiz_manager.get_question_by_id('test-id-1').enabled
        
        manage_mode.toggle_question()
        
        # Status should remain unchanged
        question = manage_mode.quiz_manager.get_question_by_id('test-id-1')
        assert question.enabled == original_status


class TestManageModeSearch:
    """Tests for searching questions."""
    
    @patch('builtins.input', return_value='test-id-1')
    def test_search_existing_question(self, mock_input, manage_mode, capsys):
        """Test searching for an existing question."""
        manage_mode.search_question()
        
        captured = capsys.readouterr()
        assert "QUESTION FOUND" in captured.out
        assert "Question 1?" in captured.out
    
    @patch('builtins.input', return_value='nonexistent-id')
    def test_search_nonexistent_question(self, mock_input, manage_mode, capsys):
        """Test searching for a nonexistent question."""
        manage_mode.search_question()
        
        captured = capsys.readouterr()
        assert "not found" in captured.out


class TestManageModeDelete:
    """Tests for deleting questions."""
    
    @patch('builtins.input', side_effect=['test-id-1', 'DELETE', 'y'])
    def test_delete_question_success(self, mock_input, manage_mode, capsys):
        """Test successfully deleting a question."""
        initial_count = len(manage_mode.quiz_manager)
        
        manage_mode.delete_question()
        
        assert len(manage_mode.quiz_manager) == initial_count - 1
        assert manage_mode.quiz_manager.get_question_by_id('test-id-1') is None
        
        captured = capsys.readouterr()
        assert "deleted permanently" in captured.out
    
    @patch('builtins.input', side_effect=['test-id-1', 'DELETE', 'n'])
    def test_delete_question_cancelled_at_final(self, mock_input, manage_mode):
        """Test cancelling delete at final confirmation."""
        initial_count = len(manage_mode.quiz_manager)
        
        manage_mode.delete_question()
        
        # Question should still exist
        assert len(manage_mode.quiz_manager) == initial_count
        assert manage_mode.quiz_manager.get_question_by_id('test-id-1') is not None
    
    @patch('builtins.input', side_effect=['test-id-1', 'no'])
    def test_delete_question_cancelled_at_first(self, mock_input, manage_mode):
        """Test cancelling delete at first confirmation."""
        initial_count = len(manage_mode.quiz_manager)
        
        manage_mode.delete_question()
        
        # Question should still exist
        assert len(manage_mode.quiz_manager) == initial_count
        assert manage_mode.quiz_manager.get_question_by_id('test-id-1') is not None


class TestManageModeInputHandling:
    """Tests for input handling."""
    
    @patch('builtins.input', return_value='cancel')
    def test_get_question_id_cancel(self, mock_input, manage_mode):
        """Test cancelling question ID input."""
        result = manage_mode._get_question_id()
        assert result is None
    
    @patch('builtins.input', return_value='')
    def test_get_question_id_empty(self, mock_input, manage_mode):
        """Test empty question ID input."""
        result = manage_mode._get_question_id()
        assert result is None
    
    @patch('builtins.input', return_value='valid-id')
    def test_get_question_id_valid(self, mock_input, manage_mode):
        """Test valid question ID input."""
        result = manage_mode._get_question_id()
        assert result == 'valid-id'