"""
Comprehensive Gemini Model Tester
Tests ALL possible model names and API methods
"""

from google import genai
import google.generativeai as genai_alt

API_KEY = "AIzaSyCPAoedCa7dFInzuV4Qg4fFHzpYUdKSWDo"

# Comprehensive list of all possible Gemini models
models_to_test = [
    # Gemini 2.0 models (newest)
    "gemini-2.0-flash-exp",
    "gemini-2.0-flash-thinking-exp",
    "gemini-2.0-flash-thinking-exp-1219",
    "gemini-exp-1206",
    
    # Gemini 1.5 Flash models
    "gemini-1.5-flash",
    "gemini-1.5-flash-latest",
    "gemini-1.5-flash-001",
    "gemini-1.5-flash-002",
    "gemini-1.5-flash-8b",
    "gemini-1.5-flash-8b-latest",
    "gemini-1.5-flash-8b-001",
    
    # Gemini 1.5 Pro models
    "gemini-1.5-pro",
    "gemini-1.5-pro-latest",
    "gemini-1.5-pro-001",
    "gemini-1.5-pro-002",
    
    # Gemini Pro (older)
    "gemini-pro",
    "gemini-pro-latest",
    
    # With "models/" prefix
    "models/gemini-2.0-flash-exp",
    "models/gemini-2.0-flash-thinking-exp",
    "models/gemini-1.5-flash",
    "models/gemini-1.5-flash-latest",
    "models/gemini-1.5-flash-001",
    "models/gemini-1.5-flash-002",
    "models/gemini-1.5-flash-8b",
    "models/gemini-1.5-pro",
    "models/gemini-1.5-pro-latest",
    "models/gemini-1.5-pro-001",
    "models/gemini-pro",
    
    # Experimental models
    "gemini-exp-1114",
    "gemini-exp-1121",
    "gemini-exp-1206",
]

print("=" * 80)
print("COMPREHENSIVE GEMINI MODEL TESTING")
print("=" * 80)

# Method 1: Using genai.Client (new SDK)
print("\n" + "=" * 80)
print("METHOD 1: Testing with genai.Client (NEW SDK)")
print("=" * 80)

working_models_new = []

try:
    client = genai.Client(api_key=API_KEY)
    
    for model_name in models_to_test:
        try:
            print(f"\n📝 Testing: {model_name}")
            
            response = client.models.generate_content(
                model=model_name,
                contents="Hi"
            )
            
            result = response.text.strip()
            print(f"   ✅ SUCCESS! Response: {result}")
            working_models_new.append(model_name)
            
            # Stop after finding first working model to save API calls
            if len(working_models_new) >= 3:
                print("\n   ⏩ Found 3 working models, skipping rest to save API quota...")
                break
            
        except Exception as e:
            error_msg = str(e)
            if len(error_msg) > 100:
                error_msg = error_msg[:100] + "..."
            print(f"   ❌ FAILED: {error_msg}")
            
except Exception as e:
    print(f"\n❌ Method 1 initialization failed: {e}")

# Method 2: Using google.generativeai (alternative SDK)
print("\n\n" + "=" * 80)
print("METHOD 2: Testing with google.generativeai (ALTERNATIVE SDK)")
print("=" * 80)

working_models_alt = []

try:
    genai_alt.configure(api_key=API_KEY)
    
    # Try to list available models
    print("\n📋 Attempting to list all available models...")
    try:
        available_models = genai_alt.list_models()
        print("✅ Available models in your account:")
        for model in available_models:
            if 'generateContent' in model.supported_generation_methods:
                print(f"   • {model.name}")
                working_models_alt.append(model.name)
    except Exception as e:
        print(f"❌ Could not list models: {e}")
    
    # Test a few common models with this method
    print("\n📝 Testing common models with alternative SDK...")
    test_models_alt = [
        "gemini-1.5-flash",
        "gemini-1.5-pro", 
        "gemini-pro",
        "models/gemini-1.5-flash",
        "models/gemini-pro"
    ]
    
    for model_name in test_models_alt:
        try:
            print(f"\n📝 Testing: {model_name}")
            model = genai_alt.GenerativeModel(model_name)
            response = model.generate_content("Hi")
            print(f"   ✅ SUCCESS! Response: {response.text.strip()}")
            if model_name not in working_models_alt:
                working_models_alt.append(model_name)
        except Exception as e:
            error_msg = str(e)
            if len(error_msg) > 100:
                error_msg = error_msg[:100] + "..."
            print(f"   ❌ FAILED: {error_msg}")
            
except Exception as e:
    print(f"\n❌ Method 2 initialization failed: {e}")

# Final Results
print("\n\n" + "=" * 80)
print("FINAL RESULTS")
print("=" * 80)

all_working = list(set(working_models_new + working_models_alt))

if all_working:
    print(f"\n✅ SUCCESS! Found {len(all_working)} working model(s):\n")
    for i, model in enumerate(all_working, 1):
        print(f"   {i}. {model}")
    
    print(f"\n🎯 RECOMMENDED SETUP:")
    print(f"\nFor genai.Client (new SDK) - Update ai_summary_service.py:")
    print(f"   self.model = '{all_working[0]}'")
    
    if working_models_alt:
        print(f"\n📝 Alternative: Use google.generativeai SDK instead")
        print(f"   Install: pip install google-generativeai")
        print(f"   Model: '{working_models_alt[0]}'")
    
else:
    print("\n❌ NO WORKING MODELS FOUND!")
    print("\n🔍 Troubleshooting steps:")
    print("\n1. ✅ Verify API Key:")
    print(f"   Current key: {API_KEY[:20]}...{API_KEY[-10:]}")
    print("   • Go to: https://aistudio.google.com/app/apikey")
    print("   • Verify key is active and correct")
    
    print("\n2. ✅ Check API Access:")
    print("   • Go to: https://console.cloud.google.com/")
    print("   • Enable 'Generative Language API'")
    print("   • Check billing is enabled (free tier should work)")
    
    print("\n3. ✅ Verify SDK Installation:")
    print("   pip install --upgrade google-generativeai")
    print("   pip install --upgrade google-genai")
    
    print("\n4. ✅ Test API directly:")
    print("   Visit: https://aistudio.google.com/")
    print("   Try using the API in the playground")
    
    print("\n5. ✅ Check for errors:")
    print("   Review the error messages above for specific issues")

print("\n" + "=" * 80)

# Additional diagnostic info
print("\n📊 DIAGNOSTIC INFORMATION:")
print(f"   API Key (partial): {API_KEY[:20]}...{API_KEY[-10:]}")

try:
    import google.generativeai as genai_check
    print(f"   ✅ google.generativeai version: {genai_check.__version__}")
except:
    print(f"   ❌ google.generativeai not properly installed")

try:
    from google import genai as genai_new_check
    print(f"   ✅ google.genai installed")
except:
    print(f"   ❌ google.genai not installed")

print("\n" + "=" * 80)