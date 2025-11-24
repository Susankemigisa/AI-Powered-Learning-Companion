"""
Manual test for Statistics Viewer and Manage Mode.

This script lets you interactively test the stats and management features.
"""

from learningcompanion.models import QuizManager, MCQQuestion, FreeformQuestion
from learningcompanion.modes import StatisticsViewer, ManageMode

print("=" * 60)
print("🧪 MANUAL TEST: Statistics & Management")
print("=" * 60)

# Initialize
print("\n1. Initializing QuizManager...")
quiz_manager = QuizManager(data_file="data/test_questions.json")

# Add some test questions if database is empty
if len(quiz_manager) == 0:
    print("\n2. Adding sample questions for testing...")
    
    sample_questions = [
        MCQQuestion(
            question_text="What is the capital of France?",
            correct_answer="Paris",
            options=["London", "Paris", "Berlin", "Madrid"],
            topic="Geography"
        ),
        MCQQuestion(
            question_text="What is 2 + 2?",
            correct_answer="4",
            options=["2", "3", "4", "5"],
            topic="Mathematics"
        ),
        FreeformQuestion(
            question_text="Explain what a variable is in programming.",
            correct_answer="A variable is a container that stores data values.",
            topic="Programming"
        ),
        FreeformQuestion(
            question_text="What is photosynthesis?",
            correct_answer="The process by which plants convert light energy into chemical energy.",
            topic="Biology"
        )
    ]
    
    # Add some statistics to make it interesting
    sample_questions[0].update_statistics(correct=True, mode="practice")
    sample_questions[0].update_statistics(correct=True, mode="practice")
    sample_questions[0].update_statistics(correct=False, mode="practice")
    
    sample_questions[1].update_statistics(correct=True, mode="test")
    sample_questions[1].update_statistics(correct=True, mode="test")
    sample_questions[1].update_statistics(correct=True, mode="test")
    sample_questions[1].update_statistics(correct=False, mode="test")
    
    sample_questions[2].update_statistics(correct=False, mode="practice")
    sample_questions[2].update_statistics(correct=False, mode="practice")
    
    # Disable one question
    sample_questions[3].enabled = False
    
    quiz_manager.add_questions(sample_questions)
    quiz_manager.save_questions()
    
    print(f"✅ Added {len(sample_questions)} sample questions")

print(f"\n📊 Current database: {len(quiz_manager)} questions")

# Choose mode
print("\n" + "=" * 60)
print("Which mode would you like to test?")
print("  1. Statistics Viewer")
print("  2. Manage Questions")
print("  3. Test Both")
print("=" * 60)

choice = input("\n👉 Choose (1-3): ").strip()

if choice == "1":
    viewer = StatisticsViewer(quiz_manager)
    viewer.run()
elif choice == "2":
    manage = ManageMode(quiz_manager)
    manage.run()
elif choice == "3":
    print("\n📊 Testing Statistics Viewer first...\n")
    input("Press Enter to start Statistics Viewer...")
    viewer = StatisticsViewer(quiz_manager)
    viewer.run()
    
    print("\n🔧 Testing Manage Mode next...\n")
    input("Press Enter to start Manage Mode...")
    manage = ManageMode(quiz_manager)
    manage.run()

print("\n" + "=" * 60)
print("✅ Manual test complete!")
print("=" * 60)