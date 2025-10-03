"""
Test core EcoTrack functionality without ML dependencies
"""
import sys
import importlib

def test_imports():
    """Test if core packages can be imported"""
    core_packages = [
        'flask',
        'flask_sqlalchemy', 
        'flask_login',
        'flask_wtf',
        'sqlalchemy',
        'pandas',
        'numpy',
        'plotly',
        'requests',
        'bcrypt'
    ]
    
    print("🧪 Testing core package imports...")
    failed_imports = []
    
    for package in core_packages:
        try:
            importlib.import_module(package)
            print(f"✅ {package}")
        except ImportError as e:
            print(f"❌ {package}: {e}")
            failed_imports.append(package)
    
    return failed_imports

def test_basic_app():
    """Test if the basic app can be created"""
    print("\n🧪 Testing basic app creation...")
    try:
        from main import create_app
        app = create_app('development')
        print("✅ Basic app creation successful")
        return True
    except Exception as e:
        print(f"❌ App creation failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 EcoTrack Core Functionality Test")
    print("=" * 50)
    
    failed = test_imports()
    app_ok = test_basic_app()
    
    print("\n" + "=" * 50)
    if not failed and app_ok:
        print("🎉 All core tests passed! EcoTrack should work.")
        print("💡 Some AI features may be limited without ML packages.")
    else:
        print("⚠️  Some tests failed. Core functionality might be limited.")
        if failed:
            print(f"Missing packages: {', '.join(failed)}")
    
    print("=" * 50)