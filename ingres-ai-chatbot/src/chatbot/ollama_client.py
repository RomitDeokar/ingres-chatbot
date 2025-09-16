import requests
import json
from typing import Dict, List, Optional
from config.settings import OLLAMA_BASE_URL, OLLAMA_MODEL

class OllamaClient:
    def __init__(self, base_url: str = OLLAMA_BASE_URL, model: str = OLLAMA_MODEL):
        self.base_url = base_url
        self.model = model
        self.session = requests.Session()
    
    def is_available(self) -> bool:
        """Check if Ollama service is available"""
        try:
            response = self.session.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def generate_response(self, prompt: str, context: Optional[str] = None) -> str:
        """Generate response using Ollama"""
        if not self.is_available():
            return "I'm sorry, but the AI service is currently unavailable. Please try again later."

        try:
            # Enhance prompt with groundwater context
            enhanced_prompt = self._enhance_prompt(prompt, context)

            payload = {
                "model": self.model,
                "prompt": enhanced_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "max_tokens": 400,
                    "num_predict": 400
                }
            }

            response = self.session.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                raw_response = result.get('response', 'I apologize, but I could not generate a proper response.')
                # Remove 'thinking...' and similar phrases from the response
                cleaned_response = raw_response.replace('thinking...', '').replace('Thinking...', '').replace('THINKING...', '').strip()
                return cleaned_response
            else:
                return "I encountered an error while processing your request. Please try again."

        except requests.exceptions.Timeout:
            return "The request timed out. Please try again with a simpler query."
        except Exception as e:
            return f"An error occurred: {str(e)}"
    
    def _enhance_prompt(self, user_prompt: str, context: Optional[str] = None) -> str:
        """Enhance user prompt with groundwater domain context"""
        system_context = """You are INGRES AI, a groundwater expert for India. Help users understand:

- Groundwater recharge & extraction rates
- Categories: Safe (<70%), Semi-Critical (70-90%), Critical (90-100%), Over-Exploited (>100%)
- State/district/block level data
- Historical trends and assessments

Key terms:
- Stage of Extraction: % of extractable resource being used
- Annual Recharge: Groundwater recharged yearly (mm)
- Extractable Resource: Sustainable extraction amount (MCM)

Provide clear, helpful responses. If missing data, guide users to access it via INGRES."""

        if context:
            enhanced_prompt = f"{system_context}\n\nData:\n{context}\n\nQ: {user_prompt}\nA:"
        else:
            enhanced_prompt = f"{system_context}\n\nQ: {user_prompt}\nA:"
        
        return enhanced_prompt
    
    def get_available_models(self) -> List[str]:
        """Get list of available models"""
        try:
            response = self.session.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                data = response.json()
                return [model['name'] for model in data.get('models', [])]
            return []
        except:
            return []

# Fallback responses when Ollama is not available
FALLBACK_RESPONSES = {
    'greeting': "Hello! I'm INGRES AI, your virtual assistant for groundwater resource information. How can I help you today?",
    'status': "I can help you check groundwater status for any state, district, or block in India. Please specify the location you're interested in.",
    'data': "I can provide historical groundwater data, assessment results, and trend analysis. What specific information are you looking for?",
    'categories': "Groundwater assessment units are categorized as: Safe (<70% extraction), Semi-Critical (70-90%), Critical (90-100%), and Over-Exploited (>100%). Which category would you like to know more about?",
    'help': "I can help you with: groundwater status queries, historical data analysis, trend visualization, export reports, and multilingual support. What would you like to explore?",
    'default': "I'm here to help you with groundwater resource information. Could you please rephrase your question or ask about a specific location or data type?"
}

def get_fallback_response(query: str) -> str:
    """Get fallback response when Ollama is not available"""
    query_lower = query.lower()
    
    if any(word in query_lower for word in ['hello', 'hi', 'hey', 'greet']):
        return FALLBACK_RESPONSES['greeting']
    elif any(word in query_lower for word in ['status', 'condition', 'state']):
        return FALLBACK_RESPONSES['status']
    elif any(word in query_lower for word in ['data', 'information', 'historical']):
        return FALLBACK_RESPONSES['data']
    elif any(word in query_lower for word in ['category', 'categories', 'classification']):
        return FALLBACK_RESPONSES['categories']
    elif any(word in query_lower for word in ['help', 'assist', 'support']):
        return FALLBACK_RESPONSES['help']
    else:
        return FALLBACK_RESPONSES['default']
