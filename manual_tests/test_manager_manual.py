"""Manual test for QuizManager."""

from learningcompanion.models import FreeformQuestion, MCQQuestion, QuizManager

# Create manager
print("Creating QuizManager...")
manager = QuizManager(data_file="data/test_questions.json")

# Add some questions
print("\nAdding questions...")
q1 = MCQQuestion(
    question_text="What is the capital of France?",
    correct_answer="Paris",
    options=["London", "Paris", "Berlin", "Madrid"],
    topic="Geography",
)

q2 = FreeformQuestion(
    question_text="Explain what a variable is in programming.",
    correct_answer="A variable is a container that stores data values.",
    topic="Programming Basics",
)

q3 = MCQQuestion(
    question_text="What is 2 + 2?",
    correct_answer="4",
    options=["2", "3", "4", "5"],
    topic="Mathematics",
)

manager.add_questions([q1, q2, q3])
print(f"✅ Added {len(manager)} questions")

# Save
print("\nSaving questions...")
manager.save_questions()

# Get statistics
print("\nStatistics:")
stats = manager.get_statistics_summary()
for key, value in stats.items():
    print(f"  {key}: {value}")

# Test filtering
print("\nActive questions:")
for q in manager.get_active_questions():
    print(f"  - {q.question_text[:50]}...")

print("\nMCQ questions:")
for q in manager.get_questions_by_type("mcq"):
    print(f"  - {q.question_text[:50]}...")

# Test disable
print("\nDisabling first question...")
manager.disable_question(q1.id)
manager.save_questions()

print(f"\nActive questions now: {manager.get_active_question_count()}")

print("\n✅ Manual test complete!")
print("Check the file: data/test_questions.json")
