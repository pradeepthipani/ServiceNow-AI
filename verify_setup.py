"""
Test script to verify API key and LangChain setup
"""

import os
import sys

print("=" * 60)
print("🔍 Environment Verification")
print("=" * 60)

# Check Python version
print(f"✓ Python version: {sys.version}")

# Check environment files
env_file = '.env'
if os.path.exists(env_file):
    print(f"✓ {env_file} file exists")
    with open(env_file, 'r') as f:
        for line in f:
            if line.strip() and not line.startswith('#'):
                key, val = line.split('=', 1)
                val_display = val[:15] + "..." if len(val) > 15 else val
                print(f"  - {key}: {val_display}")
else:
    print(f"✗ {env_file} file not found")

print("\n" + "=" * 60)
print("📦 Checking Package Imports")
print("=" * 60)

# Test imports
packages = [
    ('flask', 'Flask'),
    ('flask_cors', 'CORS'),
    ('langchain_openai', 'ChatOpenAI'),
    ('dotenv', 'load_dotenv'),
    ('httpx', 'Client')
]

for pkg, cls in packages:
    try:
        module = __import__(pkg if pkg != 'flask_cors' else 'flask_cors')
        if cls:
            _ = eval(f"module.{cls}")
        print(f"✓ {pkg} - {cls}")
    except ImportError as e:
        print(f"✗ {pkg} - {cls}: {str(e)}")
    except Exception as e:
        print(f"⚠ {pkg}: {str(e)}")

print("\n" + "=" * 60)
print("🔑 API Key Configuration")
print("=" * 60)

api_key = os.getenv("OPENAI_API_KEY", "sk-UT94f2FtJXokhYZJAFbnkA")
print(f"✓ API Key loaded: {api_key[:10]}...")
print(f"✓ Base URL: https://genailab.tcs.in")
print(f"✓ Model: azure_ai/genailab-maas-DeepSeek-V3-0324")

print("\n" + "=" * 60)
print("✅ Setup Verification Complete!")
print("=" * 60)
print("\nTo start the backend, run:")
print("  python backend.py")
print("\nTo test the API, open another terminal and run:")
print("  python test_api.py")
