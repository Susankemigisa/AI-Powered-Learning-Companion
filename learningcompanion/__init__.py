"""AI Learning Companion - Main package."""

__version__ = "0.1.0"
__author__ = "Kemigisa Suzan"

# Make commonly used classes easily importable
from .models import Question, MCQQuestion, FreeformQuestion, QuizManager
from .services import LLMClient

__all__ = [
    "Question",
    "MCQQuestion",
    "FreeformQuestion",
    "QuizManager",
    "LLMClient"
]