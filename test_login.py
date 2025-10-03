"""
Quick test script to verify login functionality
"""
import requests
import json

def test_registration():
    """Test user registration"""
    print("🧪 Testing user registration...")
    
    registration_data = {
        'username': 'testuser',
        'email': 'test@example.com', 
        'password': 'testpassword123'
    }
    
    try:
        response = requests.post(
            'http://localhost:5000/register',
            data=registration_data,
            allow_redirects=False
        )
        
        print(f"📨 Registration response: {response.status_code}")
        
        if response.status_code == 302:  # Redirect to login
            print("✅ Registration successful (redirected to login)")
            return True
        else:
            print(f"❌ Registration failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Registration error: {e}")
        return False

def test_login():
    """Test user login"""
    print("🧪 Testing user login...")
    
    login_data = {
        'email': 'test@example.com',
        'password': 'testpassword123'
    }
    
    try:
        # Create a session to maintain cookies
        session = requests.Session()
        
        response = session.post(
            'http://localhost:5000/login',
            data=login_data,
            allow_redirects=False
        )
        
        print(f"📨 Login response: {response.status_code}")
        
        if response.status_code == 302:  # Redirect to dashboard
            print("✅ Login successful (redirected to dashboard)")
            
            # Try to access dashboard
            dashboard_response = session.get('http://localhost:5000/dashboard')
            print(f"📊 Dashboard access: {dashboard_response.status_code}")
            
            if dashboard_response.status_code == 200:
                print("✅ Dashboard accessible after login")
                return True
            else:
                print("❌ Cannot access dashboard after login")
                return False
        else:
            print(f"❌ Login failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Login error: {e}")
        return False

def test_health():
    """Test health endpoint"""
    print("🧪 Testing health endpoint...")
    
    try:
        response = requests.get('http://localhost:5000/health')
        data = response.json()
        
        print(f"🏥 Health status: {data['status']}")
        print(f"🔧 Environment: {data['environment']}")
        
        for service, status in data['services'].items():
            print(f"   {service}: {status}")
            
        return data['status'] == 'healthy'
        
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting EcoTrack Login Test")
    print("=" * 50)
    
    # Make sure the app is running first
    print("⚠️  Make sure EcoTrack is running on http://localhost:5000")
    input("Press Enter to start tests...")
    
    # Run tests
    health_ok = test_health()
    
    if health_ok:
        print("\n" + "=" * 50)
        registration_ok = test_registration()
        
        if registration_ok:
            print("\n" + "=" * 50)
            login_ok = test_login()
            
            if login_ok:
                print("\n🎉 All tests passed! Login system is working correctly.")
            else:
                print("\n❌ Login test failed.")
        else:
            print("\n❌ Registration test failed.")
    else:
        print("\n❌ Health check failed. Is the server running?")
    
    print("=" * 50)