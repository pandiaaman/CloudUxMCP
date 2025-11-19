"""
Test script to verify OpenAI API key is loaded correctly
"""
from config import get_settings

settings = get_settings()
print(f"OpenAI API Key loaded: {settings.openai_api_key[:20]}..." if settings.openai_api_key else "No API key found")
print(f"Key length: {len(settings.openai_api_key)}" if settings.openai_api_key else "N/A")
print(f"Key starts with 'sk-': {settings.openai_api_key.startswith('sk-') if settings.openai_api_key else False}")
