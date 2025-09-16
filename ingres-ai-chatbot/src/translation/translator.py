from googletrans import Translator
from langdetect import detect
import streamlit as st
from config.settings import SUPPORTED_LANGUAGES
from typing import Optional, Dict

class TranslationService:
    def __init__(self):
        self.translator = Translator()
        self.supported_languages = SUPPORTED_LANGUAGES
        self.cache = {}  # Simple cache for translations
    
    def detect_language(self, text: str) -> str:
        """Detect language of input text"""
        try:
            detected = detect(text)
            return detected if detected in self.supported_languages else 'en'
        except:
            return 'en'  # Default to English
    
    def translate_text(self, text: str, target_lang: str, source_lang: Optional[str] = None) -> str:
        """Translate text to target language"""
        # Create cache key
        cache_key = f"{text}_{target_lang}_{source_lang}"
        
        # Check cache first
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            # Auto-detect source language if not provided
            if source_lang is None:
                source_lang = self.detect_language(text)
            
            # Skip translation if source and target are the same
            if source_lang == target_lang:
                return text
            
            # Perform translation
            result = self.translator.translate(
                text, 
                src=source_lang, 
                dest=target_lang
            )
            
            translated_text = result.text
            
            # Cache the result
            self.cache[cache_key] = translated_text
            
            return translated_text
            
        except Exception as e:
            st.error(f"Translation error: {str(e)}")
            return text  # Return original text if translation fails
    
    def translate_response(self, response: str, user_language: str) -> str:
        """Translate AI response to user's preferred language"""
        if user_language == 'en':
            return response
        
        return self.translate_text(response, user_language, 'en')
    
    def translate_query(self, query: str, target_lang: str = 'en') -> str:
        """Translate user query to English for processing"""
        detected_lang = self.detect_language(query)
        
        if detected_lang == target_lang:
            return query
        
        return self.translate_text(query, target_lang, detected_lang)
    
    def get_language_name(self, lang_code: str) -> str:
        """Get language name from code"""
        return self.supported_languages.get(lang_code, 'English')
    
    def is_supported_language(self, lang_code: str) -> bool:
        """Check if language is supported"""
        return lang_code in self.supported_languages
    
    def get_ui_translations(self, lang_code: str) -> Dict[str, str]:
        """Get UI translations for different languages"""
        translations = {
            'en': {
                'title': 'INGRES AI ChatBot',
                'subtitle': 'Virtual Assistant for Groundwater Resource Estimation',
                'chat_placeholder': 'Ask me about groundwater data...',
                'send_button': 'Send',
                'language_selector': 'Select Language',
                'data_visualization': 'Data Visualization',
                'export_data': 'Export Data',
                'sample_queries': 'Sample Queries',
                'loading': 'Processing your request...',
                'error': 'An error occurred',
                'no_data': 'No data available',
                'welcome_message': 'Welcome to INGRES AI! I can help you with groundwater resource information across India.'
            },
            'hi': {
                'title': 'इंग्रेस एआई चैटबॉट',
                'subtitle': 'भूजल संसाधन अनुमान के लिए वर्चुअल असिस्टेंट',
                'chat_placeholder': 'भूजल डेटा के बारे में पूछें...',
                'send_button': 'भेजें',
                'language_selector': 'भाषा चुनें',
                'data_visualization': 'डेटा विज़ुअलाइज़ेशन',
                'export_data': 'डेटा निर्यात करें',
                'sample_queries': 'नमूना प्रश्न',
                'loading': 'आपका अनुरोध संसाधित किया जा रहा है...',
                'error': 'एक त्रुटि हुई',
                'no_data': 'कोई डेटा उपलब्ध नहीं',
                'welcome_message': 'इंग्रेस एआई में आपका स्वागत है! मैं भारत भर में भूजल संसाधन की जानकारी में आपकी सहायता कर सकता हूं।'
            },
            'ta': {
                'title': 'இன்கிரஸ் AI சாட்போட்',
                'subtitle': 'நிலத்தடி நீர் வள மதிப்பீட்டிற்கான மெய்நிகர் உதவியாளர்',
                'chat_placeholder': 'நிலத்தடி நீர் தரவு பற்றி கேளுங்கள்...',
                'send_button': 'அனுப்பு',
                'language_selector': 'மொழியைத் தேர்ந்தெடுக்கவும்',
                'data_visualization': 'தரவு காட்சிப்படுத்தல்',
                'export_data': 'தரவு ஏற்றுமதி',
                'sample_queries': 'மாதிரி கேள்விகள்',
                'loading': 'உங்கள் கோரிக்கை செயலாக்கப்படுகிறது...',
                'error': 'ஒரு பிழை ஏற்பட்டது',
                'no_data': 'தரவு எதுவும் கிடைக்கவில்லை',
                'welcome_message': 'இன்கிரஸ் AI-க்கு வரவேற்கிறோம்! இந்தியா முழுவதும் நிலத்தடி நீர் வள தகவல்களில் நான் உங்களுக்கு உதவ முடியும்.'
            }
        }
        
        return translations.get(lang_code, translations['en'])
    
    def clear_cache(self):
        """Clear translation cache"""
        self.cache.clear()

# Utility functions for Streamlit components
def create_language_selector() -> str:
    """Create language selector widget"""
    languages = list(SUPPORTED_LANGUAGES.items())
    
    selected_language = st.selectbox(
        "🌐 Select Language / भाषा चुनें",
        options=[lang[0] for lang in languages],
        format_func=lambda x: SUPPORTED_LANGUAGES[x],
        index=0  # Default to English
    )
    
    return selected_language

def get_localized_text(key: str, lang_code: str, translator: TranslationService) -> str:
    """Get localized text for UI elements"""
    translations = translator.get_ui_translations(lang_code)
    return translations.get(key, key)
