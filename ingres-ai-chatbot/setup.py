#!/usr/bin/env python3
"""
INGRES AI ChatBot Setup Script
This script sets up the development environment and initializes the database.
"""

import os
import sys
import subprocess
import sqlite3
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error in {description}: {e}")
        print(f"Error output: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python 3.8+ required. Current version: {version.major}.{version.minor}")
        return False
    print(f"✅ Python version {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def create_directories():
    """Create necessary directories"""
    print("🔄 Creating directories...")
    
    directories = [
        "data/database",
        "data/sample_data",
        "assets/images",
        "assets/styles",
        "tests",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"📁 Created directory: {directory}")
    
    print("✅ All directories created successfully")

def install_dependencies():
    """Install Python dependencies"""
    print("🔄 Installing Python dependencies...")
    
    # First, upgrade pip
    if not run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip"):
        return False
    
    # Install requirements
    if not run_command(f"{sys.executable} -m pip install -r requirements.txt", "Installing dependencies"):
        print("⚠️ Some dependencies might have failed to install. You may need to install them manually.")
        return False
    
    return True

def check_ollama_installation():
    """Check if Ollama is installed"""
    print("🔄 Checking Ollama installation...")
    
    try:
        result = subprocess.run("ollama --version", shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Ollama is installed")
            print(f"Version: {result.stdout.strip()}")
            return True
        else:
            print("❌ Ollama is not installed")
            return False
    except FileNotFoundError:
        print("❌ Ollama is not installed")
        return False

def setup_ollama():
    """Setup Ollama and pull required model"""
    if not check_ollama_installation():
        print("""
❌ Ollama is not installed. Please install it first:

Windows/macOS/Linux:
1. Visit: https://ollama.ai/download
2. Download and install Ollama
3. Run this setup script again

Alternative: Use Docker
docker run -d -v ollama:/root/.ollama -p 11434:11434 --name ollama ollama/ollama
        """)
        return False
    
    print("🔄 Setting up Ollama model...")
    
    # Check if Ollama service is running
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code != 200:
            print("❌ Ollama service is not running. Please start it with: ollama serve")
            return False
    except:
        print("❌ Cannot connect to Ollama service. Please start it with: ollama serve")
        return False
    
    # Pull the model
    if run_command("ollama pull llama3.2:1b", "Pulling Llama3.2 1B model"):
        print("✅ Ollama setup completed successfully")
        return True
    else:
        print("⚠️ Failed to pull Llama3.2 1B model. You can try manually: ollama pull llama3.2:1b")
        return False

def initialize_database():
    """Initialize the database with sample data"""
    print("🔄 Initializing database...")
    
    try:
        # Import after ensuring dependencies are installed
        sys.path.append(os.getcwd())
        from config.database import create_sample_data
        
        create_sample_data()
        print("✅ Database initialized with sample data")
        return True
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        return False

def create_env_file():
    """Create environment file with default settings"""
    print("🔄 Creating environment file...")
    
    env_content = """# INGRES AI ChatBot Environment Variables

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# Database Configuration
DATABASE_URL=sqlite:///data/database/ingres.db

# Streamlit Configuration
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=localhost

# Development Settings
DEBUG=True
LOG_LEVEL=INFO
"""
    
    with open(".env", "w") as f:
        f.write(env_content)
    
    print("✅ Environment file created: .env")

def run_tests():
    """Run basic tests to verify setup"""
    print("🔄 Running basic tests...")
    
    try:
        # Test database connection
        sys.path.append(os.getcwd())
        from src.data.database_manager import DatabaseManager
        
        db_manager = DatabaseManager()
        stats = db_manager.get_statistics()
        
        if stats['total_assessments'] > 0:
            print(f"✅ Database test passed: {stats['total_assessments']} records found")
        else:
            print("⚠️ Database test failed: No records found")
        
        db_manager.close()
        
    except Exception as e:
        print(f"⚠️ Test failed: {e}")

def main():
    """Main setup function"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                 INGRES AI ChatBot Setup                     ║
║              Virtual Assistant for Groundwater              ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Create environment file
    create_env_file()
    
    # Install dependencies
    if not install_dependencies():
        print("⚠️ Dependency installation had issues. Please check manually.")
    
    # Setup Ollama
    ollama_success = setup_ollama()
    
    # Initialize database
    db_success = initialize_database()
    
    # Run tests
    if db_success:
        run_tests()
    
    # Final status
    print("\n" + "="*60)
    print("🏁 Setup Summary:")
    print(f"✅ Python version: Compatible")
    print(f"✅ Directories: Created")
    print(f"✅ Environment: Configured")
    print(f"{'✅' if ollama_success else '⚠️'} Ollama: {'Ready' if ollama_success else 'Needs manual setup'}")
    print(f"{'✅' if db_success else '❌'} Database: {'Initialized' if db_success else 'Failed'}")
    
    if ollama_success and db_success:
        print("""
🚀 Setup completed successfully!

To start the application:
1. Ensure Ollama is running: ollama serve
2. Run the Streamlit app: streamlit run app.py
3. Open your browser to: http://localhost:8501

Happy chatting with INGRES AI! 💧
        """)
    else:
        print("""
⚠️ Setup completed with issues. Please:
1. Check the error messages above
2. Install missing dependencies manually
3. Ensure Ollama is properly installed and running
4. Re-run this setup script if needed
        """)

if __name__ == "__main__":
    main()
