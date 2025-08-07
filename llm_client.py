import openai
import requests
import json
from typing import List, Dict, Optional
from config import (
    LLM_PROVIDER, OPENAI_API_KEY, HUGGINGFACE_API_KEY, 
    GOOGLE_API_KEY, ANTHROPIC_API_KEY, OLLAMA_BASE_URL, OLLAMA_MODEL
)


class LLMClient:
    """Unified LLM client supporting multiple providers."""
    
    def __init__(self):
        self.provider = LLM_PROVIDER
        self._setup_client()
    
    def _setup_client(self):
        """Setup the appropriate client based on provider."""
        if self.provider == 'openai':
            if not OPENAI_API_KEY:
                raise ValueError("OpenAI API key not found. Please set OPENAI_API_KEY in your environment.")
            self.client = openai.OpenAI(api_key=OPENAI_API_KEY)
            
        elif self.provider == 'huggingface':
            if not HUGGINGFACE_API_KEY:
                raise ValueError("Hugging Face API key not found. Please set HUGGINGFACE_API_KEY in your environment.")
            self.api_key = HUGGINGFACE_API_KEY
            self.base_url = "https://api-inference.huggingface.co/models"
            
        elif self.provider == 'google':
            if not GOOGLE_API_KEY:
                raise ValueError("Google API key not found. Please set GOOGLE_API_KEY in your environment.")
            self.api_key = GOOGLE_API_KEY
            self.base_url = "https://generativelanguage.googleapis.com/v1/models"
            
        elif self.provider == 'anthropic':
            if not ANTHROPIC_API_KEY:
                raise ValueError("Anthropic API key not found. Please set ANTHROPIC_API_KEY in your environment.")
            self.client = openai.OpenAI(api_key=ANTHROPIC_API_KEY, base_url="https://api.anthropic.com")
            
        elif self.provider == 'ollama':
            self.base_url = OLLAMA_BASE_URL
            self.model = OLLAMA_MODEL
            
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
    
    def chat_completion(self, messages: List[Dict[str, str]], max_tokens: int = 800, temperature: float = 0.7) -> str:
        """Send chat completion request to the selected provider."""
        
        if self.provider == 'openai':
            return self._openai_chat_completion(messages, max_tokens, temperature)
            
        elif self.provider == 'huggingface':
            return self._huggingface_chat_completion(messages, max_tokens, temperature)
            
        elif self.provider == 'google':
            return self._google_chat_completion(messages, max_tokens, temperature)
            
        elif self.provider == 'anthropic':
            return self._anthropic_chat_completion(messages, max_tokens, temperature)
            
        elif self.provider == 'ollama':
            return self._ollama_chat_completion(messages, max_tokens, temperature)
            
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")
    
    def _openai_chat_completion(self, messages: List[Dict[str, str]], max_tokens: int, temperature: float) -> str:
        """OpenAI chat completion."""
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        return response.choices[0].message.content
    
    def _huggingface_chat_completion(self, messages: List[Dict[str, str]], max_tokens: int, temperature: float) -> str:
        """Hugging Face chat completion using a free model."""
        # Use a free model like Microsoft/DialoGPT-medium
        model_url = f"{self.base_url}/microsoft/DialoGPT-medium"
        
        # Convert messages to single prompt
        prompt = self._messages_to_prompt(messages)
        
        headers = {"Authorization": f"Bearer {self.api_key}"}
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": max_tokens,
                "temperature": temperature,
                "do_sample": True
            }
        }
        
        response = requests.post(model_url, headers=headers, json=payload)
        response.raise_for_status()
        
        result = response.json()
        return result[0]["generated_text"]
    
    def _google_chat_completion(self, messages: List[Dict[str, str]], max_tokens: int, temperature: float) -> str:
        """Google Gemini chat completion."""
        # Convert to Google's format
        google_messages = []
        for msg in messages:
            if msg["role"] == "user":
                google_messages.append({"parts": [{"text": msg["content"]}]})
        
        payload = {
            "contents": google_messages,
            "generationConfig": {
                "maxOutputTokens": max_tokens,
                "temperature": temperature
            }
        }
        
        url = f"{self.base_url}/gemini-1.5-flash:generateContent?key={self.api_key}"
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        return result["candidates"][0]["content"]["parts"][0]["text"]
    
    def _anthropic_chat_completion(self, messages: List[Dict[str, str]], max_tokens: int, temperature: float) -> str:
        """Anthropic Claude chat completion."""
        # Convert to Claude format
        claude_messages = []
        for msg in messages:
            if msg["role"] == "system":
                claude_messages.append({"role": "user", "content": f"System: {msg['content']}"})
            else:
                claude_messages.append(msg)
        
        response = self.client.chat.completions.create(
            model="claude-3-haiku-20240307",
            messages=claude_messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        return response.choices[0].message.content
    
    def _ollama_chat_completion(self, messages: List[Dict[str, str]], max_tokens: int, temperature: float) -> str:
        """Ollama local chat completion."""
        # Convert to Ollama format
        ollama_messages = []
        for msg in messages:
            if msg["role"] == "system":
                ollama_messages.append({"role": "user", "content": f"System: {msg['content']}"})
            else:
                ollama_messages.append(msg)
        
        payload = {
            "model": self.model,
            "messages": ollama_messages,
            "stream": False,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature
            }
        }
        
        response = requests.post(f"{self.base_url}/api/chat", json=payload)
        response.raise_for_status()
        
        result = response.json()
        return result["message"]["content"]
    
    def _messages_to_prompt(self, messages: List[Dict[str, str]]) -> str:
        """Convert messages to a single prompt string."""
        prompt = ""
        for msg in messages:
            if msg["role"] == "system":
                prompt += f"System: {msg['content']}\n"
            elif msg["role"] == "user":
                prompt += f"User: {msg['content']}\n"
            elif msg["role"] == "assistant":
                prompt += f"Assistant: {msg['content']}\n"
        return prompt.strip()
    
    def generate_image(self, prompt: str) -> str:
        """Generate image using the selected provider."""
        if self.provider == 'openai':
            return self._openai_generate_image(prompt)
        elif self.provider == 'huggingface':
            return self._huggingface_generate_image(prompt)
        elif self.provider == 'google':
            # For Google, we'll use Hugging Face for images
            if HUGGINGFACE_API_KEY and HUGGINGFACE_API_KEY != "hf_demo":
                return self._huggingface_generate_image(prompt)
            else:
                # Return None to trigger beautiful fallback images
                return None
        else:
            raise ValueError(f"Image generation not supported for provider: {self.provider}")
    
    def _openai_generate_image(self, prompt: str) -> str:
        """Generate image using OpenAI DALL-E."""
        response = self.client.images.generate(
            prompt=prompt,
            n=1,
            size="1024x1024",
            response_format="url"
        )
        return response.data[0].url
    
    def _huggingface_generate_image(self, prompt: str) -> str:
        """Generate image using Hugging Face (free tier)."""
        # Use a more reliable free model
        model_url = "https://api-inference.huggingface.co/models/CompVis/stable-diffusion-v1-4"
        
        headers = {"Authorization": f"Bearer {self.api_key}"}
        payload = {"inputs": prompt}
        
        try:
            response = requests.post(model_url, headers=headers, json=payload)
            response.raise_for_status()
            
            # Return base64 image data
            return response.content
        except Exception as e:
            print(f"Hugging Face image generation failed: {str(e)}")
            # Return None to trigger fallback
            return None
