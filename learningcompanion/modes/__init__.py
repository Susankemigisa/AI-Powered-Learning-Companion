"""Modes for the Learning Companion."""

from .generate_mode import GenerateMode, run_generate_mode
from .manage_mode import ManageMode, run_manage_mode
from .practice_mode import PracticeMode, run_practice_mode
from .statistics_viewer import StatisticsViewer, run_statistics_viewer
from .test_mode import QuizTestMode, run_test_mode

__all__ = [
    "GenerateMode",
    "run_generate_mode",
    "StatisticsViewer",
    "run_statistics_viewer",
    "ManageMode",
    "run_manage_mode",
    "PracticeMode",
    "run_practice_mode",
    "QuizTestMode",
    "run_test_mode",
]
