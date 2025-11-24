"""
Unit tests for StatisticsViewer class.
"""

import pytest
from unittest.mock import patch
from learningcompanion.modes.statistics_viewer import StatisticsViewer
from learningcompanion.models import QuizManager, MCQQuestion, FreeformQuestion


@pytest.fixture
def quiz_manager_with_data(tmp_path):
    """Create a QuizManager with sample data."""
    data_file = tmp_path / "test_questions.json"
    manager = QuizManager(data_file=str(data_file))
    
    # Add sample questions
    q1 = MCQQuestion(
        question_text="Question 1?",
        correct_answer="A",
        options=["A", "B", "C"],
        topic="Topic A"
    )
    q1.update_statistics(correct=True, mode="practice")
    q1.update_statistics(correct=True, mode="practice")
    q1.update_statistics(correct=False, mode="practice")
    
    q2 = FreeformQuestion(
        question_text="Question 2?",
        correct_answer="Answer",
        topic="Topic B"
    )
    q2.update_statistics(correct=True, mode="test")
    q2.enabled = False
    
    manager.add_questions([q1, q2])
    
    return manager


@pytest.fixture
def stats_viewer(quiz_manager_with_data):
    """Create a StatisticsViewer instance."""
    return StatisticsViewer(quiz_manager_with_data)


class TestStatisticsViewerDisplay:
    """Tests for display methods."""
    
    def test_show_success_bar(self, stats_viewer, capsys):
        """Test displaying success rate bar."""
        stats_viewer._show_success_bar(75.0)
        
        captured = capsys.readouterr()
        assert "█" in captured.out  # Should have filled blocks
        assert "░" in captured.out  # Should have empty blocks
        assert "75.0%" in captured.out
    
    def test_display_question_detail(self, stats_viewer, capsys):
        """Test displaying detailed question info."""
        question = MCQQuestion(
            question_text="Test question?",
            correct_answer="B",
            options=["A", "B", "C"],
            topic="Test"
        )
        question.update_statistics(correct=True, mode="practice")
        
        stats_viewer._display_question_detail(question, 1)
        
        captured = capsys.readouterr()
        assert "Question #1" in captured.out
        assert "Test question?" in captured.out
        assert "MCQ" in captured.out
        assert "Test" in captured.out
        assert "✓" in captured.out  # Correct answer marker


class TestStatisticsViewerSummary:
    """Tests for summary statistics."""
    
    def test_show_summary(self, stats_viewer, capsys):
        """Test displaying summary statistics."""
        stats_viewer.show_summary()
        
        captured = capsys.readouterr()
        assert "SUMMARY STATISTICS" in captured.out
        assert "Total Questions: 2" in captured.out
        assert "Active: 1" in captured.out
        assert "Disabled: 1" in captured.out
        assert "Topic A" in captured.out
        assert "Topic B" in captured.out


class TestStatisticsViewerFiltering:
    """Tests for filtering questions."""
    
    def test_show_all_questions(self, stats_viewer, capsys):
        """Test displaying all questions."""
        stats_viewer.show_all_questions()
        
        captured = capsys.readouterr()
        assert "ALL QUESTIONS" in captured.out
        assert "Question 1?" in captured.out
        assert "Question 2?" in captured.out
    
    def test_show_active_questions(self, stats_viewer, capsys):
        """Test displaying only active questions."""
        stats_viewer.show_active_questions()
        
        captured = capsys.readouterr()
        assert "ACTIVE QUESTIONS" in captured.out
        assert "Question 1?" in captured.out
        # Question 2 is disabled, shouldn't appear
    
    def test_show_disabled_questions(self, stats_viewer, capsys):
        """Test displaying only disabled questions."""
        stats_viewer.show_disabled_questions()
        
        captured = capsys.readouterr()
        assert "DISABLED QUESTIONS" in captured.out
        assert "Question 2?" in captured.out


class TestStatisticsViewerLeaderboard:
    """Tests for performance leaderboard."""
    
    def test_show_performance_leaderboard(self, stats_viewer, capsys):
        """Test displaying performance leaderboard."""
        stats_viewer.show_performance_leaderboard()
        
        captured = capsys.readouterr()
        assert "PERFORMANCE LEADERBOARD" in captured.out
        assert "EASIEST" in captured.out
        assert "HARDEST" in captured.out
    
    def test_leaderboard_with_no_attempts(self, tmp_path):
        """Test leaderboard when no questions have been answered."""
        data_file = tmp_path / "empty.json"
        manager = QuizManager(data_file=str(data_file))
        
        # Add question with no attempts
        q = MCQQuestion(
            question_text="Unanswered?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        manager.add_question(q)
        
        viewer = StatisticsViewer(manager)
        viewer.show_performance_leaderboard()
        
        # Should handle gracefully (no assertion, just shouldn't crash)


class TestStatisticsViewerEmptyDatabase:
    """Tests for handling empty database."""
    
    def test_show_summary_empty(self, tmp_path, capsys):
        """Test summary with empty database."""
        data_file = tmp_path / "empty.json"
        manager = QuizManager(data_file=str(data_file))
        viewer = StatisticsViewer(manager)
        
        viewer.show_summary()
        
        captured = capsys.readouterr()
        assert "Total Questions: 0" in captured.out
        assert "No questions yet" in captured.out
    
    def test_show_all_questions_empty(self, tmp_path, capsys):
        """Test showing all questions with empty database."""
        data_file = tmp_path / "empty.json"
        manager = QuizManager(data_file=str(data_file))
        viewer = StatisticsViewer(manager)
        
        viewer.show_all_questions()
        
        captured = capsys.readouterr()
        assert "No questions in database" in captured.out