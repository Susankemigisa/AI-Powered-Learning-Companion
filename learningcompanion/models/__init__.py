"""Question models for the Learning Companion.

This module provides the core question classes:
- Question: Abstract base class
- MCQQuestion: Multiple choice questions
- FreeformQuestion: Open-ended text questions
- create_question_from_dict: Factory function for creating questions
"""

from .question import (
    Question,
    MCQQuestion,
    FreeformQuestion,
    create_question_from_dict
)
from .quiz_manager import QuizManager

__all__ = [
    "Question",
    "MCQQuestion",
    "FreeformQuestion",
    "create_question_from_dict",
    "QuizManager"
]