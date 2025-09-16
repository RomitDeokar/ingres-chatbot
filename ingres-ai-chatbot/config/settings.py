import os
from dotenv import load_dotenv

load_dotenv()

# Application Settings
APP_TITLE = "INGRES AI ChatBot"
APP_DESCRIPTION = "Virtual Assistant for Groundwater Resource Estimation"
VERSION = "1.0.0"

# Ollama Configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:1b")

# Database Configuration
DATABASE_URL = "sqlite:///data/database/ingres.db"

# Supported Languages
SUPPORTED_LANGUAGES = {
    'en': 'English',
    'hi': 'हिंदी',
    'ta': 'தமிழ்',
    'te': 'తెలుగు',
    'kn': 'ಕನ್ನಡ',
    'ml': 'മലയാളം',
    'gu': 'ગુજરાતી',
    'mr': 'मराठी',
    'bn': 'বাংলা',
    'or': 'ଓଡ଼ିଆ',
    'pa': 'ਪੰਜਾਬੀ'
}

# Groundwater Categories
GROUNDWATER_CATEGORIES = {
    'safe': {'color': 'green', 'threshold': '<70%'},
    'semi_critical': {'color': 'yellow', 'threshold': '70-90%'},
    'critical': {'color': 'orange', 'threshold': '90-100%'},
    'over_exploited': {'color': 'red', 'threshold': '>100%'}
}

# Indian States and UTs
INDIAN_STATES = [
    'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh',
    'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jammu and Kashmir',
    'Jharkhand', 'Karnataka', 'Kerala', 'Ladakh', 'Madhya Pradesh',
    'Maharashtra', 'Manipur', 'Meghalaya', 'Mizoram', 'Nagaland',
    'Odisha', 'Punjab', 'Rajasthan', 'Sikkim', 'Tamil Nadu',
    'Telangana', 'Tripura', 'Uttar Pradesh', 'Uttarakhand', 'West Bengal',
    'Andaman and Nicobar Islands', 'Chandigarh', 'Dadra and Nagar Haveli and Daman and Diu',
    'Delhi', 'Lakshadweep', 'Puducherry'
]

# Sample Query Templates
SAMPLE_QUERIES = [
    "What is the groundwater status of Maharashtra?",
    "Show me historical data for Tamil Nadu from 2020 to 2023",
    "Which blocks in Karnataka are over-exploited?",
    "Compare groundwater levels between Punjab and Haryana",
    "What are the recharge rates in Gujarat?",
    "Show me the trend analysis for Rajasthan",
    "Which states have critical groundwater status?",
    "Export data for Andhra Pradesh assessment units"
]
