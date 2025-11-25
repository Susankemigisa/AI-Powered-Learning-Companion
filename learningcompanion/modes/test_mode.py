"""
Test Mode - Formal assessment with random question selection.

This module provides a testing interface where users take formal tests
with a fixed number of questions, random selection, and final scoring.
"""

import random
from datetime import datetime
from typing import List, Tuple
from ..models.quiz_manager import QuizManager
from ..models.question import Question, MCQQuestion, FreeformQuestion
from ..services.llm_client import LLMClient


class QuizTestMode:
    """
    Formal test mode with random question selection.
    
    Features:
    - User selects number of questions
    - Random selection (no repetition within test)
    - All questions must be answered
    - Final score at the end
    - Results saved to file with timestamp
    """
    
    def __init__(self, quiz_manager: QuizManager, llm_client: LLMClient):
        """
        Initialize Test Mode.
        
        Args:
            quiz_manager: QuizManager instance
            llm_client: LLMClient instance for AI evaluation
        """
        self.quiz_manager = quiz_manager
        self.llm_client = llm_client
        self.results_file = "data/results.txt"
    
    def run(self) -> None:
        """
        Run the test mode.
        
        Main entry point for taking a test.
        """
        print("\n" + "=" * 60)
        print("📝 TEST MODE")
        print("=" * 60)
        print("\nFormal Assessment:")
        print("  • Questions selected randomly")
        print("  • All questions must be answered")
        print("  • Score shown at the end")
        print("  • Results saved to file")
        
        # Check available questions
        active_questions = self.quiz_manager.get_active_questions()
        
        if not active_questions:
            print("\n❌ No active questions available for testing.")
            print("   Please generate or enable some questions first.")
            return
        
        print(f"\n📚 {len(active_questions)} active questions available")
        
        # Get number of questions for test
        num_questions = self._get_test_size(len(active_questions))
        
        if num_questions == 0:
            print("\n❌ Test cancelled.")
            return
        
        # Confirm start
        print(f"\n⚠️  This test will have {num_questions} questions.")
        print("   You must answer all questions.")
        confirm = input("\n👉 Ready to start? (y/n): ").strip().lower()
        
        if confirm != 'y':
            print("\n❌ Test cancelled.")
            return
        
        # Select questions randomly
        test_questions = random.sample(active_questions, num_questions)
        
        # Take the test
        score = self._take_test(test_questions)
        
        # Show final results
        self._show_final_results(score, num_questions)
        
        # Save results
        self._save_results(score, num_questions)
        
        # Update statistics and save
        self.quiz_manager.save_questions()
        print("\n💾 Test results and statistics saved!")
    
    def _get_test_size(self, max_questions: int) -> int:
        """
        Ask user how many questions they want on the test.
        
        Args:
            max_questions: Maximum available questions
            
        Returns:
            Number of questions for test (0 if cancelled)
        """
        print(f"\n🔢 How many questions would you like on your test?")
        print(f"   (Available: 1-{max_questions})")
        
        try:
            num = int(input("\n👉 Number of questions: ").strip())
            
            if num < 1:
                print("⚠️  Must be at least 1 question.")
                return 0
            
            if num > max_questions:
                print(f"⚠️  Only {max_questions} questions available. Using maximum.")
                return max_questions
            
            return num
        
        except ValueError:
            print("⚠️  Invalid input. Test cancelled.")
            return 0
    
    def _take_test(self, questions: List[Question]) -> int:
        """
        Administer the test.
        
        Args:
            questions: List of questions for the test
            
        Returns:
            Number of correct answers
        """
        print("\n" + "=" * 60)
        print("🎯 TEST STARTED")
        print("=" * 60)
        
        correct_count = 0
        
        for i, question in enumerate(questions, 1):
            print("\n" + "-" * 60)
            print(f"Question {i}/{len(questions)}")
            print("-" * 60)
            
            # Present question
            self._present_question(question)
            
            # Get answer
            user_answer = self._get_user_answer(question)
            
            # Evaluate
            is_correct, feedback = self._evaluate_answer(question, user_answer)
            
            # Update count
            if is_correct:
                correct_count += 1
                print("\n✅ Correct!")
            else:
                print("\n❌ Incorrect")
                print(f"💡 {feedback}")
            
            # Update statistics
            self.quiz_manager.update_question_statistics(
                question.id,
                correct=is_correct,
                mode="test"
            )
        
        return correct_count
    
    def _present_question(self, question: Question) -> None:
        """
        Display a question.
        
        Args:
            question: The Question to present
        """
        print(f"📚 Topic: {question.topic}")
        print(f"🔤 Type: {question.get_type().upper()}")
        print(f"\n❓ {question.question_text}")
        
        if isinstance(question, MCQQuestion):
            print("\n📋 Options:")
            for i, option in enumerate(question.options, 1):
                print(f"   {i}. {option}")
    
    def _get_user_answer(self, question: Question) -> str:
        """
        Get the user's answer.
        
        Args:
            question: The Question being answered
            
        Returns:
            User's answer
        """
        if isinstance(question, MCQQuestion):
            return self._get_mcq_answer(question)
        else:
            return self._get_freeform_answer()
    
    def _get_mcq_answer(self, question: MCQQuestion) -> str:
        """Get MCQ answer from user."""
        while True:
            choice = input("\n👉 Your answer (1-{}): ".format(len(question.options))).strip()
            
            try:
                choice_num = int(choice)
                if 1 <= choice_num <= len(question.options):
                    return question.options[choice_num - 1]
                else:
                    print(f"⚠️  Please enter a number between 1 and {len(question.options)}")
            except ValueError:
                # Try direct option match
                for option in question.options:
                    if choice.lower() == option.lower():
                        return option
                print("⚠️  Invalid input. Enter a number.")
    
    def _get_freeform_answer(self) -> str:
        """Get freeform text answer from user."""
        print("\n💭 Enter your answer:")
        answer = input("👉 ").strip()
        return answer
    
    def _evaluate_answer(
        self,
        question: Question,
        user_answer: str
    ) -> Tuple[bool, str]:
        """
        Evaluate the answer.
        
        Args:
            question: The Question
            user_answer: User's answer
            
        Returns:
            Tuple of (is_correct, feedback)
        """
        if isinstance(question, MCQQuestion):
            is_correct = question.evaluate_answer(user_answer)
            feedback = f"The correct answer is: {question.correct_answer}"
            return is_correct, feedback
        else:
            try:
                is_correct, feedback = self.llm_client.evaluate_freeform_answer(
                    question,
                    user_answer
                )
                return is_correct, feedback
            except Exception as e:
                print(f"\n⚠️  AI evaluation failed: {e}")
                return False, "Unable to evaluate answer."
    
    def _show_final_results(self, score: int, total: int) -> None:
        """
        Display final test results.
        
        Args:
            score: Number of correct answers
            total: Total number of questions
        """
        percentage = (score / total) * 100
        
        print("\n" + "=" * 60)
        print("🏁 TEST COMPLETE!")
        print("=" * 60)
        
        print(f"\n📊 FINAL SCORE")
        print(f"\n   {score} / {total} correct ({percentage:.1f}%)")
        
        # Visual bar
        self._show_success_bar(percentage)
        
        # Grade message
        print(f"\n🎓 Grade: {self._get_grade_letter(percentage)}")
        
        # Encouragement
        if percentage >= 90:
            print("\n🏆 Excellent! Outstanding performance!")
        elif percentage >= 80:
            print("\n🌟 Great job! Very good understanding!")
        elif percentage >= 70:
            print("\n👍 Good work! Solid understanding!")
        elif percentage >= 60:
            print("\n📚 Passing grade. Keep studying!")
        else:
            print("\n💪 Keep practicing! You'll improve!")
    
    def _get_grade_letter(self, percentage: float) -> str:
        """
        Convert percentage to letter grade.
        
        Args:
            percentage: Score percentage
            
        Returns:
            Letter grade (A, B, C, D, F)
        """
        if percentage >= 90:
            return "A"
        elif percentage >= 80:
            return "B"
        elif percentage >= 70:
            return "C"
        elif percentage >= 60:
            return "D"
        else:
            return "F"
    
    def _show_success_bar(self, percentage: float) -> None:
        """Display visual success bar."""
        bar_length = 30
        filled = int((percentage / 100) * bar_length)
        empty = bar_length - filled
        
        bar = "█" * filled + "░" * empty
        print(f"\n   [{bar}] {percentage:.1f}%")
    
    def _save_results(self, score: int, total: int) -> None:
        """
        Save test results to file.
        
        Args:
            score: Number of correct answers
            total: Total questions
        """
        percentage = (score / total) * 100
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        result_line = f"{timestamp} | Test Mode | Score: {score}/{total} ({percentage:.1f}%)\n"
        
        try:
            # Ensure data directory exists
            import os
            os.makedirs("data", exist_ok=True)
            
            # Append to results file
            with open(self.results_file, 'a', encoding='utf-8') as f:
                f.write(result_line)
            
            print(f"\n📝 Results saved to {self.results_file}")
        
        except Exception as e:
            print(f"\n⚠️  Failed to save results: {e}")


def run_test_mode(quiz_manager: QuizManager, llm_client: LLMClient) -> None:
    """
    Convenience function to run Test Mode.
    
    Args:
        quiz_manager: QuizManager instance
        llm_client: LLMClient instance
    """
    mode = QuizTestMode(quiz_manager, llm_client)
    mode.run()