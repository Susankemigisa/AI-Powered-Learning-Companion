"""
CLI interface for Learning Companion.

Provides command-line access to all features for automation and scripting.
"""

import argparse
import sys
from learningcompanion.models import QuizManager
from learningcompanion.services import LLMClient
from learningcompanion.modes import (
    PracticeMode,
    QuizTestMode,
    StatisticsViewer,
    ManageMode
)
from learningcompanion.utils import setup_logger


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="learning-companion",
        description="AI-Powered Learning Companion - CLI Interface",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate questions
  learning-companion generate "Python Lists" --count 10

  # Practice questions
  learning-companion practice

  # Take a test
  learning-companion test --count 20

  # View statistics
  learning-companion stats
        """
    )
    
    # Global options
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging verbosity level"
    )
    parser.add_argument(
        "--model",
        default="gpt-4o-mini",
        help="OpenAI model to use (default: %(default)s)"
    )
    parser.add_argument(
        "--data-file",
        default="data/questions.json",
        help="Path to questions database (default: %(default)s)"
    )
    
    # Subcommands
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Generate command
    gen_parser = subparsers.add_parser(
        "generate",
        help="Generate questions using AI",
        description="Generate quiz questions on any topic using AI"
    )
    gen_parser.add_argument(
        "topic",
        help="Topic to generate questions about"
    )
    gen_parser.add_argument(
        "--count",
        type=int,
        default=5,
        help="Total number of questions to generate (default: %(default)s)"
    )
    gen_parser.add_argument(
        "--mcq",
        type=int,
        help="Number of MCQ questions (default: 60%% of total)"
    )
    gen_parser.add_argument(
        "--freeform",
        type=int,
        help="Number of freeform questions (default: 40%% of total)"
    )
    
    # Practice command
    practice_parser = subparsers.add_parser(
        "practice",
        help="Start practice mode",
        description="Practice questions with adaptive learning"
    )
    practice_parser.add_argument(
        "--topic",
        help="Filter by topic (optional)"
    )
    
    # Test command
    test_parser = subparsers.add_parser(
        "test",
        help="Take a test",
        description="Take a formal test and get graded"
    )
    test_parser.add_argument(
        "--count",
        type=int,
        default=10,
        help="Number of questions in the test (default: %(default)s)"
    )
    
    # Stats command
    stats_parser = subparsers.add_parser(
        "stats",
        help="View statistics",
        description="View question statistics and performance"
    )
    stats_parser.add_argument(
        "--summary",
        action="store_true",
        help="Show summary only"
    )
    
    # Manage command
    manage_parser = subparsers.add_parser(
        "manage",
        help="Manage questions",
        description="Enable, disable, or delete questions"
    )
    manage_parser.add_argument(
        "--list",
        action="store_true",
        help="List all questions"
    )
    manage_parser.add_argument(
        "--enable",
        metavar="ID",
        help="Enable question by ID"
    )
    manage_parser.add_argument(
        "--disable",
        metavar="ID",
        help="Disable question by ID"
    )
    
    return parser


def main():
    """Main CLI entry point."""
    parser = build_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Setup logging
    logger = setup_logger("cli", level=args.log_level)
    logger.info(f"Starting CLI with command: {args.command}")
    
    try:
        # Initialize components
        quiz_manager = QuizManager(data_file=args.data_file)
        llm_client = LLMClient(model=args.model)
        
        # Route to appropriate command
        if args.command == "generate":
            logger.info(f"Generating questions on topic: {args.topic}")
            # Import here to avoid circular imports
            from learningcompanion.modes import GenerateMode
            # Note: GenerateMode is interactive, would need modification for pure CLI
            print(f"Generating {args.count} questions about '{args.topic}'...")
            print("Note: This feature requires interactive review. Use the main menu for now.")
        
        elif args.command == "practice":
            logger.info("Starting practice mode")
            practice_mode = PracticeMode(quiz_manager, llm_client)
            practice_mode.run()
        
        elif args.command == "test":
            logger.info(f"Starting test with {args.count} questions")
            test_mode = QuizTestMode(quiz_manager, llm_client)
            test_mode.run()
        
        elif args.command == "stats":
            logger.info("Showing statistics")
            stats = StatisticsViewer(quiz_manager)
            if args.summary:
                stats.show_summary()
            else:
                stats.run()
        
        elif args.command == "manage":
            logger.info("Managing questions")
            manage = ManageMode(quiz_manager)
            if args.list:
                manage.list_questions()
            elif args.enable:
                manage.enable_question()
            elif args.disable:
                manage.disable_question()
            else:
                manage.run()
    
    except Exception as e:
        logger.exception(f"Error in CLI: {e}")
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()