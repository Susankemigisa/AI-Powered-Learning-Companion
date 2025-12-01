"""
Manual test for Practice and Test modes.

This tests the core learning features with real AI evaluation.
"""

from learningcompanion.models import FreeformQuestion, MCQQuestion, QuizManager
from learningcompanion.modes import PracticeMode, QuizTestMode as TestMode
from learningcompanion.services import LLMClient

print("=" * 60)
print("🧪 MANUAL TEST: Practice & Test Modes")
print("=" * 60)

# Initialize
print("\n1. Initializing components...")
quiz_manager = QuizManager(data_file="data/test_questions.json")
llm_client = LLMClient()

# Make sure we have questions
if len(quiz_manager) < 3:
    print("\n2. Adding sample questions...")

    questions = [
        MCQQuestion(
            question_text="What is the capital of France?",
            correct_answer="Paris",
            options=["London", "Paris", "Berlin", "Madrid"],
            topic="Geography",
        ),
        MCQQuestion(
            question_text="What is 2 + 2?",
            correct_answer="4",
            options=["2", "3", "4", "5"],
            topic="Mathematics",
        ),
        FreeformQuestion(
            question_text="What is a variable in programming?",
            correct_answer="A variable is a container that stores data values.",
            topic="Programming",
        ),
    ]

    quiz_manager.add_questions(questions)
    quiz_manager.save_questions()
    print(f"✅ Added {len(questions)} questions")

print(f"\n📊 Database: {len(quiz_manager)} questions")

# Choose mode
print("\n" + "=" * 60)
print("Which mode would you like to test?")
print("  1. Practice Mode (Adaptive Learning)")
print("  2. Test Mode (Formal Assessment)")
print("  3. Test Both")
print("=" * 60)

choice = input("\n👉 Choose (1-3): ").strip()

if choice == "1":
    practice = PracticeMode(quiz_manager, llm_client)
    practice.run()
elif choice == "2":
    test = TestMode(quiz_manager, llm_client)
    test.run()
elif choice == "3":
    print("\n📚 Testing Practice Mode first...\n")
    input("Press Enter to start Practice Mode...")
    practice = PracticeMode(quiz_manager, llm_client)
    practice.run()

    print("\n📝 Testing Test Mode next...\n")
    input("Press Enter to start Test Mode...")
    test = TestMode(quiz_manager, llm_client)
    test.run()

print("\n" + "=" * 60)
print("✅ Manual test complete!")
print("💡 Check data/results.txt for test results")
print("=" * 60)
