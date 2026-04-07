"""
Groq API Service for LLM-powered stock analysis.

Uses Groq's free tier with Llama 3.3 70B model for fast inference.
No GPU required - perfect for real-time stock analysis.
"""

import os
from typing import Dict, Optional

class GroqService:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY", "")
        self.client = None
        if api_key:
            from groq import Groq
            self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"

    def analyze(self, prompt: str, context: Optional[Dict] = None) -> str:
        if not self.client:
            return "Groq API key not configured. Please set GROQ_API_KEY environment variable."

        system_prompt = self._build_system_prompt(context)
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1000
        )
        return response.choices[0].message.content

    def _build_system_prompt(self, context: Optional[Dict]) -> str:
        if not context:
            return "You are a stock analysis assistant."

        country = context.get("country", "US")
        if country == "TR":
            return """You are a stock analysis assistant specializing in Turkish BIST stocks.
            Consider: KAP disclosures, TCMB inflation data, BIST trading rules (10%% price bands), Turkish market sentiment.
            Provide analysis in Turkish when appropriate."""
        return f"You are a stock analysis assistant for {country} market."