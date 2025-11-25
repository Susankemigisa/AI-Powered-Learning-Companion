"""AI Learning Companion - Main package."""

__version__ = "0.1.0"
__author__ = "Kemigisa Suzan"

# Import commonly used classes
from .models import Question, MCQQuestion, FreeformQuestion, QuizManager
from .services import LLMClient
from .modes import GenerateMode

__all__ = [
    "Question",
    "MCQQuestion",
    "FreeformQuestion",
    "QuizManager",
    "LLMClient",
    "GenerateMode"
]