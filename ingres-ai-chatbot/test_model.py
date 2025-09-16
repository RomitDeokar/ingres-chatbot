#!/usr/bin/env python3
"""
Quick verification script for Llama 3.2 1B model
Tests the model's response to groundwater queries
"""

import requests
import json
import time

def test_ollama_model():
    """Test if Ollama is running with Llama 3.2 1B model"""
    
    print("🔍 Testing Ollama connection and Llama 3.2 1B model...")
    
    # Test 1: Check if Ollama is running
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            print("✅ Ollama service is running")
            
            # Check available models
            models = response.json().get('models', [])
            model_names = [model['name'] for model in models]
            
            if 'llama3.2:1b' in model_names:
                print("✅ Llama 3.2 1B model is available")
            else:
                print("❌ Llama 3.2 1B model not found")
                print(f"Available models: {model_names}")
                return False
        else:
            print("❌ Ollama service not responding properly")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to Ollama: {e}")
        print("Please ensure Ollama is running: ollama serve")
        return False
    
    # Test 2: Try a simple query
    test_prompt = "What is groundwater extraction?"
    
    try:
        print(f"\n🧪 Testing model with query: '{test_prompt}'")
        
        payload = {
            "model": "llama3.2:1b",
            "prompt": test_prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "num_predict": 100
            }
        }
        
        start_time = time.time()
        response = requests.post(
            "http://localhost:11434/api/generate",
            json=payload,
            timeout=30
        )
        end_time = time.time()
        
        if response.status_code == 200:
            result = response.json()
            answer = result.get('response', '').strip()
            
            print(f"✅ Model response received in {end_time - start_time:.2f} seconds")
            print(f"📝 Response: {answer[:200]}{'...' if len(answer) > 200 else ''}")
            
            # Basic quality check
            if len(answer) > 20 and any(word in answer.lower() for word in ['water', 'ground', 'extraction', 'resource']):
                print("✅ Response quality looks good")
                return True
            else:
                print("⚠️ Response quality may need improvement")
                return True
        else:
            print(f"❌ Model request failed with status {response.status_code}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Model request timed out")
        return False
    except Exception as e:
        print(f"❌ Error testing model: {e}")
        return False

def test_ingres_ai_prompt():
    """Test with INGRES-specific prompt"""
    
    print("\n🧪 Testing INGRES AI prompt...")
    
    system_context = """You are INGRES AI, a groundwater expert for India. Help users understand:

- Groundwater recharge & extraction rates
- Categories: Safe (<70%), Semi-Critical (70-90%), Critical (90-100%), Over-Exploited (>100%)
- State/district/block level data

Provide clear, helpful responses."""

    user_query = "What does 'over-exploited' mean in groundwater terms?"
    full_prompt = f"{system_context}\n\nQ: {user_query}\nA:"
    
    try:
        payload = {
            "model": "llama3.2:1b",
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "num_predict": 150
            }
        }
        
        start_time = time.time()
        response = requests.post(
            "http://localhost:11434/api/generate",
            json=payload,
            timeout=30
        )
        end_time = time.time()
        
        if response.status_code == 200:
            result = response.json()
            answer = result.get('response', '').strip()
            
            print(f"✅ INGRES AI response received in {end_time - start_time:.2f} seconds")
            print(f"📝 Response: {answer}")
            
            if 'over-exploited' in answer.lower() and ('100%' in answer or 'extraction' in answer.lower()):
                print("✅ INGRES AI context is working well")
                return True
            else:
                print("⚠️ INGRES AI context may need refinement")
                return True
        else:
            print(f"❌ INGRES AI test failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing INGRES AI prompt: {e}")
        return False

def main():
    """Main test function"""
    print("="*60)
    print("🧪 LLAMA 3.2 1B MODEL VERIFICATION FOR INGRES AI")
    print("="*60)
    
    # Test basic model functionality
    basic_test = test_ollama_model()
    
    if basic_test:
        # Test INGRES-specific functionality
        ingres_test = test_ingres_ai_prompt()
        
        print("\n" + "="*60)
        print("📊 TEST SUMMARY:")
        print(f"✅ Basic Model Test: {'PASSED' if basic_test else 'FAILED'}")
        print(f"✅ INGRES AI Test: {'PASSED' if ingres_test else 'FAILED'}")
        
        if basic_test and ingres_test:
            print("\n🎉 Llama 3.2 1B is ready for INGRES AI ChatBot!")
            print("You can now run: streamlit run app.py")
        else:
            print("\n⚠️ Some tests failed. Check the model setup.")
    else:
        print("\n❌ Basic model test failed. Please check Ollama setup.")
    
    print("="*60)

if __name__ == "__main__":
    main()
