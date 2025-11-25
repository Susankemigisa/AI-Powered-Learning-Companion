"""
Question models for the AI Learning Companion.

This module defines the base Question class and its concrete implementations:
MCQQuestion and FreeformQuestion.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from uuid import uuid4
from datetime import datetime


class Question(ABC):
    """
    Abstract base class for all question types.
    
    All questions share common properties like ID, topic, question text,
    and performance statistics. Each concrete question type must implement
    the evaluate_answer() method.
    """
    
    def __init__(
        self,
        question_text: str,
        correct_answer: str,
        topic: str,
        source: str = "manual",
        id: Optional[str] = None,
        enabled: bool = True,
        times_shown_practice: int = 0,
        times_shown_test: int = 0,
        times_correct: int = 0,
        times_incorrect: int = 0
    ):
        """
        Initialize a Question.
        
        Args:
            question_text: The question to ask the user
            correct_answer: The reference correct answer
            topic: The subject/topic of the question (e.g., "Python Lists")
            source: How the question was created ("llm" or "manual")
            id: Unique identifier (auto-generated if not provided)
            enabled: Whether the question is active
            times_shown_practice: Number of times shown in practice mode
            times_shown_test: Number of times shown in test mode
            times_correct: Number of times answered correctly
            times_incorrect: Number of times answered incorrectly
        """
        self.id = id or str(uuid4())
        self.question_text = question_text
        self.correct_answer = correct_answer
        self.topic = topic
        self.source = source
        self.enabled = enabled
        self.times_shown_practice = times_shown_practice
        self.times_shown_test = times_shown_test
        self.times_correct = times_correct
        self.times_incorrect = times_incorrect
        self.created_at = datetime.now().isoformat()
    
    @abstractmethod
    def evaluate_answer(self, user_answer: str) -> bool:
        """
        Evaluate if the user's answer is correct.
        
        This method must be implemented by all concrete question types.
        MCQ questions will do direct comparison, while Freeform questions
        will use LLM evaluation.
        
        Args:
            user_answer: The answer provided by the user
            
        Returns:
            True if correct, False if incorrect
        """
        pass
    
    @abstractmethod
    def get_type(self) -> str:
        """
        Return the question type identifier.
        
        Returns:
            "mcq" or "freeform"
        """
        pass
    
    def update_statistics(self, correct: bool, mode: str = "practice") -> None:
        """
        Update the question's performance statistics.
        
        Args:
            correct: Whether the answer was correct
            mode: "practice" or "test"
        """
        if mode == "practice":
            self.times_shown_practice += 1
        elif mode == "test":
            self.times_shown_test += 1
        
        if correct:
            self.times_correct += 1
        else:
            self.times_incorrect += 1
    
    def get_success_rate(self) -> float:
        """
        Calculate the success rate for this question.
        
        Returns:
            Percentage of correct answers (0.0 to 100.0)
            Returns 0.0 if question has never been answered
        """
        total_attempts = self.times_correct + self.times_incorrect
        if total_attempts == 0:
            return 0.0
        return (self.times_correct / total_attempts) * 100
    
    def get_total_attempts(self) -> int:
        """
        Get the total number of times this question has been answered.
        
        Returns:
            Total attempts (correct + incorrect)
        """
        return self.times_correct + self.times_incorrect
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the question to a dictionary for JSON serialization.
        
        Returns:
            Dictionary representation of the question
        """
        return {
            "id": self.id,
            "type": self.get_type(),
            "question_text": self.question_text,
            "correct_answer": self.correct_answer,
            "topic": self.topic,
            "source": self.source,
            "enabled": self.enabled,
            "times_shown_practice": self.times_shown_practice,
            "times_shown_test": self.times_shown_test,
            "times_correct": self.times_correct,
            "times_incorrect": self.times_incorrect,
            "created_at": self.created_at
        }
    
    def __str__(self) -> str:
        """String representation of the question."""
        return f"{self.get_type().upper()} Question: {self.question_text[:50]}..."
    
    def __repr__(self) -> str:
        """Developer-friendly representation."""
        return f"<{self.__class__.__name__}(id={self.id}, topic={self.topic})>"


class MCQQuestion(Question):
    """
    Multiple Choice Question.
    
    Presents the user with several options and one correct answer.
    Evaluation is done by direct string comparison.
    """
    
    def __init__(
        self,
        question_text: str,
        correct_answer: str,
        options: list[str],
        topic: str,
        source: str = "manual",
        **kwargs
    ):
        """
        Initialize an MCQ Question.
        
        Args:
            question_text: The question to ask
            correct_answer: The correct option (must be in options list)
            options: List of answer choices (typically 4)
            topic: The subject/topic of the question
            source: How the question was created ("llm" or "manual")
            **kwargs: Additional arguments passed to Question base class
        """
        super().__init__(question_text, correct_answer, topic, source, **kwargs)
        self.options = options
        
        # Validate that correct_answer is in options
        if correct_answer not in options:
            raise ValueError(
                f"correct_answer '{correct_answer}' must be one of the options"
            )
    
    def get_type(self) -> str:
        """Return the question type identifier."""
        return "mcq"
    
    def evaluate_answer(self, user_answer: str) -> bool:
        """
        Evaluate the user's answer by direct comparison.
        
        Args:
            user_answer: The option selected by the user
            
        Returns:
            True if the answer matches the correct answer (case-insensitive)
        """
        return user_answer.strip().lower() == self.correct_answer.strip().lower()
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the MCQ question to a dictionary.
        
        Returns:
            Dictionary representation including options
        """
        data = super().to_dict()
        data["options"] = self.options
        return data
    
    def display_options(self) -> str:
        """
        Format the options for display to the user.
        
        Returns:
            Formatted string with lettered options (A, B, C, D)
        """
        letters = ['A', 'B', 'C', 'D', 'E', 'F']  # Support up to 6 options
        formatted = []
        for i, option in enumerate(self.options):
            if i < len(letters):
                formatted.append(f"{letters[i]}) {option}")
        return "\n".join(formatted)


class FreeformQuestion(Question):
    """
    Freeform (open-ended) Question.
    
    User provides a text answer which is evaluated by an LLM
    comparing it to the reference correct answer.
    """
    
    def __init__(
        self,
        question_text: str,
        correct_answer: str,
        topic: str,
        source: str = "manual",
        **kwargs
    ):
        """
        Initialize a Freeform Question.
        
        Args:
            question_text: The question to ask
            correct_answer: Reference answer for LLM comparison
            topic: The subject/topic of the question
            source: How the question was created ("llm" or "manual")
            **kwargs: Additional arguments passed to Question base class
        """
        super().__init__(question_text, correct_answer, topic, source, **kwargs)
    
    def get_type(self) -> str:
        """Return the question type identifier."""
        return "freeform"
    
    def evaluate_answer(self, user_answer: str) -> bool:
        """
        Evaluate the user's answer.
        
        NOTE: For freeform questions, this method should NOT be called directly.
        Instead, use LLMClient.evaluate_freeform_answer() which uses AI to
        compare the user's answer with the correct answer.
        
        This method exists to satisfy the ABC requirement, but will raise
        an error if called directly.
        
        Args:
            user_answer: The text answer provided by the user
            
        Returns:
            True if correct, False if incorrect
            
        Raises:
            NotImplementedError: This method requires LLM evaluation
        """
        raise NotImplementedError(
            "Freeform questions require LLM evaluation. "
            "Use LLMClient.evaluate_freeform_answer() instead."
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the freeform question to a dictionary.
        
        Returns:
            Dictionary representation (same as base Question)
        """
        return super().to_dict()


# Factory function for creating questions from dictionaries
def create_question_from_dict(data: Dict[str, Any]) -> Question:
    """
    Factory function to create a Question object from a dictionary.
    
    This is useful when loading questions from JSON files.
    
    Args:
        data: Dictionary containing question data
        
    Returns:
        MCQQuestion or FreeformQuestion instance
        
    Raises:
        ValueError: If question type is unknown
    """
    question_type = data.get("type")
    
    # Extract common fields
    common_fields = {
        "question_text": data["question_text"],
        "correct_answer": data["correct_answer"],
        "topic": data["topic"],
        "source": data.get("source", "manual"),
        "id": data.get("id"),
        "enabled": data.get("enabled", True),
        "times_shown_practice": data.get("times_shown_practice", 0),
        "times_shown_test": data.get("times_shown_test", 0),
        "times_correct": data.get("times_correct", 0),
        "times_incorrect": data.get("times_incorrect", 0),
    }
    
    if question_type == "mcq":
        return MCQQuestion(
            options=data["options"],
            **common_fields
        )
    elif question_type == "freeform":
        return FreeformQuestion(**common_fields)
    else:
        raise ValueError(f"Unknown question type: {question_type}")