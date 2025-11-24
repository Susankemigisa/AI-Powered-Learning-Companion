"""
Generate Questions Mode - AI-powered question generation.

This module provides an interactive interface for users to generate
questions on any topic using AI, review them, and save to the database.
"""

from typing import List, Optional
from ..models.quiz_manager import QuizManager
from ..models.question import Question, MCQQuestion, FreeformQuestion
from ..services.llm_client import LLMClient


class GenerateMode:
    """
    Interactive mode for generating questions using AI.
    
    Allows users to:
    - Specify a topic
    - Choose number of questions
    - Review AI-generated questions
    - Accept, reject, or edit questions
    - Save accepted questions to database
    """
    
    def __init__(self, quiz_manager: QuizManager, llm_client: LLMClient):
        """
        Initialize Generate Mode.
        
        Args:
            quiz_manager: QuizManager instance for saving questions
            llm_client: LLMClient instance for AI generation
        """
        self.quiz_manager = quiz_manager
        self.llm_client = llm_client
    
    def run(self) -> None:
        """
        Run the question generation mode.
        
        Main entry point for the interactive generation process.
        """
        print("\n" + "=" * 60)
        print("🤖 AI QUESTION GENERATION MODE")
        print("=" * 60)
        
        # Get topic from user
        topic = self._get_topic()
        if not topic:
            print("❌ No topic provided. Returning to main menu.")
            return
        
        # Get number of questions
        num_questions = self._get_number_of_questions()
        if num_questions == 0:
            print("❌ Invalid number. Returning to main menu.")
            return
        
        # Get question type distribution
        num_mcq, num_freeform = self._get_question_distribution(num_questions)
        
        # Generate questions
        print(f"\n🤖 Generating {num_questions} questions about '{topic}'...")
        print(f"   ({num_mcq} MCQ, {num_freeform} Freeform)")
        
        try:
            questions = self.llm_client.generate_questions(
                topic=topic,
                num_questions=num_questions,
                num_mcq=num_mcq,
                num_freeform=num_freeform
            )
            
            if not questions:
                print("❌ No questions were generated. Please try again.")
                return
            
            print(f"✅ Successfully generated {len(questions)} questions!\n")
        
        except Exception as e:
            print(f"❌ Error generating questions: {e}")
            return
        
        # Review and save questions
        self._review_and_save_questions(questions)
    
    def _get_topic(self) -> str:
        """
        Prompt user for the topic.
        
        Returns:
            The topic string, or empty string if cancelled
        """
        print("\n📚 What topic would you like to generate questions about?")
        print("   Examples: 'Python Lists', 'World War II', 'Photosynthesis'")
        
        topic = input("\n👉 Enter topic (or 'cancel' to exit): ").strip()
        
        if topic.lower() == 'cancel':
            return ""
        
        if not topic:
            print("⚠️  Topic cannot be empty.")
            return ""
        
        return topic
    
    def _get_number_of_questions(self) -> int:
        """
        Prompt user for number of questions to generate.
        
        Returns:
            Number of questions (1-20), or 0 if invalid
        """
        print("\n🔢 How many questions would you like to generate?")
        print("   Recommended: 3-10 questions")
        
        try:
            num = int(input("\n👉 Enter number (1-20): ").strip())
            
            if num < 1 or num > 20:
                print("⚠️  Please enter a number between 1 and 20.")
                return 0
            
            return num
        
        except ValueError:
            print("⚠️  Please enter a valid number.")
            return 0
    
    def _get_question_distribution(self, total: int) -> tuple[int, int]:
        """
        Determine distribution of MCQ vs Freeform questions.
        
        Args:
            total: Total number of questions
            
        Returns:
            Tuple of (num_mcq, num_freeform)
        """
        print("\n📊 Question Type Distribution:")
        print("   1. Balanced (60% MCQ, 40% Freeform)")
        print("   2. Mostly MCQ (80% MCQ, 20% Freeform)")
        print("   3. Mostly Freeform (20% MCQ, 80% Freeform)")
        print("   4. Custom")
        
        choice = input("\n👉 Choose distribution (1-4, default=1): ").strip()
        
        if choice == "2":
            num_mcq = int(total * 0.8)
            num_freeform = total - num_mcq
        elif choice == "3":
            num_mcq = int(total * 0.2)
            num_freeform = total - num_mcq
        elif choice == "4":
            return self._get_custom_distribution(total)
        else:  # Default or "1"
            num_mcq = int(total * 0.6)
            num_freeform = total - num_mcq
        
        return num_mcq, num_freeform
    
    def _get_custom_distribution(self, total: int) -> tuple[int, int]:
        """
        Get custom distribution from user.
        
        Args:
            total: Total number of questions
            
        Returns:
            Tuple of (num_mcq, num_freeform)
        """
        while True:
            try:
                num_mcq = int(input(f"👉 Number of MCQ questions (0-{total}): ").strip())
                
                if num_mcq < 0 or num_mcq > total:
                    print(f"⚠️  Please enter a number between 0 and {total}.")
                    continue
                
                num_freeform = total - num_mcq
                
                print(f"   → {num_mcq} MCQ, {num_freeform} Freeform")
                confirm = input("   Confirm? (y/n): ").strip().lower()
                
                if confirm == 'y':
                    return num_mcq, num_freeform
            
            except ValueError:
                print("⚠️  Please enter a valid number.")
    
    def _review_and_save_questions(self, questions: List[Question]) -> None:
        """
        Review each question with the user and save accepted ones.
        
        Args:
            questions: List of generated Question objects
        """
        print("\n" + "=" * 60)
        print("📝 REVIEW GENERATED QUESTIONS")
        print("=" * 60)
        print("\nFor each question, you can:")
        print("  [a] Accept - Save this question")
        print("  [r] Reject - Skip this question")
        print("  [e] Edit - Modify before saving")
        print("  [q] Quit - Save accepted questions and exit")
        
        accepted_questions = []
        
        for i, question in enumerate(questions, 1):
            print("\n" + "-" * 60)
            print(f"Question {i}/{len(questions)}")
            print("-" * 60)
            
            self._display_question(question)
            
            action = self._get_review_action()
            
            if action == 'a':
                accepted_questions.append(question)
                print("✅ Question accepted!")
            
            elif action == 'r':
                print("❌ Question rejected.")
            
            elif action == 'e':
                edited_question = self._edit_question(question)
                if edited_question:
                    accepted_questions.append(edited_question)
                    print("✅ Edited question accepted!")
                else:
                    print("❌ Edit cancelled.")
            
            elif action == 'q':
                print("\n⏹️  Review stopped by user.")
                break
        
        # Save accepted questions
        if accepted_questions:
            self._save_questions(accepted_questions)
        else:
            print("\n⚠️  No questions were accepted.")
    
    def _display_question(self, question: Question) -> None:
        """
        Display a question for review.
        
        Args:
            question: The Question to display
        """
        print(f"\n📌 Type: {question.get_type().upper()}")
        print(f"📚 Topic: {question.topic}")
        print(f"❓ Question: {question.question_text}")
        
        if isinstance(question, MCQQuestion):
            print(f"\n📋 Options:")
            for i, option in enumerate(question.options, 1):
                marker = "✓" if option == question.correct_answer else " "
                print(f"   {i}. [{marker}] {option}")
        else:
            print(f"\n✅ Reference Answer: {question.correct_answer}")
    
    def _get_review_action(self) -> str:
        """
        Get user's review action.
        
        Returns:
            Action code: 'a', 'r', 'e', or 'q'
        """
        while True:
            action = input("\n👉 Action [a/r/e/q]: ").strip().lower()
            
            if action in ['a', 'r', 'e', 'q']:
                return action
            
            print("⚠️  Invalid choice. Please enter a, r, e, or q.")
    
    def _edit_question(self, question: Question) -> Optional[Question]:
        """
        Allow user to edit a question.
        
        Args:
            question: The original Question
            
        Returns:
            Edited Question, or None if cancelled
        """
        print("\n✏️  EDIT QUESTION")
        print("   (Press Enter to keep current value)")
        
        # Edit question text
        new_text = input(f"\nQuestion [{question.question_text}]: ").strip()
        if new_text:
            question.question_text = new_text
        
        # Edit based on type
        if isinstance(question, MCQQuestion):
            return self._edit_mcq_question(question)
        else:
            return self._edit_freeform_question(question)
    
    def _edit_mcq_question(self, question: MCQQuestion) -> Optional[MCQQuestion]:
        """
        Edit MCQ-specific fields.
        
        Args:
            question: The MCQQuestion to edit
            
        Returns:
            Edited question or None if cancelled
        """
        print("\n📋 Edit Options (one per line, empty line when done):")
        print("   Current options:")
        for i, opt in enumerate(question.options, 1):
            print(f"   {i}. {opt}")
        
        print("\nEnter new options (or press Enter to keep current):")
        new_options = []
        for i in range(4):
            opt = input(f"   Option {i+1}: ").strip()
            if opt:
                new_options.append(opt)
            elif i < len(question.options):
                new_options.append(question.options[i])
        
        if new_options:
            question.options = new_options
        
        # Edit correct answer
        print(f"\n✅ Current correct answer: {question.correct_answer}")
        new_answer = input("   New correct answer (must match an option): ").strip()
        
        if new_answer:
            if new_answer not in question.options:
                print("⚠️  Warning: Answer doesn't match any option. Keeping original.")
            else:
                question.correct_answer = new_answer
        
        return question
    
    def _edit_freeform_question(self, question: FreeformQuestion) -> Optional[FreeformQuestion]:
        """
        Edit Freeform-specific fields.
        
        Args:
            question: The FreeformQuestion to edit
            
        Returns:
            Edited question or None if cancelled
        """
        print(f"\n✅ Current answer: {question.correct_answer}")
        new_answer = input("   New reference answer: ").strip()
        
        if new_answer:
            question.correct_answer = new_answer
        
        return question
    
    def _save_questions(self, questions: List[Question]) -> None:
        """
        Save accepted questions to the database.
        
        Args:
            questions: List of questions to save
        """
        print(f"\n💾 Saving {len(questions)} questions to database...")
        
        try:
            self.quiz_manager.add_questions(questions)
            self.quiz_manager.save_questions()
            
            print(f"✅ Successfully saved {len(questions)} questions!")
            print(f"📊 Total questions in database: {self.quiz_manager.get_question_count()}")
        
        except Exception as e:
            print(f"❌ Error saving questions: {e}")


def run_generate_mode(quiz_manager: QuizManager, llm_client: LLMClient) -> None:
    """
    Convenience function to run Generate Mode.
    
    Args:
        quiz_manager: QuizManager instance
        llm_client: LLMClient instance
    """
    mode = GenerateMode(quiz_manager, llm_client)
    mode.run()