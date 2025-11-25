"""
Unit tests for Question classes.

Tests the MCQQuestion, FreeformQuestion, and factory function.
"""

import pytest
from learningcompanion.models.question import (
    Question,
    MCQQuestion,
    FreeformQuestion,
    create_question_from_dict
)


class TestMCQQuestion:
    """Tests for MCQQuestion class."""
    
    def test_mcq_creation(self):
        """Test creating a valid MCQ question."""
        q = MCQQuestion(
            question_text="What is 2 + 2?",
            correct_answer="4",
            options=["2", "3", "4", "5"],
            topic="Mathematics"
        )
        
        assert q.question_text == "What is 2 + 2?"
        assert q.correct_answer == "4"
        assert q.options == ["2", "3", "4", "5"]
        assert q.topic == "Mathematics"
        assert q.get_type() == "mcq"
        assert q.enabled is True
        assert q.times_correct == 0
        assert q.times_incorrect == 0
    
    def test_mcq_correct_answer_validation(self):
        """Test that correct_answer must be in options."""
        with pytest.raises(ValueError) as excinfo:
            MCQQuestion(
                question_text="What is the capital?",
                correct_answer="Tokyo",  # Not in options!
                options=["Paris", "London", "Berlin"],
                topic="Geography"
            )
        
        assert "must be one of the options" in str(excinfo.value)
    
    def test_mcq_evaluate_correct_answer(self):
        """Test evaluating a correct answer."""
        q = MCQQuestion(
            question_text="What is the capital of France?",
            correct_answer="Paris",
            options=["London", "Paris", "Berlin", "Madrid"],
            topic="Geography"
        )
        
        assert q.evaluate_answer("Paris") is True
    
    def test_mcq_evaluate_incorrect_answer(self):
        """Test evaluating an incorrect answer."""
        q = MCQQuestion(
            question_text="What is the capital of France?",
            correct_answer="Paris",
            options=["London", "Paris", "Berlin", "Madrid"],
            topic="Geography"
        )
        
        assert q.evaluate_answer("London") is False
        assert q.evaluate_answer("Berlin") is False
    
    def test_mcq_evaluate_case_insensitive(self):
        """Test that answer evaluation is case-insensitive."""
        q = MCQQuestion(
            question_text="What is the capital of France?",
            correct_answer="Paris",
            options=["London", "Paris", "Berlin", "Madrid"],
            topic="Geography"
        )
        
        assert q.evaluate_answer("paris") is True
        assert q.evaluate_answer("PARIS") is True
        assert q.evaluate_answer("PaRiS") is True
    
    def test_mcq_evaluate_with_whitespace(self):
        """Test that whitespace is handled correctly."""
        q = MCQQuestion(
            question_text="What is the capital of France?",
            correct_answer="Paris",
            options=["London", "Paris", "Berlin", "Madrid"],
            topic="Geography"
        )
        
        assert q.evaluate_answer("  Paris  ") is True
        assert q.evaluate_answer("Paris ") is True
        assert q.evaluate_answer(" Paris") is True
    
    def test_mcq_display_options(self):
        """Test formatting options for display."""
        q = MCQQuestion(
            question_text="What is 2 + 2?",
            correct_answer="4",
            options=["2", "3", "4", "5"],
            topic="Mathematics"
        )
        
        display = q.display_options()
        assert "A) 2" in display
        assert "B) 3" in display
        assert "C) 4" in display
        assert "D) 5" in display
    
    def test_mcq_to_dict(self):
        """Test converting MCQ to dictionary."""
        q = MCQQuestion(
            question_text="What is 2 + 2?",
            correct_answer="4",
            options=["2", "3", "4", "5"],
            topic="Mathematics",
            source="llm"
        )
        
        data = q.to_dict()
        
        assert data["type"] == "mcq"
        assert data["question_text"] == "What is 2 + 2?"
        assert data["correct_answer"] == "4"
        assert data["options"] == ["2", "3", "4", "5"]
        assert data["topic"] == "Mathematics"
        assert data["source"] == "llm"
        assert "id" in data
        assert data["enabled"] is True


class TestFreeformQuestion:
    """Tests for FreeformQuestion class."""
    
    def test_freeform_creation(self):
        """Test creating a valid freeform question."""
        q = FreeformQuestion(
            question_text="Explain what a function is in Python.",
            correct_answer="A function is a reusable block of code...",
            topic="Python Basics"
        )
        
        assert q.question_text == "Explain what a function is in Python."
        assert q.correct_answer == "A function is a reusable block of code..."
        assert q.topic == "Python Basics"
        assert q.get_type() == "freeform"
        assert q.enabled is True
    
    def test_freeform_evaluate_raises_error(self):
        """Test that evaluate_answer raises NotImplementedError."""
        q = FreeformQuestion(
            question_text="Explain recursion.",
            correct_answer="A function that calls itself...",
            topic="Python"
        )
        
        with pytest.raises(NotImplementedError) as excinfo:
            q.evaluate_answer("Some user answer")
        
        assert "LLM evaluation" in str(excinfo.value)
    
    def test_freeform_to_dict(self):
        """Test converting freeform to dictionary."""
        q = FreeformQuestion(
            question_text="Explain what a list is.",
            correct_answer="A list is a collection of items...",
            topic="Python",
            source="manual"
        )
        
        data = q.to_dict()
        
        assert data["type"] == "freeform"
        assert data["question_text"] == "Explain what a list is."
        assert data["correct_answer"] == "A list is a collection of items..."
        assert data["topic"] == "Python"
        assert data["source"] == "manual"
        assert "id" in data
        assert "options" not in data  # Freeform doesn't have options


class TestQuestionStatistics:
    """Tests for question statistics tracking."""
    
    def test_initial_statistics(self):
        """Test that new questions have zero statistics."""
        q = MCQQuestion(
            question_text="Test?",
            correct_answer="A",
            options=["A", "B", "C"],
            topic="Test"
        )
        
        assert q.times_shown_practice == 0
        assert q.times_shown_test == 0
        assert q.times_correct == 0
        assert q.times_incorrect == 0
        assert q.get_total_attempts() == 0
        assert q.get_success_rate() == 0.0
    
    def test_update_statistics_practice_correct(self):
        """Test updating statistics for correct practice answer."""
        q = MCQQuestion(
            question_text="Test?",
            correct_answer="A",
            options=["A", "B", "C"],
            topic="Test"
        )
        
        q.update_statistics(correct=True, mode="practice")
        
        assert q.times_shown_practice == 1
        assert q.times_shown_test == 0
        assert q.times_correct == 1
        assert q.times_incorrect == 0
        assert q.get_success_rate() == 100.0
    
    def test_update_statistics_practice_incorrect(self):
        """Test updating statistics for incorrect practice answer."""
        q = MCQQuestion(
            question_text="Test?",
            correct_answer="A",
            options=["A", "B", "C"],
            topic="Test"
        )
        
        q.update_statistics(correct=False, mode="practice")
        
        assert q.times_shown_practice == 1
        assert q.times_shown_test == 0
        assert q.times_correct == 0
        assert q.times_incorrect == 1
        assert q.get_success_rate() == 0.0
    
    def test_update_statistics_test_mode(self):
        """Test updating statistics for test mode."""
        q = MCQQuestion(
            question_text="Test?",
            correct_answer="A",
            options=["A", "B", "C"],
            topic="Test"
        )
        
        q.update_statistics(correct=True, mode="test")
        
        assert q.times_shown_practice == 0
        assert q.times_shown_test == 1
        assert q.times_correct == 1
    
    def test_success_rate_calculation(self):
        """Test success rate calculation with mixed results."""
        q = MCQQuestion(
            question_text="Test?",
            correct_answer="A",
            options=["A", "B", "C"],
            topic="Test"
        )
        
        # Answer correctly 3 times
        q.update_statistics(correct=True, mode="practice")
        q.update_statistics(correct=True, mode="practice")
        q.update_statistics(correct=True, mode="practice")
        
        # Answer incorrectly 1 time
        q.update_statistics(correct=False, mode="practice")
        
        assert q.get_total_attempts() == 4
        assert q.get_success_rate() == 75.0  # 3/4 = 75%
    
    def test_total_attempts(self):
        """Test total attempts calculation."""
        q = MCQQuestion(
            question_text="Test?",
            correct_answer="A",
            options=["A", "B", "C"],
            topic="Test"
        )
        
        q.update_statistics(correct=True, mode="practice")
        q.update_statistics(correct=False, mode="test")
        q.update_statistics(correct=True, mode="practice")
        
        assert q.get_total_attempts() == 3
        assert q.times_shown_practice == 2
        assert q.times_shown_test == 1


class TestCreateQuestionFromDict:
    """Tests for the factory function."""
    
    def test_create_mcq_from_dict(self):
        """Test creating an MCQ question from a dictionary."""
        data = {
            "type": "mcq",
            "id": "test-123",
            "question_text": "What is 2 + 2?",
            "correct_answer": "4",
            "options": ["2", "3", "4", "5"],
            "topic": "Mathematics",
            "source": "llm",
            "enabled": True,
            "times_shown_practice": 5,
            "times_shown_test": 2,
            "times_correct": 4,
            "times_incorrect": 3
        }
        
        q = create_question_from_dict(data)
        
        assert isinstance(q, MCQQuestion)
        assert q.id == "test-123"
        assert q.question_text == "What is 2 + 2?"
        assert q.correct_answer == "4"
        assert q.options == ["2", "3", "4", "5"]
        assert q.topic == "Mathematics"
        assert q.source == "llm"
        assert q.enabled is True
        assert q.times_shown_practice == 5
        assert q.times_shown_test == 2
        assert q.times_correct == 4
        assert q.times_incorrect == 3
    
    def test_create_freeform_from_dict(self):
        """Test creating a freeform question from a dictionary."""
        data = {
            "type": "freeform",
            "id": "test-456",
            "question_text": "Explain recursion.",
            "correct_answer": "A function that calls itself...",
            "topic": "Python",
            "source": "manual",
            "enabled": False,
            "times_shown_practice": 2,
            "times_shown_test": 1,
            "times_correct": 1,
            "times_incorrect": 2
        }
        
        q = create_question_from_dict(data)
        
        assert isinstance(q, FreeformQuestion)
        assert q.id == "test-456"
        assert q.question_text == "Explain recursion."
        assert q.correct_answer == "A function that calls itself..."
        assert q.topic == "Python"
        assert q.source == "manual"
        assert q.enabled is False
        assert q.times_shown_practice == 2
        assert q.times_shown_test == 1
        assert q.times_correct == 1
        assert q.times_incorrect == 2
    
    def test_create_question_unknown_type(self):
        """Test that unknown question types raise an error."""
        data = {
            "type": "unknown_type",
            "question_text": "Test?",
            "correct_answer": "Answer",
            "topic": "Test"
        }
        
        with pytest.raises(ValueError) as excinfo:
            create_question_from_dict(data)
        
        assert "Unknown question type" in str(excinfo.value)
    
    def test_create_question_minimal_data(self):
        """Test creating a question with minimal required data."""
        data = {
            "type": "freeform",
            "question_text": "What is Python?",
            "correct_answer": "A programming language",
            "topic": "Python"
        }
        
        q = create_question_from_dict(data)
        
        assert isinstance(q, FreeformQuestion)
        assert q.question_text == "What is Python?"
        assert q.source == "manual"  # Default value
        assert q.enabled is True  # Default value
        assert q.times_shown_practice == 0  # Default value


class TestQuestionStringRepresentation:
    """Tests for string representations."""
    
    def test_str_method(self):
        """Test __str__ method."""
        q = MCQQuestion(
            question_text="What is the capital of France?",
            correct_answer="Paris",
            options=["London", "Paris", "Berlin"],
            topic="Geography"
        )
        
        str_repr = str(q)
        assert "MCQ Question" in str_repr
        assert "What is the capital of France?" in str_repr
    
    def test_repr_method(self):
        """Test __repr__ method."""
        q = FreeformQuestion(
            question_text="Explain Python.",
            correct_answer="A language...",
            topic="Python"
        )
        
        repr_str = repr(q)
        assert "FreeformQuestion" in repr_str
        assert "id=" in repr_str
        assert "topic=Python" in repr_str