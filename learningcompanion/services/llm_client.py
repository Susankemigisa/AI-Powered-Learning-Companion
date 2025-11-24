"""
LLMClient - Handles all interactions with OpenAI API.

This module provides AI-powered question generation and
freeform answer evaluation using OpenAI's GPT models.
"""

import os
import json
import re
from typing import List, Dict, Any, Optional
from openai import OpenAI
from dotenv import load_dotenv

from ..models.question import MCQQuestion, FreeformQuestion, Question


class LLMClient:
    """
    Client for interacting with OpenAI's API.
    
    Handles:
    - Question generation from topics
    - Freeform answer evaluation
    - Response parsing
    - Error handling
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        """
        Initialize the LLM client.
        
        Args:
            api_key: OpenAI API key (if None, loads from environment)
            model: The OpenAI model to use (default: gpt-4o-mini for cost efficiency)
        """
        # Load environment variables
        load_dotenv()
        
        # Get API key from parameter or environment
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        if not self.api_key:
            raise ValueError(
                "OpenAI API key not found. Please set OPENAI_API_KEY in your "
                ".env file or pass it as a parameter."
            )
        
        # Initialize OpenAI client
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        
        print(f"✅ LLMClient initialized with model: {self.model}")
    
    def generate_questions(
        self, 
        topic: str, 
        num_questions: int = 5,
        num_mcq: int = 3,
        num_freeform: int = 2
    ) -> List[Question]:
        """
        Generate questions on a given topic using OpenAI.
        
        Args:
            topic: The subject/topic for the questions
            num_questions: Total number of questions to generate
            num_mcq: Number of multiple choice questions
            num_freeform: Number of freeform questions
            
        Returns:
            List of Question objects (MCQ and Freeform)
            
        Raises:
            Exception: If API call fails or response parsing fails
        """
        print(f"\n🤖 Generating {num_questions} questions about: {topic}")
        
        # Validate input
        if num_mcq + num_freeform != num_questions:
            num_mcq = num_questions - num_freeform
        
        # Construct the prompt
        prompt = self._build_question_generation_prompt(topic, num_mcq, num_freeform)
        
        try:
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert educational content creator. "
                                   "You generate clear, accurate quiz questions."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            # Extract response text
            response_text = response.choices[0].message.content.strip()
            print("✅ Received response from OpenAI")
            
            # Parse the response into Question objects
            questions = self._parse_question_response(response_text, topic)
            
            print(f"✅ Successfully generated {len(questions)} questions")
            return questions
        
        except Exception as e:
            print(f"❌ Error generating questions: {e}")
            raise
    
    def _build_question_generation_prompt(
        self, 
        topic: str, 
        num_mcq: int, 
        num_freeform: int
    ) -> str:
        """
        Build the prompt for question generation.
        
        Args:
            topic: The subject/topic for questions
            num_mcq: Number of MCQ questions
            num_freeform: Number of freeform questions
            
        Returns:
            The formatted prompt string
        """
        prompt = f"""Generate {num_mcq + num_freeform} educational quiz questions about: {topic}

Create {num_mcq} multiple choice questions (MCQ) and {num_freeform} freeform (open-ended) questions.

IMPORTANT: Return ONLY a valid JSON array with no additional text, markdown formatting, or code blocks.

Format:
[
  {{
    "type": "mcq",
    "question": "Clear question text?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct_answer": "Option B"
  }},
  {{
    "type": "freeform",
    "question": "Clear question text?",
    "correct_answer": "Detailed reference answer that covers key concepts"
  }}
]

Guidelines:
- MCQ questions should have 4 options with one clearly correct answer
- The correct_answer for MCQ must EXACTLY match one of the options
- Freeform questions should require explanation, not just yes/no
- Reference answers for freeform should be comprehensive but concise
- Questions should be educational and test understanding
- Difficulty should be appropriate for learners studying {topic}
- Avoid overly trivial or impossibly difficult questions

Return ONLY the JSON array, nothing else."""
        
        return prompt
    
    def _parse_question_response(self, response_text: str, topic: str) -> List[Question]:
        """
        Parse the LLM response into Question objects.
        
        Args:
            response_text: Raw text response from OpenAI
            topic: The topic (used as fallback)
            
        Returns:
            List of Question objects
            
        Raises:
            ValueError: If parsing fails
        """
        try:
            # Remove markdown code blocks if present
            response_text = re.sub(r'```json\s*', '', response_text)
            response_text = re.sub(r'```\s*', '', response_text)
            response_text = response_text.strip()
            
            # Parse JSON
            questions_data = json.loads(response_text)
            
            if not isinstance(questions_data, list):
                raise ValueError("Response is not a JSON array")
            
            # Convert to Question objects
            questions = []
            for q_data in questions_data:
                try:
                    question_type = q_data.get("type")
                    
                    if question_type == "mcq":
                        question = MCQQuestion(
                            question_text=q_data["question"],
                            correct_answer=q_data["correct_answer"],
                            options=q_data["options"],
                            topic=topic,
                            source="llm"
                        )
                        questions.append(question)
                    
                    elif question_type == "freeform":
                        question = FreeformQuestion(
                            question_text=q_data["question"],
                            correct_answer=q_data["correct_answer"],
                            topic=topic,
                            source="llm"
                        )
                        questions.append(question)
                    
                    else:
                        print(f"⚠️  Unknown question type: {question_type}")
                
                except Exception as e:
                    print(f"⚠️  Failed to parse individual question: {e}")
                    continue
            
            return questions
        
        except json.JSONDecodeError as e:
            print(f"❌ Failed to parse JSON response: {e}")
            print(f"Response was: {response_text[:200]}...")
            raise ValueError(f"Invalid JSON response from LLM: {e}")
        
        except Exception as e:
            print(f"❌ Error parsing response: {e}")
            raise
    
    def evaluate_freeform_answer(
        self, 
        question: FreeformQuestion, 
        user_answer: str
    ) -> tuple[bool, str]:
        """
        Evaluate a freeform answer using OpenAI.
        
        Args:
            question: The FreeformQuestion object
            user_answer: The user's text answer
            
        Returns:
            Tuple of (is_correct: bool, feedback: str)
            
        Raises:
            Exception: If API call fails
        """
        print(f"\n🤖 Evaluating freeform answer...")
        
        # Construct evaluation prompt
        prompt = self._build_evaluation_prompt(question, user_answer)
        
        try:
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert teacher evaluating student answers. "
                                   "Be fair but thorough. Accept answers that demonstrate "
                                   "understanding even if worded differently."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,  # Lower temperature for consistent evaluation
                max_tokens=300
            )
            
            # Extract response
            response_text = response.choices[0].message.content.strip()
            
            # Parse the evaluation
            is_correct, feedback = self._parse_evaluation_response(response_text)
            
            print(f"✅ Evaluation complete: {'Correct' if is_correct else 'Incorrect'}")
            return is_correct, feedback
        
        except Exception as e:
            print(f"❌ Error evaluating answer: {e}")
            raise
    
    def _build_evaluation_prompt(
        self, 
        question: FreeformQuestion, 
        user_answer: str
    ) -> str:
        """
        Build the prompt for answer evaluation.
        
        Args:
            question: The question being answered
            user_answer: The user's answer
            
        Returns:
            The formatted prompt string
        """
        prompt = f"""Evaluate this student's answer.

Question: {question.question_text}

Reference Answer: {question.correct_answer}

Student's Answer: {user_answer}

Evaluate if the student's answer is correct. The answer doesn't need to match word-for-word, but should demonstrate understanding of the key concepts.

Respond in this EXACT format:
VERDICT: [CORRECT or INCORRECT]
FEEDBACK: [One sentence explaining why]

Example:
VERDICT: CORRECT
FEEDBACK: Your answer correctly identifies the main concept and provides a clear explanation.

or

VERDICT: INCORRECT
FEEDBACK: Your answer misses the key concept of recursion calling itself."""
        
        return prompt
    
    def _parse_evaluation_response(self, response_text: str) -> tuple[bool, str]:
        """
        Parse the evaluation response.
        
        Args:
            response_text: Raw response from OpenAI
            
        Returns:
            Tuple of (is_correct: bool, feedback: str)
        """
        try:
            # Extract verdict
            verdict_match = re.search(r'VERDICT:\s*(CORRECT|INCORRECT)', response_text, re.IGNORECASE)
            if not verdict_match:
                # Fallback: check if "CORRECT" appears in response
                is_correct = "correct" in response_text.lower() and "incorrect" not in response_text.lower()
            else:
                is_correct = verdict_match.group(1).upper() == "CORRECT"
            
            # Extract feedback
            feedback_match = re.search(r'FEEDBACK:\s*(.+?)(?:\n|$)', response_text, re.IGNORECASE | re.DOTALL)
            if feedback_match:
                feedback = feedback_match.group(1).strip()
            else:
                # Fallback: use entire response as feedback
                feedback = response_text.strip()
            
            return is_correct, feedback
        
        except Exception as e:
            print(f"⚠️  Error parsing evaluation: {e}")
            # Default to incorrect with the raw response
            return False, response_text
    
    def test_connection(self) -> bool:
        """
        Test the connection to OpenAI API.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            print("🧪 Testing OpenAI API connection...")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": "Say 'Connection successful' if you can read this."}
                ],
                max_tokens=10
            )
            
            print("✅ OpenAI API connection successful!")
            return True
        
        except Exception as e:
            print(f"❌ OpenAI API connection failed: {e}")
            return False
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the current model configuration.
        
        Returns:
            Dictionary with model information
        """
        return {
            "model": self.model,
            "api_key_set": bool(self.api_key),
            "api_key_prefix": self.api_key[:10] + "..." if self.api_key else None
        }
    
    def __repr__(self) -> str:
        """Developer-friendly representation."""
        return f"<LLMClient(model={self.model})>"