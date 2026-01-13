from typing import List, Dict
from config.settings import settings
import openai
import anthropic
import google.generativeai as genai

class LLMService:
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self._initialize_client()
    
    def _initialize_client(self):
        if self.provider == "openai":
            openai.api_key = settings.OPENAI_API_KEY
        elif self.provider == "anthropic":
            self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        elif self.provider == "gemini":
            genai.configure(api_key=settings.GEMINI_API_KEY)
    
    async def generate_response(self, messages: List[Dict[str, str]]) -> str:
        """Generate response from LLM based on conversation history"""
        try:
            if self.provider == "openai":
                return await self._openai_generate(messages)
            elif self.provider == "anthropic":
                return await self._anthropic_generate(messages)
            elif self.provider == "gemini":
                return await self._gemini_generate(messages)
            else:
                raise ValueError(f"Unsupported LLM provider: {self.provider}")
        except Exception as e:
            raise Exception(f"LLM generation error: {str(e)}")
    
    async def _openai_generate(self, messages: List[Dict[str, str]]) -> str:
        response = await openai.ChatCompletion.acreate(
            model=settings.OPENAI_MODEL,
            messages=messages,
            temperature=0.7
        )
        return response.choices[0].message.content
    
    async def _anthropic_generate(self, messages: List[Dict[str, str]]) -> str:
        # Convert messages format for Anthropic
        system_msg = next((m["content"] for m in messages if m["role"] == "system"), None)
        user_messages = [m for m in messages if m["role"] != "system"]
        
        response = self.client.messages.create(
            model=settings.ANTHROPIC_MODEL,
            max_tokens=1024,
            system=system_msg,
            messages=user_messages
        )
        return response.content[0].text
    
    async def _gemini_generate(self, messages: List[Dict[str, str]]) -> str:
        model = genai.GenerativeModel(settings.GEMINI_MODEL)
        # Convert messages to Gemini format
        prompt = "\n".join([f"{m['role']}: {m['content']}" for m in messages])
        response = await model.generate_content_async(prompt)
        return response.text
