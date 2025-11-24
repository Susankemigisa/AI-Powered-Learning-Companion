"""
Statistics Viewer - Display question statistics and performance metrics.

This module provides comprehensive views of the question database,
including individual question stats and overall summaries.
"""

from typing import List, Dict, Any
from ..models.quiz_manager import QuizManager
from ..models.question import Question, MCQQuestion, FreeformQuestion


class StatisticsViewer:
    """
    Display statistics and information about questions.
    
    Shows:
    - Individual question details
    - Performance metrics
    - Overall summaries
    - Filtered views by topic, type, status
    """
    
    def __init__(self, quiz_manager: QuizManager):
        """
        Initialize Statistics Viewer.
        
        Args:
            quiz_manager: QuizManager instance
        """
        self.quiz_manager = quiz_manager
    
    def run(self) -> None:
        """
        Run the statistics viewer mode.
        
        Main entry point for viewing statistics.
        """
        while True:
            print("\n" + "=" * 60)
            print("📊 STATISTICS & ANALYTICS")
            print("=" * 60)
            print("\nWhat would you like to view?")
            print("  1. Summary Statistics")
            print("  2. All Questions (Detailed)")
            print("  3. Questions by Topic")
            print("  4. Questions by Type (MCQ/Freeform)")
            print("  5. Active Questions Only")
            print("  6. Disabled Questions Only")
            print("  7. Performance Leaderboard (Best/Worst)")
            print("  8. Back to Main Menu")
            
            choice = input("\n👉 Choose option (1-8): ").strip()
            
            if choice == "1":
                self.show_summary()
            elif choice == "2":
                self.show_all_questions()
            elif choice == "3":
                self.show_questions_by_topic()
            elif choice == "4":
                self.show_questions_by_type()
            elif choice == "5":
                self.show_active_questions()
            elif choice == "6":
                self.show_disabled_questions()
            elif choice == "7":
                self.show_performance_leaderboard()
            elif choice == "8":
                print("\n👋 Returning to main menu...")
                break
            else:
                print("⚠️  Invalid choice. Please enter 1-8.")
            
            input("\n⏸️  Press Enter to continue...")
    
    def show_summary(self) -> None:
        """Display overall summary statistics."""
        print("\n" + "=" * 60)
        print("📊 SUMMARY STATISTICS")
        print("=" * 60)
        
        stats = self.quiz_manager.get_statistics_summary()
        
        print(f"\n📚 Question Database:")
        print(f"   Total Questions: {stats['total_questions']}")
        print(f"   Active: {stats['enabled_questions']} | Disabled: {stats['disabled_questions']}")
        print(f"   MCQ: {stats['mcq_questions']} | Freeform: {stats['freeform_questions']}")
        
        print(f"\n📖 Topics ({stats['unique_topics']} unique):")
        if stats['topics']:
            for topic in stats['topics']:
                topic_count = len(self.quiz_manager.get_questions_by_topic(topic))
                print(f"   • {topic} ({topic_count} questions)")
        else:
            print("   No questions yet")
        
        print(f"\n🎯 Performance:")
        print(f"   Total Attempts: {stats['total_attempts']}")
        print(f"   Total Correct: {stats['total_correct']}")
        if stats['total_attempts'] > 0:
            print(f"   Overall Success Rate: {stats['overall_success_rate']:.1f}%")
            self._show_success_bar(stats['overall_success_rate'])
        else:
            print("   No attempts yet")
    
    def show_all_questions(self) -> None:
        """Display all questions with detailed information."""
        print("\n" + "=" * 60)
        print("📋 ALL QUESTIONS (DETAILED VIEW)")
        print("=" * 60)
        
        questions = self.quiz_manager.get_all_questions()
        
        if not questions:
            print("\n⚠️  No questions in database.")
            return
        
        for i, question in enumerate(questions, 1):
            self._display_question_detail(question, i)
    
    def show_questions_by_topic(self) -> None:
        """Display questions grouped by topic."""
        print("\n" + "=" * 60)
        print("📚 QUESTIONS BY TOPIC")
        print("=" * 60)
        
        stats = self.quiz_manager.get_statistics_summary()
        
        if not stats['topics']:
            print("\n⚠️  No questions in database.")
            return
        
        print("\nAvailable topics:")
        for i, topic in enumerate(stats['topics'], 1):
            count = len(self.quiz_manager.get_questions_by_topic(topic))
            print(f"   {i}. {topic} ({count} questions)")
        
        choice = input("\n👉 Enter topic number (or 'all' for all topics): ").strip()
        
        if choice.lower() == 'all':
            for topic in stats['topics']:
                self._display_topic_section(topic)
        elif choice.isdigit() and 1 <= int(choice) <= len(stats['topics']):
            topic = stats['topics'][int(choice) - 1]
            self._display_topic_section(topic)
        else:
            print("⚠️  Invalid choice.")
    
    def show_questions_by_type(self) -> None:
        """Display questions filtered by type."""
        print("\n" + "=" * 60)
        print("🔤 QUESTIONS BY TYPE")
        print("=" * 60)
        
        print("\n1. MCQ Questions")
        print("2. Freeform Questions")
        
        choice = input("\n👉 Choose type (1-2): ").strip()
        
        if choice == "1":
            questions = self.quiz_manager.get_questions_by_type("mcq")
            print(f"\n📋 MCQ QUESTIONS ({len(questions)} total)\n")
        elif choice == "2":
            questions = self.quiz_manager.get_questions_by_type("freeform")
            print(f"\n✍️  FREEFORM QUESTIONS ({len(questions)} total)\n")
        else:
            print("⚠️  Invalid choice.")
            return
        
        if not questions:
            print("⚠️  No questions of this type.")
            return
        
        for i, question in enumerate(questions, 1):
            self._display_question_detail(question, i)
    
    def show_active_questions(self) -> None:
        """Display only active (enabled) questions."""
        print("\n" + "=" * 60)
        print("✅ ACTIVE QUESTIONS")
        print("=" * 60)
        
        questions = self.quiz_manager.get_active_questions()
        
        if not questions:
            print("\n⚠️  No active questions.")
            return
        
        print(f"\nShowing {len(questions)} active questions:\n")
        
        for i, question in enumerate(questions, 1):
            self._display_question_detail(question, i)
    
    def show_disabled_questions(self) -> None:
        """Display only disabled questions."""
        print("\n" + "=" * 60)
        print("❌ DISABLED QUESTIONS")
        print("=" * 60)
        
        all_questions = self.quiz_manager.get_all_questions()
        disabled_questions = [q for q in all_questions if not q.enabled]
        
        if not disabled_questions:
            print("\n✅ No disabled questions.")
            return
        
        print(f"\nShowing {len(disabled_questions)} disabled questions:\n")
        
        for i, question in enumerate(disabled_questions, 1):
            self._display_question_detail(question, i)
    
    def show_performance_leaderboard(self) -> None:
        """Display questions sorted by performance."""
        print("\n" + "=" * 60)
        print("🏆 PERFORMANCE LEADERBOARD")
        print("=" * 60)
        
        questions = [q for q in self.quiz_manager.get_all_questions() 
                     if q.get_total_attempts() > 0]
        
        if not questions:
            print("\n⚠️  No questions have been answered yet.")
            return
        
        # Sort by success rate
        sorted_questions = sorted(questions, 
                                  key=lambda q: q.get_success_rate(), 
                                  reverse=True)
        
        # Top performers
        print("\n🥇 TOP 5 EASIEST (Highest Success Rate):")
        for i, question in enumerate(sorted_questions[:5], 1):
            self._display_leaderboard_entry(question, i, "🟢")
        
        # Bottom performers
        print("\n🔴 TOP 5 HARDEST (Lowest Success Rate):")
        bottom_5 = sorted_questions[-5:][::-1]
        for i, question in enumerate(bottom_5, 1):
            self._display_leaderboard_entry(question, i, "🔴")
    
    def _display_question_detail(self, question: Question, index: int) -> None:
        """
        Display detailed information about a single question.
        
        Args:
            question: The Question to display
            index: The question number in the list
        """
        print("\n" + "-" * 60)
        print(f"Question #{index}")
        print("-" * 60)
        
        # Basic info
        status = "✅ ACTIVE" if question.enabled else "❌ DISABLED"
        print(f"ID: {question.id[:8]}...")
        print(f"Status: {status}")
        print(f"Type: {question.get_type().upper()}")
        print(f"Topic: {question.topic}")
        print(f"Source: {question.source.upper()}")
        
        # Question text
        print(f"\n❓ Question:")
        print(f"   {question.question_text}")
        
        # Type-specific info
        if isinstance(question, MCQQuestion):
            print(f"\n📋 Options:")
            for i, option in enumerate(question.options, 1):
                marker = "✓" if option == question.correct_answer else " "
                print(f"   {i}. [{marker}] {option}")
        else:
            print(f"\n✅ Reference Answer:")
            print(f"   {question.correct_answer[:100]}{'...' if len(question.correct_answer) > 100 else ''}")
        
        # Statistics
        total_attempts = question.get_total_attempts()
        if total_attempts > 0:
            success_rate = question.get_success_rate()
            print(f"\n📊 Statistics:")
            print(f"   Practice: {question.times_shown_practice} attempts")
            print(f"   Test: {question.times_shown_test} attempts")
            print(f"   Correct: {question.times_correct} | Incorrect: {question.times_incorrect}")
            print(f"   Success Rate: {success_rate:.1f}%")
            self._show_success_bar(success_rate)
        else:
            print(f"\n📊 Statistics: Not yet answered")
    
    def _display_topic_section(self, topic: str) -> None:
        """
        Display all questions for a specific topic.
        
        Args:
            topic: The topic to display
        """
        questions = self.quiz_manager.get_questions_by_topic(topic)
        
        print(f"\n{'=' * 60}")
        print(f"📚 TOPIC: {topic}")
        print(f"{'=' * 60}")
        print(f"Total questions: {len(questions)}")
        
        active = [q for q in questions if q.enabled]
        print(f"Active: {len(active)} | Disabled: {len(questions) - len(active)}")
        
        for i, question in enumerate(questions, 1):
            self._display_question_detail(question, i)
    
    def _display_leaderboard_entry(self, question: Question, rank: int, emoji: str) -> None:
        """
        Display a leaderboard entry.
        
        Args:
            question: The Question
            rank: The rank number
            emoji: Emoji indicator (🟢 for easy, 🔴 for hard)
        """
        success_rate = question.get_success_rate()
        attempts = question.get_total_attempts()
        
        print(f"\n{rank}. {emoji} {success_rate:.1f}% success ({attempts} attempts)")
        print(f"   {question.question_text[:70]}{'...' if len(question.question_text) > 70 else ''}")
        print(f"   Topic: {question.topic} | Type: {question.get_type().upper()}")
    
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
        print(f"   [{bar}] {percentage:.1f}%")


def run_statistics_viewer(quiz_manager: QuizManager) -> None:
    """
    Convenience function to run Statistics Viewer.
    
    Args:
        quiz_manager: QuizManager instance
    """
    viewer = StatisticsViewer(quiz_manager)
    viewer.run()