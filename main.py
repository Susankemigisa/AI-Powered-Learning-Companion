"""
AI-Powered Learning Companion - Main Application
"""

import sys

from learningcompanion.models import QuizManager
from learningcompanion.modes import (
    GenerateMode,
    ManageMode,
    PracticeMode,
    QuizTestMode,
    StatisticsViewer,
)
from learningcompanion.services import LLMClient
from learningcompanion.utils import setup_logger

# Initialize logger
logger = setup_logger(__name__)


def print_welcome():
    """Display welcome message and introduction."""
    print("\n" + "=" * 60)
    print("   🎓 AI-POWERED LEARNING COMPANION")
    print("=" * 60)
    print("\n   Welcome to your intelligent study partner!")
    print("   Using AI to help you learn better and faster.\n")
    print("   Features:")
    print("   • 🤖 AI-generated questions on any topic")
    print("   • 🎯 Adaptive practice (focuses on weak areas)")
    print("   • 📝 Formal testing with grades")
    print("   • 📊 Performance tracking")
    print("   • 🔧 Complete question management")
    print("\n" + "=" * 60)


def print_main_menu(quiz_manager: QuizManager):
    """Display the main menu."""
    total_questions = quiz_manager.get_question_count()
    active_questions = quiz_manager.get_active_question_count()

    print("\n" + "=" * 60)
    print("📚 MAIN MENU")
    print("=" * 60)
    print(f"\n💾 Database: {total_questions} questions ({active_questions} active)")
    print("\nWhat would you like to do?\n")
    print("  1. 🤖 Generate Questions (AI)")
    print("  2. 🎯 Practice Mode (Adaptive Learning)")
    print("  3. 📝 Test Mode (Formal Assessment)")
    print("  4. 📊 View Statistics")
    print("  5. 🔧 Manage Questions")
    print("  6. ❓ Help & Information")
    print("  7. 🚪 Exit")
    print("\n" + "=" * 60)


def show_help():
    """Display help information."""
    print("\n" + "=" * 60)
    print("❓ HELP & INFORMATION")
    print("=" * 60)
    print("\n📖 Quick Start Guide:\n")
    print("1️⃣  Generate Questions:")
    print("    • Enter any topic (e.g., 'Python Lists', 'World War II')")
    print("    • AI creates questions for you")
    print("    • Review and accept the ones you like\n")
    print("2️⃣  Practice Mode:")
    print("    • Intelligent learning system")
    print("    • Questions you miss appear more often")
    print("    • Questions you master appear less often")
    print("    • Exit anytime you want\n")
    print("3️⃣  Test Mode:")
    print("    • Formal assessment")
    print("    • Random question selection")
    print("    • Get a grade (A-F)")
    print("    • Results saved to file\n")
    print("4️⃣  Statistics:")
    print("    • View all questions")
    print("    • See your performance")
    print("    • Find difficult questions")
    print("    • Track progress\n")
    print("5️⃣  Manage Questions:")
    print("    • Enable/disable questions")
    print("    • Delete questions")
    print("    • Search by ID\n")
    print("💡 Tips:")
    print("    • Start by generating questions on a topic")
    print("    • Practice regularly for best results")
    print("    • Take tests to measure progress")
    print("    • Review statistics to find weak areas")
    print("\n" + "=" * 60)


def get_menu_choice() -> str:
    """Get user's menu choice."""
    choice = input("\n👉 Choose option (1-7): ").strip()
    return choice


def run_application():
    """Main application loop."""
    # Display welcome message
    print_welcome()

    # Initialize components
    logger.info("Initializing application components...")
    print("\n🔧 Initializing...")

    try:
        quiz_manager = QuizManager(data_file="data/questions.json")
        llm_client = LLMClient()
        logger.info("Application initialized successfully")
        print("✅ System ready!")
    except ValueError as e:
        logger.error(f"Initialization failed: {e}")
        print(f"\n❌ Initialization failed: {e}")
        print("\n💡 Make sure you have set OPENAI_API_KEY in your .env file")
        print("   Example: OPENAI_API_KEY=sk-your-key-here")
        sys.exit(1)
    except Exception as e:
        logger.exception(f"Unexpected error during initialization: {e}")
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)

    # Main loop
    while True:
        try:
            print_main_menu(quiz_manager)
            choice = get_menu_choice()

            logger.debug(f"User selected menu option: {choice}")

            if choice == "1":
                logger.info("Starting Generate Questions mode")
                generate_mode = GenerateMode(quiz_manager, llm_client)
                generate_mode.run()

            elif choice == "2":
                logger.info("Starting Practice mode")
                practice_mode = PracticeMode(quiz_manager, llm_client)
                practice_mode.run()

            elif choice == "3":
                logger.info("Starting Test mode")
                test_mode = QuizTestMode(quiz_manager, llm_client)
                test_mode.run()

            elif choice == "4":
                logger.info("Starting Statistics viewer")
                stats_viewer = StatisticsViewer(quiz_manager)
                stats_viewer.run()

            elif choice == "5":
                logger.info("Starting Manage mode")
                manage_mode = ManageMode(quiz_manager)
                manage_mode.run()

            elif choice == "6":
                show_help()
                input("\n⏸️  Press Enter to continue...")

            elif choice == "7":
                logger.info("User exiting application")
                print("\n" + "=" * 60)
                print("👋 Thank you for using AI Learning Companion!")
                print("   Keep learning and growing! 🚀")
                print("=" * 60 + "\n")
                sys.exit(0)

            else:
                logger.warning(f"Invalid menu choice: {choice}")
                print("\n⚠️  Invalid choice. Please enter a number from 1-7.")
                input("\n⏸️  Press Enter to continue...")

        except KeyboardInterrupt:
            logger.info("Keyboard interrupt received")
            print("\n\n⚠️  Interrupted by user.")
            confirm = input("👉 Do you want to exit? (y/n): ").strip().lower()
            if confirm == "y":
                logger.info("User confirmed exit")
                print("\n👋 Goodbye!\n")
                sys.exit(0)

        except Exception as e:
            logger.exception(f"Error in main loop: {e}")
            print(f"\n❌ An error occurred: {e}")
            print("   Please try again or report this issue.")
            input("\n⏸️  Press Enter to continue...")


if __name__ == "__main__":
    run_application()
