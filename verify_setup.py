"""
Quick verification script for Agro-Sentinel
"""

import os
from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("🔍 AGRO-SENTINEL - Configuration Check")
print("=" * 60)

# Check Python version
import sys
print(f"\n✅ Python: {sys.version.split()[0]}")

# Check environment variables
print("\n📝 Environment Variables:")
env_vars = {
    "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY"),
    "AGROMONITORING_API_KEY": os.getenv("AGROMONITORING_API_KEY"),
    "MONGODB_URI": os.getenv("MONGODB_URI")
}

for key, value in env_vars.items():
    if value and not value.startswith("your_"):
        print(f"   ✅ {key}: Configured")
    else:
        print(f"   ❌ {key}: Not configured")

# Check installed packages
print("\n📦 Key Packages:")
packages_to_check = [
    "fastapi",
    "google.generativeai",
    "langgraph",
    "httpx",
    "pandas"
]

for package in packages_to_check:
    try:
        __import__(package.replace(".", "_"))
        print(f"   ✅ {package}")
    except ImportError:
        print(f"   ❌ {package}")

print("\n" + "=" * 60)
print("💡 Next Steps:")
print("=" * 60)

if not all(env_vars.values()):
    print("\n1. Copy .env.example to .env:")
    print("   copy .env.example .env")
    print("\n2. Edit .env and add your API keys:")
    print("   • Gemini API: https://makersuite.google.com/app/apikey")
    print("   • AgroMonitoring: https://agromonitoring.com/api")
else:
    print("\n✅ Configuration complete!")

print("\n3. Start the server:")
print("   python main.py")

print("\n4. Test the API:")
print("   Open http://localhost:8000/docs")

print("\n" + "=" * 60)
