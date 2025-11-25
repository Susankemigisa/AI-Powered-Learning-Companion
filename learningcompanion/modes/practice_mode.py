"""
Practice Mode - Intelligent adaptive learning with weighted question selection.

This module provides the core learning experience where users practice
questions with an adaptive algorithm that shows difficult questions more often.
"""

import random
from typing import List, Optional, Tuple
from ..models.quiz_manager import QuizManager
from ..models.question import Question, MCQQuestion, FreeformQuestion
from ..services.llm_client import LLMClient


class PracticeMode:
    """
    Interactive practice mode with weighted question selection.
    
    Features:
    - Weighted random selection (difficult questions appear more often)
    - Immediate feedback
    - AI evaluation for freeform answers
    - Real-time statistics updates
    - Continuous practice loop
    """
    
    def __init__(self, quiz_manager: QuizManager, llm_client: LLMClient):
        """
        Initialize Practice Mode.
        
        Args:
            quiz_manager: QuizManager instance for questions and stats
            llm_client: LLMClient instance for AI evaluation
        """
        self.quiz_manager = quiz_manager
        self.llm_client = llm_client
        self.session_stats = {
            "questions_answered": 0,
            "correct": 0,
            "incorrect": 0
        }
    
    def run(self) -> None:
        """
        Run the practice mode.
        
        Main entry point for the practice session.
        """
        print("\n" + "=" * 60)
        print("🎯 PRACTICE MODE")
        print("=" * 60)
        print("\nAdaptive Learning System:")
        print("  • Questions you get wrong will appear more frequently")
        print("  • Questions you master will appear less often")
        print("  • New questions have high priority")
        print("\nYou can quit anytime by typing 'quit' or 'q'")
        
        # Check if there are active questions
        active_questions = self.quiz_manager.get_active_questions()
        
        if not active_questions:
            print("\n❌ No active questions available for practice.")
            print("   Please generate or enable some questions first.")
            return
        
        print(f"\n📚 {len(active_questions)} active questions available")
        input("\n⏸️  Press Enter to start practicing...")
        
        # Practice loop
        while True:
            # Select a question using weighted algorithm
            question = self._select_question_weighted()
            
            if not question:
                print("\n⚠️  No more questions available.")
                break
            
            # Present the question
            print("\n" + "=" * 60)
            self._present_question(question)
            
            # Get user's answer
            user_answer = self._get_user_answer(question)
            
            # Check for quit
            if user_answer and user_answer.lower() in ['quit', 'q']:
                print("\n👋 Exiting practice mode...")
                break
            
            # Evaluate the answer
            is_correct, feedback = self._evaluate_answer(question, user_answer)
            
            # Show feedback
            self._show_feedback(is_correct, feedback, question)
            
            # Update statistics
            self.quiz_manager.update_question_statistics(
                question.id, 
                correct=is_correct, 
                mode="practice"
            )
            
            # Update session stats
            self._update_session_stats(is_correct)
            
            # Ask if user wants to continue
            if not self._continue_practice():
                break
        
        # Show session summary
        self._show_session_summary()
        
        # Save updated statistics
        self.quiz_manager.save_questions()
        print("\n💾 Progress saved!")
    
    def _select_question_weighted(self) -> Optional[Question]:
        """
        Select a question using weighted random selection.
        
        Questions with lower success rates (more mistakes) get higher weights,
        making them more likely to be selected.
        
        Returns:
            Selected Question, or None if no questions available
        """
        active_questions = self.quiz_manager.get_active_questions()
        
        if not active_questions:
            return None
        
        # Calculate weights for each question
        weights = []
        for question in active_questions:
            weight = self._calculate_question_weight(question)
            weights.append(weight)
        
        # Select question using weighted random choice
        selected = random.choices(active_questions, weights=weights, k=1)[0]
        
        return selected
    
    def _calculate_question_weight(self, question: Question) -> float:
        """
        Calculate the selection weight for a question.
        
        Higher weight = more likely to be selected
        
        Weight logic:
        - New questions (never answered): Weight = 10 (high priority)
        - Questions with attempts: Weight based on incorrect rate
        - Minimum weight = 1 (even mastered questions can appear)
        
        Args:
            question: The Question to calculate weight for
            
        Returns:
            Weight value (1.0 - 10.0)
        """
        total_attempts = question.get_total_attempts()
        
        if total_attempts == 0:
            # New question - give high priority
            return 10.0
        
        # Calculate incorrect rate
        incorrect_rate = question.times_incorrect / total_attempts
        
        # Weight is proportional to incorrect rate
        # Multiply by 10 to get range of 0-10
        weight = incorrect_rate * 10
        
        # Ensure minimum weight of 1.0
        weight = max(1.0, weight)
        
        return weight
    
    def _present_question(self, question: Question) -> None:
        """
        Display a question to the user.
        
        Args:
            question: The Question to present
        """
        # Show question metadata
        attempts = question.get_total_attempts()
        if attempts > 0:
            success_rate = question.get_success_rate()
            print(f"📊 Your stats on this question: {success_rate:.0f}% ({attempts} attempts)")
        else:
            print(f"✨ NEW QUESTION")
        
        print(f"📚 Topic: {question.topic}")
        print(f"🔤 Type: {question.get_type().upper()}")
        
        # Show the question
        print(f"\n❓ {question.question_text}")
        
        # Show options for MCQ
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
            User's answer as a string
        """
        if isinstance(question, MCQQuestion):
            return self._get_mcq_answer(question)
        else:
            return self._get_freeform_answer()
    
    def _get_mcq_answer(self, question: MCQQuestion) -> str:
        """
        Get MCQ answer from user.
        
        Args:
            question: The MCQQuestion
            
        Returns:
            Selected option text
        """
        while True:
            choice = input("\n👉 Your answer (1-{} or 'quit'): ".format(len(question.options))).strip()
            
            if choice.lower() in ['quit', 'q']:
                return choice
            
            # Try to parse as number
            try:
                choice_num = int(choice)
                if 1 <= choice_num <= len(question.options):
                    return question.options[choice_num - 1]
                else:
                    print(f"⚠️  Please enter a number between 1 and {len(question.options)}")
            except ValueError:
                # Maybe they typed the option text directly
                for option in question.options:
                    if choice.lower() == option.lower():
                        return option
                print("⚠️  Invalid input. Enter a number or 'quit'")
    
    def _get_freeform_answer(self) -> str:
        """
        Get freeform text answer from user.
        
        Returns:
            User's text answer
        """
        print("\n💭 Enter your answer (or 'quit' to exit):")
        answer = input("👉 ").strip()
        return answer
    
    def _evaluate_answer(
        self, 
        question: Question, 
        user_answer: str
    ) -> Tuple[bool, str]:
        """
        Evaluate the user's answer.
        
        Args:
            question: The Question being answered
            user_answer: User's answer
            
        Returns:
            Tuple of (is_correct: bool, feedback: str)
        """
        if isinstance(question, MCQQuestion):
            # MCQ - direct comparison
            is_correct = question.evaluate_answer(user_answer)
            feedback = f"The correct answer is: {question.correct_answer}"
            return is_correct, feedback
        
        else:
            # Freeform - use AI evaluation
            try:
                is_correct, feedback = self.llm_client.evaluate_freeform_answer(
                    question, 
                    user_answer
                )
                return is_correct, feedback
            
            except Exception as e:
                print(f"\n⚠️  AI evaluation failed: {e}")
                print("   Marking as incorrect for safety.")
                return False, "Unable to evaluate answer automatically."
    
    def _show_feedback(
        self, 
        is_correct: bool, 
        feedback: str, 
        question: Question
    ) -> None:
        """
        Display feedback to the user.
        
        Args:
            is_correct: Whether the answer was correct
            feedback: Feedback message
            question: The Question
        """
        print("\n" + "-" * 60)
        
        if is_correct:
            print("✅ CORRECT!")
            print(f"🎉 Great job!")
        else:
            print("❌ INCORRECT")
            print(f"💡 {feedback}")
            
            # For freeform, also show the reference answer
            if isinstance(question, FreeformQuestion):
                print(f"\n📖 Reference Answer:")
                print(f"   {question.correct_answer}")
        
        print("-" * 60)
    
    def _update_session_stats(self, is_correct: bool) -> None:
        """
        Update session statistics.
        
        Args:
            is_correct: Whether the answer was correct
        """
        self.session_stats["questions_answered"] += 1
        
        if is_correct:
            self.session_stats["correct"] += 1
        else:
            self.session_stats["incorrect"] += 1
    
    def _continue_practice(self) -> bool:
        """
        Ask user if they want to continue practicing.
        
        Returns:
            True to continue, False to stop
        """
        # Show current session stats
        total = self.session_stats["questions_answered"]
        correct = self.session_stats["correct"]
        
        if total > 0:
            percentage = (correct / total) * 100
            print(f"\n📊 Session Progress: {correct}/{total} correct ({percentage:.0f}%)")
        
        choice = input("\n👉 Continue practicing? (y/n): ").strip().lower()
        return choice in ['y', 'yes', '']
    
    def _show_session_summary(self) -> None:
        """Display summary of the practice session."""
        print("\n" + "=" * 60)
        print("📊 PRACTICE SESSION SUMMARY")
        print("=" * 60)
        
        total = self.session_stats["questions_answered"]
        correct = self.session_stats["correct"]
        incorrect = self.session_stats["incorrect"]
        
        if total == 0:
            print("\nNo questions answered in this session.")
            return
        
        percentage = (correct / total) * 100
        
        print(f"\n📝 Questions Answered: {total}")
        print(f"✅ Correct: {correct}")
        print(f"❌ Incorrect: {incorrect}")
        print(f"🎯 Success Rate: {percentage:.1f}%")
        
        # Visual bar
        self._show_success_bar(percentage)
        
        # Encouragement message
        if percentage >= 90:
            print("\n🏆 Outstanding! You're mastering this material!")
        elif percentage >= 70:
            print("\n🌟 Great work! Keep practicing!")
        elif percentage >= 50:
            print("\n💪 Good effort! You're improving!")
        else:
            print("\n📚 Keep practicing! You'll get there!")
    
    def _show_success_bar(self, percentage: float) -> None:
        """
        Display a visual bar for success rate.
        
        Args:
            percentage: Success rate (0-100)
        """
        bar_length = 30
        filled = int((percentage / 100) * bar_length)
        empty = bar_length - filled
        
        bar = "█" * filled + "░" * empty
        print(f"\n   [{bar}] {percentage:.1f}%")


def run_practice_mode(quiz_manager: QuizManager, llm_client: LLMClient) -> None:
    """
    Convenience function to run Practice Mode.
    
    Args:
        quiz_manager: QuizManager instance
        llm_client: LLMClient instance
    """
    mode = PracticeMode(quiz_manager, llm_client)
    mode.run()