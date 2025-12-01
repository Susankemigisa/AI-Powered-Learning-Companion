"""
Prompt template loader and manager.
"""

import yaml
from pathlib import Path
from typing import Dict, Any
from functools import lru_cache


class PromptManager:
    """Manages prompt templates from YAML configuration."""
    
    def __init__(self, prompts_file: str = "prompts.yaml"):
        """Initialize the PromptManager."""
        self.prompts_file = Path(prompts_file)
        self._prompts = self._load_prompts()
    
    def _load_prompts(self) -> Dict[str, Any]:
        """Load prompts from YAML file."""
        if not self.prompts_file.exists():
            raise FileNotFoundError(
                f"Prompts file not found: {self.prompts_file}\n"
                f"Please create a prompts.yaml file in the project root."
            )
        
        with open(self.prompts_file, 'r', encoding='utf-8') as f:
            prompts = yaml.safe_load(f)
        
        if not prompts:
            raise ValueError("Prompts file is empty or invalid")
        
        return prompts
    
    def get_system_prompt(self, prompt_name: str) -> str:
        """Get a formatted system prompt."""
        system_prompts = self._prompts.get("system_prompts", {})
        
        if prompt_name not in system_prompts:
            raise KeyError(f"System prompt '{prompt_name}' not found")
        
        prompt_data = system_prompts[prompt_name]
        
        # Build system prompt from components
        parts = []
        
        if "role" in prompt_data:
            parts.append(prompt_data["role"])
        
        if "objectives" in prompt_data:
            parts.append("\nObjectives:")
            for obj in prompt_data["objectives"]:
                parts.append(f"- {obj}")
        
        if "constraints" in prompt_data:
            parts.append("\nConstraints:")
            for constraint in prompt_data["constraints"]:
                parts.append(f"- {constraint}")
        
        if "output_format" in prompt_data:
            parts.append("\nOutput Format:")
            for fmt in prompt_data["output_format"]:
                parts.append(f"- {fmt}")
        
        if "safety" in prompt_data:
            parts.append("\nSafety Guidelines:")
            for safety in prompt_data["safety"]:
                parts.append(f"- {safety}")
        
        return "\n".join(parts)
    
    def get_user_prompt(self, prompt_name: str, **kwargs) -> str:
        """Get a formatted user prompt with variables substituted."""
        user_prompts = self._prompts.get("user_prompts", {})
        
        if prompt_name not in user_prompts:
            raise KeyError(f"User prompt '{prompt_name}' not found")
        
        template = user_prompts[prompt_name]
        
        try:
            formatted = template.format(**kwargs)
        except KeyError as e:
            raise ValueError(
                f"Missing required variable for prompt '{prompt_name}': {e}"
            )
        
        return formatted


@lru_cache(maxsize=1)
def get_prompt_manager(prompts_file: str = "prompts.yaml") -> PromptManager:
    """Get or create a PromptManager instance (singleton)."""
    return PromptManager(prompts_file)