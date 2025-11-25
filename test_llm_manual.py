"""Manual test for LLMClient with real OpenAI API.

WARNING: This will use your API credits!
"""

from learningcompanion.services import LLMClient
from learningcompanion.models import FreeformQuestion

print("=" * 60)
print("MANUAL TEST: LLMClient with Real OpenAI API")
print("=" * 60)

# Initialize client
print("\n1. Initializing LLMClient...")
try:
    client = LLMClient()
    print("✅ Client initialized successfully")
    print(f"   Model: {client.model}")
except Exception as e:
    print(f"❌ Failed to initialize: {e}")
    exit(1)

# Test connection
print("\n2. Testing API connection...")
if client.test_connection():
    print("✅ Connection test passed")
else:
    print("❌ Connection test failed")
    exit(1)

# Generate questions
print("\n3. Generating questions...")
topic = "Python Lists"
print(f"   Topic: {topic}")

try:
    questions = client.generate_questions(
        topic=topic,
        num_questions=3,
        num_mcq=2,
        num_freeform=1
    )
    
    print(f"\n✅ Generated {len(questions)} questions:\n")
    
    for i, q in enumerate(questions, 1):
        print(f"   Question {i} ({q.get_type().upper()}):")
        print(f"   Q: {q.question_text}")
        if q.get_type() == "mcq":
            print(f"   Options: {q.options}")
        print(f"   Answer: {q.correct_answer}")
        print()

except Exception as e:
    print(f"❌ Failed to generate questions: {e}")
    exit(1)

# Test freeform evaluation
print("\n4. Testing freeform answer evaluation...")

test_question = FreeformQuestion(
    question_text="What is a Python list?",
    correct_answer="A list is a mutable, ordered collection of items in Python.",
    topic="Python"
)

# Test correct answer
print("\n   Test Case 1: Good Answer")
good_answer = "A list is an ordered sequence of elements that can be modified."
try:
    is_correct, feedback = client.evaluate_freeform_answer(test_question, good_answer)
    print(f"   User Answer: {good_answer}")
    print(f"   Result: {'✅ CORRECT' if is_correct else '❌ INCORRECT'}")
    print(f"   Feedback: {feedback}")
except Exception as e:
    print(f"   ❌ Evaluation failed: {e}")

# Test incorrect answer
print("\n   Test Case 2: Incomplete Answer")
bad_answer = "A list stores data."
try:
    is_correct, feedback = client.evaluate_freeform_answer(test_question, bad_answer)
    print(f"   User Answer: {bad_answer}")
    print(f"   Result: {'✅ CORRECT' if is_correct else '❌ INCORRECT'}")
    print(f"   Feedback: {feedback}")
except Exception as e:
    print(f"   ❌ Evaluation failed: {e}")

print("\n" + "=" * 60)
print("✅ Manual test complete!")
print("=" * 60)