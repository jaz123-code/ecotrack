try:
    from flask_sqlalchemy import SQLAlchemy
    from flask_login import UserMixin
    import bcrypt
    from datetime import datetime
    
    print("✅ All imports successful!")
    print("✅ VS Code should now recognize the packages")
    
    # Test basic functionality
    db = SQLAlchemy()
    
    class TestUser(UserMixin, db.Model):
        id = db.Column(db.Integer, primary_key=True)
        username = db.Column(db.String(64))
    
    print("✅ Database models can be created")
    print("🎉 Environment is properly set up!")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
except Exception as e:
    print(f"❌ Other error: {e}")
