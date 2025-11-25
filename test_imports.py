"""Test that imports work correctly."""

# Test 1: Import from models package
from learningcompanion.models import MCQQuestion, FreeformQuestion

# Test 2: Create an MCQ question
q = MCQQuestion(
    question_text="What is 2 + 2?",
    correct_answer="4",
    options=["2", "3", "4", "5"],
    topic="Math"
)

print(f"✅ Created question: {q}")
print(f"✅ Question type: {q.get_type()}")
print(f"✅ Correct answer test: {q.evaluate_answer('4')}")

# Test 3: Create a freeform question
q2 = FreeformQuestion(
    question_text="Explain Python",
    correct_answer="A programming language",
    topic="Python"
)

print(f"✅ Created freeform question: {q2}")
print(f"✅ Question type: {q2.get_type()}")

print("\n🎉 All imports working correctly!")