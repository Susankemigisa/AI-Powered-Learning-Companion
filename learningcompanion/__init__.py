"""AI Learning Companion - Main package."""

__version__ = "0.1.0"
__author__ = "Kemigisa Suzan"

# Import commonly used classes
from .models import FreeformQuestion, MCQQuestion, Question, QuizManager
from .modes import GenerateMode
from .services import LLMClient

__all__ = [
    "Question",
    "MCQQuestion",
    "FreeformQuestion",
    "QuizManager",
    "LLMClient",
    "GenerateMode",
]
