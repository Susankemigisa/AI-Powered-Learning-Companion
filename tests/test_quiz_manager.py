"""
Unit tests for QuizManager class.

Tests loading, saving, and managing questions.
"""

import pytest
import json
import os
import tempfile
from pathlib import Path

from learningcompanion.models.quiz_manager import QuizManager
from learningcompanion.models.question import MCQQuestion, FreeformQuestion


class TestQuizManagerInitialization:
    """Tests for QuizManager initialization."""
    
    def test_initialization_creates_empty_manager(self, tmp_path):
        """Test creating a QuizManager with no existing data."""
        data_file = tmp_path / "test_questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        assert len(manager.questions) == 0
        assert manager.get_question_count() == 0
    
    def test_initialization_creates_data_directory(self, tmp_path):
        """Test that data directory is created automatically."""
        data_file = tmp_path / "data" / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        assert os.path.exists(tmp_path / "data")
    
    def test_initialization_loads_existing_questions(self, tmp_path):
        """Test that existing questions are loaded on init."""
        # Create a file with questions
        data_file = tmp_path / "questions.json"
        questions_data = {
            "questions": [
                {
                    "id": "test-1",
                    "type": "mcq",
                    "question_text": "What is 2 + 2?",
                    "correct_answer": "4",
                    "options": ["2", "3", "4", "5"],
                    "topic": "Math",
                    "source": "manual",
                    "enabled": True,
                    "times_shown_practice": 0,
                    "times_shown_test": 0,
                    "times_correct": 0,
                    "times_incorrect": 0
                }
            ]
        }
        
        with open(data_file, 'w') as f:
            json.dump(questions_data, f)
        
        # Initialize manager - should load the question
        manager = QuizManager(data_file=str(data_file))
        
        assert len(manager.questions) == 1
        assert manager.questions[0].id == "test-1"
        assert manager.questions[0].question_text == "What is 2 + 2?"


class TestQuizManagerAddQuestions:
    """Tests for adding questions."""
    
    def test_add_single_question(self, tmp_path):
        """Test adding a single question."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        q = MCQQuestion(
            question_text="Test question?",
            correct_answer="A",
            options=["A", "B", "C"],
            topic="Test"
        )
        
        manager.add_question(q)
        
        assert len(manager.questions) == 1
        assert manager.questions[0] == q
    
    def test_add_multiple_questions(self, tmp_path):
        """Test adding multiple questions at once."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        questions = [
            MCQQuestion(
                question_text="Question 1?",
                correct_answer="A",
                options=["A", "B"],
                topic="Test"
            ),
            MCQQuestion(
                question_text="Question 2?",
                correct_answer="B",
                options=["A", "B"],
                topic="Test"
            ),
            FreeformQuestion(
                question_text="Question 3?",
                correct_answer="Answer",
                topic="Test"
            )
        ]
        
        manager.add_questions(questions)
        
        assert len(manager.questions) == 3


class TestQuizManagerSaveLoad:
    """Tests for saving and loading questions."""
    
    def test_save_and_load_questions(self, tmp_path):
        """Test saving questions and loading them back."""
        data_file = tmp_path / "questions.json"
        
        # Create manager and add questions
        manager1 = QuizManager(data_file=str(data_file))
        q1 = MCQQuestion(
            question_text="What is 2 + 2?",
            correct_answer="4",
            options=["2", "3", "4", "5"],
            topic="Math"
        )
        q2 = FreeformQuestion(
            question_text="Explain Python",
            correct_answer="A programming language",
            topic="Python"
        )
        
        manager1.add_question(q1)
        manager1.add_question(q2)
        manager1.save_questions()
        
        # Create new manager and load
        manager2 = QuizManager(data_file=str(data_file))
        
        assert len(manager2.questions) == 2
        assert manager2.questions[0].question_text == "What is 2 + 2?"
        assert manager2.questions[1].question_text == "Explain Python"
        assert manager2.questions[0].get_type() == "mcq"
        assert manager2.questions[1].get_type() == "freeform"
    
    def test_save_preserves_statistics(self, tmp_path):
        """Test that statistics are saved and loaded correctly."""
        data_file = tmp_path / "questions.json"
        
        # Create question with statistics
        manager1 = QuizManager(data_file=str(data_file))
        q = MCQQuestion(
            question_text="Test?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        q.update_statistics(correct=True, mode="practice")
        q.update_statistics(correct=False, mode="practice")
        q.update_statistics(correct=True, mode="test")
        
        manager1.add_question(q)
        manager1.save_questions()
        
        # Load and verify
        manager2 = QuizManager(data_file=str(data_file))
        loaded_q = manager2.questions[0]
        
        assert loaded_q.times_shown_practice == 2
        assert loaded_q.times_shown_test == 1
        assert loaded_q.times_correct == 2
        assert loaded_q.times_incorrect == 1


class TestQuizManagerFindQuestions:
    """Tests for finding questions."""
    
    def test_get_question_by_id(self, tmp_path):
        """Test finding a question by ID."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        q = MCQQuestion(
            id="test-123",
            question_text="Test?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        manager.add_question(q)
        
        found = manager.get_question_by_id("test-123")
        assert found is not None
        assert found.id == "test-123"
        
        not_found = manager.get_question_by_id("nonexistent")
        assert not_found is None
    
    def test_get_all_questions(self, tmp_path):
        """Test getting all questions."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        q1 = MCQQuestion(question_text="Q1?", correct_answer="A", options=["A"], topic="T")
        q2 = MCQQuestion(question_text="Q2?", correct_answer="B", options=["B"], topic="T")
        q2.enabled = False
        
        manager.add_question(q1)
        manager.add_question(q2)
        
        all_questions = manager.get_all_questions()
        assert len(all_questions) == 2
    
    def test_get_active_questions(self, tmp_path):
        """Test getting only enabled questions."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        q1 = MCQQuestion(question_text="Q1?", correct_answer="A", options=["A"], topic="T")
        q2 = MCQQuestion(question_text="Q2?", correct_answer="B", options=["B"], topic="T")
        q3 = MCQQuestion(question_text="Q3?", correct_answer="C", options=["C"], topic="T")
        
        q2.enabled = False
        
        manager.add_question(q1)
        manager.add_question(q2)
        manager.add_question(q3)
        
        active = manager.get_active_questions()
        assert len(active) == 2
        assert q1 in active
        assert q3 in active
        assert q2 not in active
    
    def test_get_questions_by_topic(self, tmp_path):
        """Test filtering questions by topic."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        q1 = MCQQuestion(question_text="Q1?", correct_answer="A", options=["A"], topic="Math")
        q2 = MCQQuestion(question_text="Q2?", correct_answer="B", options=["B"], topic="Python")
        q3 = MCQQuestion(question_text="Q3?", correct_answer="C", options=["C"], topic="Math")
        
        manager.add_questions([q1, q2, q3])
        
        math_questions = manager.get_questions_by_topic("Math")
        assert len(math_questions) == 2
        assert q1 in math_questions
        assert q3 in math_questions
    
    def test_get_questions_by_type(self, tmp_path):
        """Test filtering questions by type."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        q1 = MCQQuestion(question_text="Q1?", correct_answer="A", options=["A"], topic="T")
        q2 = FreeformQuestion(question_text="Q2?", correct_answer="Answer", topic="T")
        q3 = MCQQuestion(question_text="Q3?", correct_answer="B", options=["B"], topic="T")
        
        manager.add_questions([q1, q2, q3])
        
        mcq_questions = manager.get_questions_by_type("mcq")
        assert len(mcq_questions) == 2
        
        freeform_questions = manager.get_questions_by_type("freeform")
        assert len(freeform_questions) == 1


class TestQuizManagerEnableDisable:
    """Tests for enabling/disabling questions."""
    
    def test_enable_question(self, tmp_path):
        """Test enabling a question."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        q = MCQQuestion(
            id="test-123",
            question_text="Test?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        q.enabled = False
        manager.add_question(q)
        
        result = manager.enable_question("test-123")
        
        assert result is True
        assert q.enabled is True
    
    def test_disable_question(self, tmp_path):
        """Test disabling a question."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        q = MCQQuestion(
            id="test-123",
            question_text="Test?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        manager.add_question(q)
        
        result = manager.disable_question("test-123")
        
        assert result is True
        assert q.enabled is False
    
    def test_enable_nonexistent_question(self, tmp_path):
        """Test enabling a question that doesn't exist."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        result = manager.enable_question("nonexistent")
        assert result is False
    
    def test_disable_nonexistent_question(self, tmp_path):
        """Test disabling a question that doesn't exist."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        result = manager.disable_question("nonexistent")
        assert result is False


class TestQuizManagerStatistics:
    """Tests for statistics methods."""
    
    def test_update_question_statistics(self, tmp_path):
        """Test updating question statistics."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        q = MCQQuestion(
            id="test-123",
            question_text="Test?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        manager.add_question(q)
        
        manager.update_question_statistics("test-123", correct=True, mode="practice")
        
        assert q.times_shown_practice == 1
        assert q.times_correct == 1
    
    def test_get_statistics_summary(self, tmp_path):
        """Test getting summary statistics."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        q1 = MCQQuestion(question_text="Q1?", correct_answer="A", options=["A"], topic="Math")
        q2 = FreeformQuestion(question_text="Q2?", correct_answer="Answer", topic="Python")
        q3 = MCQQuestion(question_text="Q3?", correct_answer="B", options=["B"], topic="Math")
        q3.enabled = False
        
        # Add some statistics
        q1.update_statistics(correct=True, mode="practice")
        q1.update_statistics(correct=False, mode="practice")
        
        manager.add_questions([q1, q2, q3])
        
        stats = manager.get_statistics_summary()
        
        assert stats["total_questions"] == 3
        assert stats["enabled_questions"] == 2
        assert stats["disabled_questions"] == 1
        assert stats["mcq_questions"] == 2
        assert stats["freeform_questions"] == 1
        assert stats["total_attempts"] == 2
        assert stats["total_correct"] == 1
        assert stats["overall_success_rate"] == 50.0
        assert stats["unique_topics"] == 2


class TestQuizManagerUtility:
    """Tests for utility methods."""
    
    def test_delete_question(self, tmp_path):
        """Test deleting a question."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        q = MCQQuestion(
            id="test-123",
            question_text="Test?",
            correct_answer="A",
            options=["A", "B"],
            topic="Test"
        )
        manager.add_question(q)
        
        assert len(manager.questions) == 1
        
        result = manager.delete_question("test-123")
        
        assert result is True
        assert len(manager.questions) == 0
    
    def test_clear_all_questions(self, tmp_path):
        """Test clearing all questions."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        q1 = MCQQuestion(question_text="Q1?", correct_answer="A", options=["A"], topic="T")
        q2 = MCQQuestion(question_text="Q2?", correct_answer="B", options=["B"], topic="T")
        
        manager.add_questions([q1, q2])
        assert len(manager.questions) == 2
        
        manager.clear_all_questions()
        assert len(manager.questions) == 0
    
    def test_len_method(self, tmp_path):
        """Test __len__ method."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        assert len(manager) == 0
        
        q = MCQQuestion(question_text="Test?", correct_answer="A", options=["A"], topic="T")
        manager.add_question(q)
        
        assert len(manager) == 1
    
    def test_repr_method(self, tmp_path):
        """Test __repr__ method."""
        data_file = tmp_path / "questions.json"
        manager = QuizManager(data_file=str(data_file))
        
        repr_str = repr(manager)
        assert "QuizManager" in repr_str
        assert "questions=0" in repr_str


# Pytest fixture for temporary directories
@pytest.fixture
def tmp_path(tmp_path_factory):
    """Create a temporary directory for testing."""
    return tmp_path_factory.mktemp("test_data")