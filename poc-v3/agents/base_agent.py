"""
Base Agent Class
Provides common LLM interaction functionality for all agents.
"""

import os
import json
from typing import Dict, Any, Optional
from anthropic import Anthropic


class BaseAgent:
    """
    Base class for all LLM-powered agents.
    Handles API communication, response parsing, and error handling.
    """

    def __init__(self, model: str = "claude-sonnet-4-20250514"):
        """
        Initialize the base agent.

        Args:
            model: Claude model to use for this agent
        """
        self.model = model
        self.client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
        self.agent_name = self.__class__.__name__

    def call_llm(
        self,
        system_prompt: str,
        user_message: str,
        temperature: float = 1.0,
        max_tokens: int = 4096
    ) -> str:
        """
        Make an API call to Claude.

        Args:
            system_prompt: System instructions for the agent
            user_message: User message/task for the agent
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response

        Returns:
            Text response from Claude
        """
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_message}
                ]
            )

            # Extract text from response
            response_text = message.content[0].text
            return response_text

        except Exception as e:
            raise RuntimeError(f"{self.agent_name} API call failed: {str(e)}")

    def call_llm_json(
        self,
        system_prompt: str,
        user_message: str,
        temperature: float = 1.0,
        max_tokens: int = 4096
    ) -> Dict[str, Any]:
        """
        Make an API call expecting JSON response.

        Args:
            system_prompt: System instructions for the agent
            user_message: User message/task for the agent
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response

        Returns:
            Parsed JSON response as dictionary
        """
        response_text = self.call_llm(system_prompt, user_message, temperature, max_tokens)

        # Try to extract JSON from markdown code blocks if present
        if "```json" in response_text:
            start = response_text.find("```json") + 7
            end = response_text.find("```", start)
            json_text = response_text[start:end].strip()
        elif "```" in response_text:
            start = response_text.find("```") + 3
            end = response_text.find("```", start)
            json_text = response_text[start:end].strip()
        else:
            json_text = response_text.strip()

        try:
            return json.loads(json_text)
        except json.JSONDecodeError as e:
            raise ValueError(f"{self.agent_name} returned invalid JSON: {str(e)}\nResponse: {response_text[:500]}")

    def log(self, message: str, level: str = "INFO"):
        """
        Log a message with agent name prefix.

        Args:
            message: Message to log
            level: Log level (INFO, WARNING, ERROR)
        """
        print(f"[{level}] {self.agent_name}: {message}")
