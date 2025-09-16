# INGRES AI ChatBot - User Guide

## Overview

INGRES AI ChatBot is an intelligent virtual assistant designed to provide easy access to groundwater resource estimation data across India. It leverages AI to understand natural language queries and provides instant insights through interactive visualizations and multilingual support.

## Features

### 🤖 AI-Powered Conversations
- Natural language understanding for groundwater queries
- Context-aware responses
- Fallback responses when AI service is unavailable

### 🌍 Multilingual Support
- Support for 11 Indian languages (English, Hindi, Tamil, Telugu, etc.)
- Automatic language detection
- Real-time translation of queries and responses

### 📊 Interactive Visualizations
- Interactive charts and graphs using Plotly
- Geospatial maps showing groundwater status
- Trend analysis and historical data visualization
- Export capabilities for reports and data

### 🗺️ Geospatial Intelligence
- State, district, and block-level data access
- Interactive maps with drill-down capabilities
- Location-based query understanding

### 📈 Data Analytics
- Historical trend analysis
- Comparative analysis between regions
- Statistical summaries and insights
- Sustainability indicators

## Getting Started

### Prerequisites
- Python 3.8 or higher
- Ollama (for AI functionality)
- Internet connection (for translation services)

### Quick Start

1. **Clone/Download the project**
   ```bash
   # If using git
   git clone <repository-url>
   cd ingres-ai-chatbot
   ```

2. **Run the setup script**
   ```bash
   # Windows
   python setup.py
   
   # Or use the batch file
   start.bat
   ```

3. **Start Ollama (if not already running)**
   ```bash
   ollama serve
   ```

4. **Launch the application**
   ```bash
   streamlit run app.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:8501`

## How to Use

### Basic Queries

**Status Queries:**
- "What is the groundwater status of Maharashtra?"
- "Show me the extraction stage for Tamil Nadu"
- "Which blocks in Karnataka are over-exploited?"

**Historical Data:**
- "Show me historical data for Gujarat from 2020 to 2023"
- "What's the trend in Punjab over the last 5 years?"
- "Compare groundwater levels between 2021 and 2023"

**Comparison Queries:**
- "Compare groundwater status between Maharashtra and Karnataka"
- "Which state has better groundwater condition: Punjab or Haryana?"
- "Show me the top 5 safest states for groundwater"

**Data Export:**
- "Export data for Andhra Pradesh"
- "Generate a report for Rajasthan assessment units"
- "Download groundwater data for analysis"

### Language Support

1. **Select Language:**
   - Use the language selector in the sidebar
   - Choose from English, Hindi, Tamil, Telugu, Kannada, Malayalam, Gujarati, Marathi, Bengali, Odia, or Punjabi

2. **Auto Translation:**
   - Type queries in your preferred language
   - Responses are automatically translated back to your language

### Visualizations

1. **Interactive Charts:**
   - Pie charts for status distribution
   - Bar charts for state-wise comparisons
   - Line charts for trend analysis
   - Scatter plots for correlation analysis

2. **Maps:**
   - India overview with state-wise data
   - Interactive markers with detailed information
   - Color-coded based on groundwater categories

3. **Export Options:**
   - Download charts as images
   - Export data as CSV files
   - Generate PDF reports

## Understanding Groundwater Categories

### Safe (Green)
- **Criteria:** Stage of extraction < 70%
- **Description:** Sustainable groundwater use with good recharge potential

### Semi-Critical (Yellow/Orange)
- **Criteria:** Stage of extraction 70-90%
- **Description:** Moderate stress on groundwater resources

### Critical (Orange)
- **Criteria:** Stage of extraction 90-100%
- **Description:** High stress on groundwater resources, requires careful management

### Over-Exploited (Red)
- **Criteria:** Stage of extraction > 100%
- **Description:** Groundwater extraction exceeds recharge, immediate action needed

## Key Metrics Explained

### Stage of Groundwater Extraction
- **Formula:** (Total Extraction / Extractable Resource) × 100
- **Unit:** Percentage (%)
- **Significance:** Indicates sustainability of current extraction rates

### Annual Recharge
- **Description:** Amount of groundwater recharged annually
- **Unit:** Millimeters (mm)
- **Sources:** Rainfall, irrigation return flow, canal seepage

### Extractable Resource
- **Description:** Amount of groundwater that can be sustainably extracted
- **Unit:** Million Cubic Meters (MCM)
- **Calculation:** Based on recharge minus natural discharge

### Total Extraction
- **Description:** Current annual groundwater extraction
- **Unit:** Million Cubic Meters (MCM)
- **Sources:** Agriculture, domestic, industrial use

## Sample Queries by Category

### Status Checking
```
"What's the current groundwater situation in Delhi?"
"दिल्ली में भूजल की स्थिति क्या है?" (Hindi)
"Show me all critical blocks in Uttar Pradesh"
"Which states are in the safe category?"
```

### Historical Analysis
```
"How has groundwater changed in Punjab over time?"
"Show me 10-year trend for Maharashtra"
"Compare 2020 vs 2023 data for Tamil Nadu"
"What was the extraction rate in Gujarat in 2021?"
```

### Comparative Analysis
```
"Compare northern vs southern states"
"Which district in Karnataka has the highest extraction?"
"Rank all states by groundwater safety"
"Show me the best and worst performing blocks"
```

### Data Operations
```
"Export all data for Rajasthan"
"Generate a summary report for 2023"
"Download historical trends for visualization"
"Show me raw data for analysis"
```

## Troubleshooting

### Common Issues

**1. Ollama Service Not Available**
- **Symptoms:** "AI service is currently unavailable" message
- **Solution:** 
  - Start Ollama: `ollama serve`
  - Check if Ollama is installed: `ollama --version`
  - Install if missing: Visit https://ollama.ai/download

**2. No Data Found**
- **Symptoms:** "No data available" or empty charts
- **Solution:**
  - Run setup script: `python setup.py`
  - Check database file exists: `data/database/ingres.db`
  - Reinitialize database if needed

**3. Translation Errors**
- **Symptoms:** Text not translating correctly
- **Solution:**
  - Check internet connection
  - Try refreshing the page
  - Switch to English temporarily

**4. Slow Performance**
- **Symptoms:** Long loading times
- **Solution:**
  - Ensure Ollama model is downloaded: `ollama pull llama3.2:1b`
  - Close other resource-intensive applications
  - Clear browser cache

### Getting Help

1. **Check the logs:** Look for error messages in the terminal
2. **Restart the application:** Stop (Ctrl+C) and restart `streamlit run app.py`
3. **Reset the database:** Delete `data/database/ingres.db` and run setup again
4. **Update dependencies:** Run `pip install -r requirements.txt --upgrade`

## Advanced Features

### Voice Input (Future Enhancement)
- Speech-to-text capabilities
- Voice commands for navigation
- Audio responses

### Real-time Data Integration
- Live connection to INGRES database
- Automatic data updates
- Real-time alerts and notifications

### API Access
- RESTful API endpoints
- Third-party integration capabilities
- Programmatic data access

## Data Sources

The application uses sample data generated for demonstration purposes. In production, it would connect to:

- **INGRES Database:** Official groundwater assessment data
- **CGWB Records:** Central Ground Water Board assessments
- **State Databases:** State-level groundwater departments
- **Remote Sensing:** Satellite-based groundwater monitoring

## Privacy and Security

- **Local Processing:** AI processing happens locally through Ollama
- **No Data Storage:** Conversations are not permanently stored
- **Secure Connections:** HTTPS in production environment
- **Data Validation:** Input sanitization and validation

## Contributing

To contribute to the project:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is developed for the Smart India Hackathon and follows open-source principles for educational and research purposes.

## Support

For technical support or questions:
- Check the troubleshooting section
- Review the architecture documentation
- Contact the development team

---

**Version:** 1.0.0  
**Last Updated:** September 2025  
**Developed for:** Smart India Hackathon 2025
