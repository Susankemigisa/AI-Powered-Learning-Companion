"""
Manual test for Generate Mode.

This script tests the question generation interface.
You'll be able to generate real questions and see the full workflow.
"""

from learningcompanion.models import QuizManager
from learningcompanion.modes.generate_mode import GenerateMode
from learningcompanion.services import LLMClient

print("=" * 60)
print("🧪 MANUAL TEST: Generate Questions Mode")
print("=" * 60)

# Initialize components
print("\n1. Initializing components...")
quiz_manager = QuizManager(data_file="data/test_questions.json")
llm_client = LLMClient()

print(f"✅ QuizManager initialized ({len(quiz_manager)} existing questions)")
print(f"✅ LLMClient initialized (model: {llm_client.model})")

# Run Generate Mode
print("\n2. Starting Generate Mode...\n")
generate_mode = GenerateMode(quiz_manager, llm_client)
generate_mode.run()

print("\n" + "=" * 60)
print("✅ Manual test complete!")
print(f"📊 Total questions now: {quiz_manager.get_question_count()}")
print("=" * 60)
