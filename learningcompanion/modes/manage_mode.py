"""
Manage Questions Mode - Enable, disable, and manage questions.

This module provides tools for managing the question database,
including enabling/disabling questions and viewing question details.
"""

from typing import Optional
from ..models.quiz_manager import QuizManager
from ..models.question import Question, MCQQuestion


class ManageMode:
    """
    Interactive mode for managing questions.
    
    Allows users to:
    - List all questions
    - Enable questions
    - Disable questions
    - View question details before changes
    - Confirm changes before applying
    """
    
    def __init__(self, quiz_manager: QuizManager):
        """
        Initialize Manage Mode.
        
        Args:
            quiz_manager: QuizManager instance
        """
        self.quiz_manager = quiz_manager
    
    def run(self) -> None:
        """
        Run the question management mode.
        
        Main entry point for managing questions.
        """
        while True:
            print("\n" + "=" * 60)
            print("🔧 MANAGE QUESTIONS")
            print("=" * 60)
            print("\nWhat would you like to do?")
            print("  1. List All Questions")
            print("  2. Enable a Question")
            print("  3. Disable a Question")
            print("  4. Toggle Question Status (Enable/Disable)")
            print("  5. Search Question by ID")
            print("  6. Delete a Question")
            print("  7. Back to Main Menu")
            
            choice = input("\n👉 Choose option (1-7): ").strip()
            
            if choice == "1":
                self.list_questions()
            elif choice == "2":
                self.enable_question()
            elif choice == "3":
                self.disable_question()
            elif choice == "4":
                self.toggle_question()
            elif choice == "5":
                self.search_question()
            elif choice == "6":
                self.delete_question()
            elif choice == "7":
                print("\n👋 Returning to main menu...")
                break
            else:
                print("⚠️  Invalid choice. Please enter 1-7.")
            
            if choice in ["2", "3", "4", "6"]:
                # Save changes after modifications
                self.quiz_manager.save_questions()
    
    def list_questions(self) -> None:
        """List all questions with their IDs and status."""
        print("\n" + "=" * 60)
        print("📋 ALL QUESTIONS")
        print("=" * 60)
        
        questions = self.quiz_manager.get_all_questions()
        
        if not questions:
            print("\n⚠️  No questions in database.")
            return
        
        print(f"\nTotal: {len(questions)} questions\n")
        
        # Group by status
        active = [q for q in questions if q.enabled]
        disabled = [q for q in questions if not q.enabled]
        
        if active:
            print(f"✅ ACTIVE QUESTIONS ({len(active)}):")
            for i, q in enumerate(active, 1):
                self._display_question_summary(q, i)
        
        if disabled:
            print(f"\n❌ DISABLED QUESTIONS ({len(disabled)}):")
            for i, q in enumerate(disabled, 1):
                self._display_question_summary(q, i)
    
    def enable_question(self) -> None:
        """Enable a question by ID."""
        print("\n" + "=" * 60)
        print("✅ ENABLE QUESTION")
        print("=" * 60)
        
        question_id = self._get_question_id()
        if not question_id:
            return
        
        question = self.quiz_manager.get_question_by_id(question_id)
        
        if not question:
            print(f"❌ Question not found: {question_id}")
            return
        
        if question.enabled:
            print(f"\n⚠️  This question is already enabled!")
            return
        
        # Show question details
        print("\n📋 Question Details:")
        self._display_question_full(question)
        
        # Confirm
        confirm = input("\n👉 Enable this question? (y/n): ").strip().lower()
        
        if confirm == 'y':
            self.quiz_manager.enable_question(question_id)
            print(f"✅ Question enabled successfully!")
        else:
            print("❌ Enable cancelled.")
    
    def disable_question(self) -> None:
        """Disable a question by ID."""
        print("\n" + "=" * 60)
        print("❌ DISABLE QUESTION")
        print("=" * 60)
        
        question_id = self._get_question_id()
        if not question_id:
            return
        
        question = self.quiz_manager.get_question_by_id(question_id)
        
        if not question:
            print(f"❌ Question not found: {question_id}")
            return
        
        if not question.enabled:
            print(f"\n⚠️  This question is already disabled!")
            return
        
        # Show question details
        print("\n📋 Question Details:")
        self._display_question_full(question)
        
        # Confirm
        confirm = input("\n👉 Disable this question? (y/n): ").strip().lower()
        
        if confirm == 'y':
            self.quiz_manager.disable_question(question_id)
            print(f"✅ Question disabled successfully!")
        else:
            print("❌ Disable cancelled.")
    
    def toggle_question(self) -> None:
        """Toggle a question's status (enable if disabled, disable if enabled)."""
        print("\n" + "=" * 60)
        print("🔄 TOGGLE QUESTION STATUS")
        print("=" * 60)
        
        question_id = self._get_question_id()
        if not question_id:
            return
        
        question = self.quiz_manager.get_question_by_id(question_id)
        
        if not question:
            print(f"❌ Question not found: {question_id}")
            return
        
        # Show current status
        current_status = "ACTIVE" if question.enabled else "DISABLED"
        new_status = "DISABLED" if question.enabled else "ACTIVE"
        
        print(f"\n📊 Current Status: {current_status}")
        print(f"📊 New Status: {new_status}")
        
        # Show question details
        print("\n📋 Question Details:")
        self._display_question_full(question)
        
        # Confirm
        confirm = input(f"\n👉 Change status to {new_status}? (y/n): ").strip().lower()
        
        if confirm == 'y':
            if question.enabled:
                self.quiz_manager.disable_question(question_id)
            else:
                self.quiz_manager.enable_question(question_id)
            print(f"✅ Question status changed to {new_status}!")
        else:
            print("❌ Toggle cancelled.")
    
    def search_question(self) -> None:
        """Search for a question by ID and display details."""
        print("\n" + "=" * 60)
        print("🔍 SEARCH QUESTION")
        print("=" * 60)
        
        question_id = self._get_question_id()
        if not question_id:
            return
        
        question = self.quiz_manager.get_question_by_id(question_id)
        
        if not question:
            print(f"❌ Question not found: {question_id}")
            return
        
        print("\n📋 QUESTION FOUND:")
        self._display_question_full(question)
    
    def delete_question(self) -> None:
        """Delete a question permanently."""
        print("\n" + "=" * 60)
        print("🗑️  DELETE QUESTION")
        print("=" * 60)
        print("\n⚠️  WARNING: This action cannot be undone!")
        
        question_id = self._get_question_id()
        if not question_id:
            return
        
        question = self.quiz_manager.get_question_by_id(question_id)
        
        if not question:
            print(f"❌ Question not found: {question_id}")
            return
        
        # Show question details
        print("\n📋 Question to Delete:")
        self._display_question_full(question)
        
        # Double confirm
        print("\n⚠️  This will permanently delete this question!")
        confirm1 = input("👉 Are you sure? (type 'DELETE' to confirm): ").strip()
        
        if confirm1 == 'DELETE':
            confirm2 = input("👉 Final confirmation (y/n): ").strip().lower()
            
            if confirm2 == 'y':
                self.quiz_manager.delete_question(question_id)
                print(f"✅ Question deleted permanently!")
            else:
                print("❌ Delete cancelled.")
        else:
            print("❌ Delete cancelled.")
    
    def _get_question_id(self) -> Optional[str]:
        """
        Prompt user for a question ID.
        
        Returns:
            Question ID string, or None if cancelled
        """
        # Show hint about listing questions
        print("\n💡 Tip: Use 'List All Questions' to see all IDs")
        
        question_id = input("\n👉 Enter Question ID (or 'cancel'): ").strip()
        
        if question_id.lower() == 'cancel':
            print("❌ Operation cancelled.")
            return None
        
        if not question_id:
            print("⚠️  Question ID cannot be empty.")
            return None
        
        return question_id
    
    def _display_question_summary(self, question: Question, index: int) -> None:
        """
        Display a brief summary of a question.
        
        Args:
            question: The Question to display
            index: The question number in the list
        """
        status = "✅" if question.enabled else "❌"
        type_icon = "📋" if question.get_type() == "mcq" else "✍️"
        
        # Truncate question text
        question_text = question.question_text
        if len(question_text) > 60:
            question_text = question_text[:60] + "..."
        
        print(f"   {index}. {status} {type_icon} {question.topic}")
        print(f"      ID: {question.id[:8]}... | {question_text}")
    
    def _display_question_full(self, question: Question) -> None:
        """
        Display full details of a question.
        
        Args:
            question: The Question to display
        """
        status = "✅ ACTIVE" if question.enabled else "❌ DISABLED"
        
        print(f"\nID: {question.id}")
        print(f"Status: {status}")
        print(f"Type: {question.get_type().upper()}")
        print(f"Topic: {question.topic}")
        print(f"Source: {question.source.upper()}")
        
        print(f"\n❓ Question:")
        print(f"   {question.question_text}")
        
        if isinstance(question, MCQQuestion):
            print(f"\n📋 Options:")
            for i, option in enumerate(question.options, 1):
                marker = "✓" if option == question.correct_answer else " "
                print(f"   {i}. [{marker}] {option}")
        else:
            print(f"\n✅ Reference Answer:")
            print(f"   {question.correct_answer}")
        
        # Show statistics if any
        total_attempts = question.get_total_attempts()
        if total_attempts > 0:
            print(f"\n📊 Statistics:")
            print(f"   Total Attempts: {total_attempts}")
            print(f"   Correct: {question.times_correct}")
            print(f"   Incorrect: {question.times_incorrect}")
            print(f"   Success Rate: {question.get_success_rate():.1f}%")


def run_manage_mode(quiz_manager: QuizManager) -> None:
    """
    Convenience function to run Manage Mode.
    
    Args:
        quiz_manager: QuizManager instance
    """
    mode = ManageMode(quiz_manager)
    mode.run()