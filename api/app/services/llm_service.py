from abc import ABC, abstractmethod
import asyncio
import logging
from typing import Optional
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold
import os

logger = logging.getLogger(__name__)

class LLMService(ABC):
    """Abstract base class for LLM service implementations"""
    
    @abstractmethod
    async def generate_content(self, prompt: str) -> str:
        """Generate content from the given prompt"""
        pass
    
    @abstractmethod
    def is_configured(self) -> bool:
        """Check if the LLM service is properly configured"""
        pass

class GeminiLLMService(LLMService):
    """Google Gemini LLM service implementation with enhanced retry logic for free tier"""

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model_name = "gemini-2.5-flash"
        self.max_retries = 5  # Increased for free tier reliability
        self.retry_delay = 2  # Longer initial delay for API recovery
        
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.model_name)
        else:
            self.model = None
            logger.warning("GEMINI_API_KEY not found in environment variables")
    
    def is_configured(self) -> bool:
        """Check if Gemini API is properly configured"""
        return self.api_key is not None and self.model is not None
    
    async def generate_content(self, prompt: str) -> str:
        """Generate content using Google Gemini API with retry logic"""
        if not self.is_configured():
            raise ValueError("Gemini API is not properly configured. Please set GEMINI_API_KEY environment variable.")
        
        for attempt in range(self.max_retries):
            try:
                # Configure safety settings to be less restrictive for professional content
                safety_settings = {
                    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                }
                
                response = self.model.generate_content(
                    prompt,
                    safety_settings=safety_settings,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.7,
                        top_p=0.8,
                        top_k=40,
                        max_output_tokens=4000,
                    )
                )
                
                # Use the simple text accessor - it should contain the full response
                if hasattr(response, 'text') and response.text:
                    return response.text.strip()
                else:
                    raise ValueError("Empty response from Gemini API")
                    
            except Exception as e:
                error_str = str(e).lower()
                is_rate_limit = any(code in error_str for code in ['503', '504', 'overloaded', 'timeout'])

                logger.warning(f"Attempt {attempt + 1} failed: {str(e)} (rate_limit: {is_rate_limit})")

                if attempt == self.max_retries - 1:
                    logger.error(f"All {self.max_retries} attempts failed for Gemini API call")
                    if is_rate_limit:
                        raise Exception(f"Gemini API is overloaded (free tier limits). Please try again in a few minutes or upgrade to paid tier. Error: {str(e)}")
                    else:
                        raise Exception(f"Failed to generate content after {self.max_retries} attempts: {str(e)}")

                # Enhanced exponential backoff with jitter for rate limiting
                if is_rate_limit:
                    # Longer delays for rate limit errors (free tier recovery)
                    delay = self.retry_delay * (3 ** attempt) + (attempt * 2)  # More aggressive backoff
                    logger.info(f"Rate limit detected, waiting {delay}s before retry {attempt + 2}")
                else:
                    # Standard exponential backoff for other errors
                    delay = self.retry_delay * (2 ** attempt)

                await asyncio.sleep(delay)
        
        raise Exception("Unexpected error in content generation")

# Factory function for easy service instantiation
def get_llm_service() -> LLMService:
    """Get the configured LLM service instance"""
    return GeminiLLMService()
