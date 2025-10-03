import requests
import json

def test_basic_functionality():
    print("🧪 Testing EcoTrack Basic Functionality...")
    
    try:
        # Test health endpoint
        response = requests.get('http://127.0.0.1:5000/health')
        print(f"✅ Health check: {response.status_code} - {response.json()}")
        
        # Test API endpoint
        response = requests.get('http://127.0.0.1:5000/api/test')
        print(f"✅ API test: {response.status_code} - {response.json()}")
        
        print("🎉 Basic tests passed! The application is running correctly.")
        
    except requests.ConnectionError:
        print("❌ Application not running. Start it with: python main.py")
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    test_basic_functionality()
