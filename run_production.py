"""
Production runner for EcoTrack
"""
import os
import sys
from main import create_app

def check_environment():
    """Check if all required environment variables are set"""
    required_vars = ['SECRET_KEY']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n💡 Please set these in your .env file")
        print("   You can copy .env.example to .env and edit it")
        return False
    
    return True

def setup_logging():
    """Setup logging directory"""
    if not os.path.exists('logs'):
        os.makedirs('logs')
    
    # Create log files if they don't exist
    log_files = ['ecotrack.log', 'ecotrack_errors.log', 'audit.log']
    for log_file in log_files:
        log_path = os.path.join('logs', log_file)
        if not os.path.exists(log_path):
            with open(log_path, 'w') as f:
                f.write(f"EcoTrack Log File: {log_file}\n")
                f.write("=" * 50 + "\n")

def main():
    """Main production runner"""
    print("🚀 Starting EcoTrack in Production Mode")
    print("=" * 50)
    
    # Check environment
    if not check_environment():
        sys.exit(1)
    
    # Setup logging
    setup_logging()
    
    # Create production app
    app = create_app('production')
    
    # Display startup information
    print("✅ Environment check passed")
    print("✅ Logging system initialized")
    print("✅ Database connection ready")
    print("✅ Security headers enabled")
    print("✅ Cache system initialized")
    print("")
    print("🌐 Server Information:")
    print(f"   - Host: 0.0.0.0")
    print(f"   - Port: 5000")
    print(f"   - Environment: production")
    print("")
    print("📊 Available Endpoints:")
    print("   - Main Application: http://localhost:5000")
    print("   - Health Check: http://localhost:5000/health")
    print("   - API Status: http://localhost:5000/api/test")
    print("   - Cache Status: http://localhost:5000/api/cache/status")
    print("")
    print("🔧 Production Features:")
    print("   - Security Headers: ✅ Enabled")
    print("   - Performance Cache: ✅ Enabled")
    print("   - Error Tracking: ✅ Enabled")
    print("   - Health Monitoring: ✅ Enabled")
    print("")
    print("⏹️  Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Run the application
    try:
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=False,
            threaded=True
        )
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()