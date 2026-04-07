import pytest
import sys
sys.path.insert(0, "backend")
from app.services.groq_service import GroqService

def test_groq_service_analyze():
    service = GroqService()
    # Without API key, should return error message
    result = service.analyze("Test prompt", {"symbol": "THYAO", "country": "TR"})
    assert result is not None
    assert len(result) > 0

def test_build_system_prompt_turkey():
    service = GroqService()
    prompt = service._build_system_prompt({"country": "TR", "symbol": "THYAO"})
    assert "Turkish" in prompt or "turkey" in prompt.lower()