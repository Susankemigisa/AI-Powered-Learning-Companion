"""
QuizManager - Manages question database and statistics.

This module handles all persistence operations for questions,
including loading from and saving to JSON files.
"""

import json
import os
from pathlib import Path
from typing import List, Optional, Dict, Any

from .question import Question, create_question_from_dict


class QuizManager:
    """
    Manages the question database.
    
    Responsible for:
    - Loading questions from JSON file
    - Saving questions to JSON file
    - Adding new questions
    - Enabling/disabling questions
    - Retrieving active questions
    - Updating question statistics
    """
    
    def __init__(self, data_file: str = "data/questions.json"):
        """
        Initialize the QuizManager.
        
        Args:
            data_file: Path to the JSON file storing questions
        """
        self.data_file = data_file
        self.questions: List[Question] = []
        
        # Ensure data directory exists
        self._ensure_data_directory()
        
        # Load existing questions if file exists
        if os.path.exists(self.data_file):
            self.load_questions()
    
    def _ensure_data_directory(self) -> None:
        """Create the data directory if it doesn't exist."""
        data_dir = os.path.dirname(self.data_file)
        if data_dir and not os.path.exists(data_dir):
            os.makedirs(data_dir)
            print(f"✅ Created data directory: {data_dir}")
    
    def load_questions(self) -> None:
        """
        Load questions from the JSON file.
        
        Reads the questions.json file and converts each question
        dictionary into a Question object (MCQ or Freeform).
        
        Raises:
            FileNotFoundError: If the data file doesn't exist
            json.JSONDecodeError: If the file contains invalid JSON
        """
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Convert dictionaries to Question objects
            self.questions = []
            for question_data in data.get("questions", []):
                try:
                    question = create_question_from_dict(question_data)
                    self.questions.append(question)
                except Exception as e:
                    print(f"⚠️  Warning: Failed to load question {question_data.get('id', 'unknown')}: {e}")
            
            print(f"✅ Loaded {len(self.questions)} questions from {self.data_file}")
        
        except FileNotFoundError:
            print(f"ℹ️  No existing questions file found at {self.data_file}")
            self.questions = []
        
        except json.JSONDecodeError as e:
            print(f"❌ Error: Invalid JSON in {self.data_file}: {e}")
            raise
    
    def save_questions(self) -> None:
        """
        Save all questions to the JSON file.
        
        Converts all Question objects to dictionaries and writes
        them to questions.json in a formatted way.
        
        Raises:
            IOError: If the file cannot be written
        """
        try:
            # Convert Question objects to dictionaries
            questions_data = {
                "questions": [q.to_dict() for q in self.questions]
            }
            
            # Write to file with nice formatting
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(questions_data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Saved {len(self.questions)} questions to {self.data_file}")
        
        except IOError as e:
            print(f"❌ Error: Failed to save questions: {e}")
            raise
    
    def add_question(self, question: Question) -> None:
        """
        Add a new question to the database.
        
        Args:
            question: The Question object to add
        """
        self.questions.append(question)
        print(f"✅ Added question: {question.id}")
    
    def add_questions(self, questions: List[Question]) -> None:
        """
        Add multiple questions to the database.
        
        Args:
            questions: List of Question objects to add
        """
        for question in questions:
            self.questions.append(question)
        print(f"✅ Added {len(questions)} questions")
    
    def get_question_by_id(self, question_id: str) -> Optional[Question]:
        """
        Find a question by its ID.
        
        Args:
            question_id: The unique ID of the question
            
        Returns:
            The Question object if found, None otherwise
        """
        for question in self.questions:
            if question.id == question_id:
                return question
        return None
    
    def get_all_questions(self) -> List[Question]:
        """
        Get all questions (enabled and disabled).
        
        Returns:
            List of all Question objects
        """
        return self.questions
    
    def get_active_questions(self) -> List[Question]:
        """
        Get only enabled questions.
        
        Returns:
            List of enabled Question objects
        """
        return [q for q in self.questions if q.enabled]
    
    def get_questions_by_topic(self, topic: str) -> List[Question]:
        """
        Get all questions for a specific topic.
        
        Args:
            topic: The topic to filter by
            
        Returns:
            List of Question objects matching the topic
        """
        return [q for q in self.questions if q.topic.lower() == topic.lower()]
    
    def get_questions_by_type(self, question_type: str) -> List[Question]:
        """
        Get all questions of a specific type.
        
        Args:
            question_type: "mcq" or "freeform"
            
        Returns:
            List of Question objects of the specified type
        """
        return [q for q in self.questions if q.get_type() == question_type]
    
    def enable_question(self, question_id: str) -> bool:
        """
        Enable a question by its ID.
        
        Args:
            question_id: The unique ID of the question to enable
            
        Returns:
            True if question was found and enabled, False otherwise
        """
        question = self.get_question_by_id(question_id)
        if question:
            question.enabled = True
            print(f"✅ Enabled question: {question_id}")
            return True
        else:
            print(f"❌ Question not found: {question_id}")
            return False
    
    def disable_question(self, question_id: str) -> bool:
        """
        Disable a question by its ID.
        
        Args:
            question_id: The unique ID of the question to disable
            
        Returns:
            True if question was found and disabled, False otherwise
        """
        question = self.get_question_by_id(question_id)
        if question:
            question.enabled = False
            print(f"✅ Disabled question: {question_id}")
            return True
        else:
            print(f"❌ Question not found: {question_id}")
            return False
    
    def delete_question(self, question_id: str) -> bool:
        """
        Permanently delete a question by its ID.
        
        Args:
            question_id: The unique ID of the question to delete
            
        Returns:
            True if question was found and deleted, False otherwise
        """
        question = self.get_question_by_id(question_id)
        if question:
            self.questions.remove(question)
            print(f"✅ Deleted question: {question_id}")
            return True
        else:
            print(f"❌ Question not found: {question_id}")
            return False
    
    def update_question_statistics(
        self, 
        question_id: str, 
        correct: bool, 
        mode: str = "practice"
    ) -> bool:
        """
        Update statistics for a question after it's been answered.
        
        Args:
            question_id: The unique ID of the question
            correct: Whether the answer was correct
            mode: "practice" or "test"
            
        Returns:
            True if question was found and updated, False otherwise
        """
        question = self.get_question_by_id(question_id)
        if question:
            question.update_statistics(correct, mode)
            return True
        else:
            print(f"❌ Question not found: {question_id}")
            return False
    
    def get_statistics_summary(self) -> Dict[str, Any]:
        """
        Get summary statistics for all questions.
        
        Returns:
            Dictionary containing summary statistics
        """
        total = len(self.questions)
        enabled = len(self.get_active_questions())
        disabled = total - enabled
        
        mcq_count = len(self.get_questions_by_type("mcq"))
        freeform_count = len(self.get_questions_by_type("freeform"))
        
        # Calculate total attempts and success rate
        total_attempts = sum(q.get_total_attempts() for q in self.questions)
        total_correct = sum(q.times_correct for q in self.questions)
        
        overall_success_rate = 0.0
        if total_attempts > 0:
            overall_success_rate = (total_correct / total_attempts) * 100
        
        # Get unique topics
        topics = set(q.topic for q in self.questions)
        
        return {
            "total_questions": total,
            "enabled_questions": enabled,
            "disabled_questions": disabled,
            "mcq_questions": mcq_count,
            "freeform_questions": freeform_count,
            "total_attempts": total_attempts,
            "total_correct": total_correct,
            "overall_success_rate": overall_success_rate,
            "unique_topics": len(topics),
            "topics": sorted(list(topics))
        }
    
    def clear_all_questions(self) -> None:
        """
        Remove all questions from the database.
        
        WARNING: This operation cannot be undone!
        """
        count = len(self.questions)
        self.questions = []
        print(f"⚠️  Cleared all {count} questions from database")
    
    def get_question_count(self) -> int:
        """
        Get the total number of questions.
        
        Returns:
            Total number of questions (enabled and disabled)
        """
        return len(self.questions)
    
    def get_active_question_count(self) -> int:
        """
        Get the number of enabled questions.
        
        Returns:
            Number of enabled questions
        """
        return len(self.get_active_questions())
    
    def __len__(self) -> int:
        """Allow len(quiz_manager) to get question count."""
        return len(self.questions)
    
    def __repr__(self) -> str:
        """Developer-friendly representation."""
        return f"<QuizManager(questions={len(self.questions)}, active={self.get_active_question_count()})>"