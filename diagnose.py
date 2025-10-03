import sys
import subprocess
import os

print("🔍 Python Environment Diagnostic")
print("=" * 50)

# 1. Check Python path and version
print(f"Python executable: {sys.executable}")
print(f"Python version: {sys.version}")
print(f"Virtual environment: {'venv' in sys.executable}")

# 2. Check current working directory
print(f"Current directory: {os.getcwd()}")

# 3. Check if venv exists
venv_path = 'venv'
if os.path.exists(venv_path):
    print("✅ Virtual environment directory exists")
else:
    print("❌ Virtual environment directory not found")

# 4. Check important packages
packages_to_check = ['flask', 'flask_sqlalchemy', 'flask_login', 'bcrypt', 'sqlalchemy']

for package in packages_to_check:
    try:
        if package == 'flask_sqlalchemy':
            import flask_sqlalchemy
            print(f"✅ {package} - Version: {flask_sqlalchemy.__version__}")
        elif package == 'flask_login':
            import flask_login
            print(f"✅ {package} - Version: {flask_login.__version__}")
        else:
            imported = __import__(package)
            if hasattr(imported, '__version__'):
                print(f"✅ {package} - Version: {imported.__version__}")
            else:
                print(f"✅ {package} - Import successful")
    except ImportError as e:
        print(f"❌ {package} - Import failed: {e}")

# 5. Check sys.path
print("\n📁 Python path (sys.path):")
for path in sys.path:
    print(f"  {path}")

print("\n🎯 Recommendations:")
if 'venv' not in sys.executable:
    print("⚠️  You're not using the virtual environment!")
    print("   Activate it with: source venv/bin/activate")
else:
    print("✅ You're using the virtual environment")

print("\n🔧 To fix VS Code issues:")
print("1. Press Ctrl+Shift+P → 'Python: Select Interpreter'")
print("2. Choose the interpreter from 'venv' directory")
print("3. Reload VS Code window (Ctrl+Shift+P → 'Developer: Reload Window')")
