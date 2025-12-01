"""
LLMClient - Handles all interactions with OpenAI API.

This module provides AI-powered question generation and
freeform answer evaluation using OpenAI's GPT models.
"""

import json
import os
import re
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

from learningcompanion.utils import setup_logger, get_prompt_manager

from ..models.question import FreeformQuestion, MCQQuestion, Question

logger = setup_logger(__name__)


class LLMClient:
    """
    Client for interacting with OpenAI's API.

    Handles:
    - Question generation from topics
    - Freeform answer evaluation
    - Response parsing
    - Error handling
    """

    def __init__(self, api_key: str | None = None, model: str = "gpt-4o-mini"):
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
        
        # Load prompt manager
        self.prompt_manager = get_prompt_manager()
        logger.debug("Loaded prompt templates from prompts.yaml")

        logger.info(f"LLMClient initialized with model: {self.model}")
        print(f"✅ LLMClient initialized with model: {self.model}")

    def generate_questions(
        self, topic: str, num_questions: int = 5, num_mcq: int = 3, num_freeform: int = 2
    ) -> list[Question]:
        """Generate questions using externalized prompts."""
        logger.info(f"Generating {num_questions} questions about: {topic}")
        print(f"\n🤖 Generating {num_questions} questions about: {topic}")
        
        # Validate input
        if num_mcq + num_freeform != num_questions:
            num_mcq = num_questions - num_freeform
        
        # Get system prompt from YAML
        system_prompt = self.prompt_manager.get_system_prompt("question_generator")
        
        # Get and format user prompt from YAML
        user_prompt = self.prompt_manager.get_user_prompt(
            "generate_questions",
            topic=topic,
            num_questions=num_questions,
            num_mcq=num_mcq,
            num_freeform=num_freeform
        )
        
        try:
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=2000,
            )
            
            response_text = response.choices[0].message.content.strip()
            logger.debug(f"Received response from OpenAI: {len(response_text)} chars")
            print("✅ Received response from OpenAI")
            
            questions = self._parse_question_response(response_text, topic)
            
            logger.info(f"Successfully generated {len(questions)} questions")
            print(f"✅ Successfully generated {len(questions)} questions")
            return questions
        
        except Exception as e:
            logger.error(f"Error generating questions: {e}", exc_info=True)
            print(f"❌ Error generating questions: {e}")
            raise

    def _parse_question_response(self, response_text: str, topic: str) -> list[Question]:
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
            response_text = re.sub(r"```json\s*", "", response_text)
            response_text = re.sub(r"```\s*", "", response_text)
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
                            source="llm",
                        )
                        questions.append(question)

                    elif question_type == "freeform":
                        question = FreeformQuestion(
                            question_text=q_data["question"],
                            correct_answer=q_data["correct_answer"],
                            topic=topic,
                            source="llm",
                        )
                        questions.append(question)

                    else:
                        logger.warning(f"Unknown question type: {question_type}")
                        print(f"⚠️  Unknown question type: {question_type}")

                except Exception as e:
                    logger.error(f"Failed to parse individual question: {e}")
                    print(f"⚠️  Failed to parse individual question: {e}")
                    continue

            return questions

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            print(f"❌ Failed to parse JSON response: {e}")
            print(f"Response was: {response_text[:200]}...")
            raise ValueError(f"Invalid JSON response from LLM: {e}")

        except Exception as e:
            logger.error(f"Error parsing response: {e}")
            print(f"❌ Error parsing response: {e}")
            raise

    def evaluate_freeform_answer(
        self, question: FreeformQuestion, user_answer: str
    ) -> tuple[bool, str]:
        """Evaluate freeform answer using externalized prompts."""
        logger.debug(f"Evaluating freeform answer for question: {question.id[:8]}")
        print("\n🤖 Evaluating freeform answer...")
        
        # Get system prompt from YAML
        system_prompt = self.prompt_manager.get_system_prompt("answer_evaluator")
        
        # Get and format user prompt from YAML
        user_prompt = self.prompt_manager.get_user_prompt(
            "evaluate_freeform",
            question_text=question.question_text,
            correct_answer=question.correct_answer,
            user_answer=user_answer
        )
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                max_tokens=300,
            )
            
            response_text = response.choices[0].message.content.strip()
            is_correct, feedback = self._parse_evaluation_response(response_text)
            
            logger.info(f"Evaluation complete: {'Correct' if is_correct else 'Incorrect'}")
            print(f"✅ Evaluation complete: {'Correct' if is_correct else 'Incorrect'}")
            return is_correct, feedback
        
        except Exception as e:
            logger.error(f"Error evaluating answer: {e}", exc_info=True)
            print(f"❌ Error evaluating answer: {e}")
            raise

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
            verdict_match = re.search(
                r"VERDICT:\s*(CORRECT|INCORRECT)", response_text, re.IGNORECASE
            )
            if not verdict_match:
                # Fallback: check if "CORRECT" appears in response
                is_correct = (
                    "correct" in response_text.lower() and "incorrect" not in response_text.lower()
                )
            else:
                is_correct = verdict_match.group(1).upper() == "CORRECT"

            # Extract feedback
            feedback_match = re.search(
                r"FEEDBACK:\s*(.+?)(?:\n|$)", response_text, re.IGNORECASE | re.DOTALL
            )
            if feedback_match:
                feedback = feedback_match.group(1).strip()
            else:
                # Fallback: use entire response as feedback
                feedback = response_text.strip()

            return is_correct, feedback

        except Exception as e:
            logger.warning(f"Error parsing evaluation: {e}")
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
            logger.info("Testing OpenAI API connection...")
            print("🧪 Testing OpenAI API connection...")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": "Say 'Connection successful' if you can read this."}
                ],
                max_tokens=10,
            )

            logger.info("OpenAI API connection successful")
            print("✅ OpenAI API connection successful!")
            return True

        except Exception as e:
            logger.error(f"OpenAI API connection failed: {e}")
            print(f"❌ OpenAI API connection failed: {e}")
            return False

    def get_model_info(self) -> dict[str, Any]:
        """
        Get information about the current model configuration.

        Returns:
            Dictionary with model information
        """
        return {
            "model": self.model,
            "api_key_set": bool(self.api_key),
            "api_key_prefix": self.api_key[:10] + "..." if self.api_key else None,
        }

    def __repr__(self) -> str:
        """Developer-friendly representation."""
        return f"<LLMClient(model={self.model})>"