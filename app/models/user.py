from flask_sqlalchemy import SQLAlchemy  # Fixed import
from flask_login import UserMixin
from datetime import datetime
import bcrypt

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """User model for authentication and profile data"""
    __tablename__ = 'users'  # Fixed table name
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)  # Fixed column name
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # Fixed default
    
    # Profile information for carbon calculation
    country = db.Column(db.String(100))
    household_size = db.Column(db.Integer, default=1)  # Fixed type
    diet_type = db.Column(db.String(50))  # vegetarian, vegan, omnivore
    transportation_habit = db.Column(db.String(50))  # car, public, bike  # Fixed name
    
    # Relationships
    activities = db.relationship('UserActivity', backref='user', lazy='dynamic')
    goals = db.relationship('SustainabilityGoal', backref='user', lazy='dynamic')  # Fixed class name
    
    def set_password(self, password):
        """Hash and set password"""  # Fixed docstring
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')  # Fixed encoding
    
    def check_password(self, password):
        """Verify password"""
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
    
    def get_total_carbon_footprint(self):
        """Calculate total carbon footprint from all activities"""
        total = 0
        for activity in self.activities:
            total += activity.carbon_emission
        return round(total, 2)

class UserActivity(db.Model):
    """Track user activities and their carbon emissions"""
    __tablename__ = 'user_activities'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    activity_type = db.Column(db.String(100), nullable=False)  # transportation, food, energy
    description = db.Column(db.Text)
    carbon_emission = db.Column(db.Float, nullable=False)  # in kg CO2
    activity_date = db.Column(db.DateTime, default=datetime.utcnow)
    data_source = db.Column(db.String(50))  # manual, receipt_scan, api
    
    def __repr__(self):
        return f'<UserActivity {self.activity_type}: {self.carbon_emission}kg>'

class SustainabilityGoal(db.Model):
    """User's sustainability goals"""
    __tablename__ = 'sustainability_goals'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    goal_type = db.Column(db.String(100), nullable=False)
    target_reduction = db.Column(db.Float)  # percentage reduction
    target_date = db.Column(db.DateTime)
    current_progress = db.Column(db.Float, default=0.0)
    is_completed = db.Column(db.Boolean, default=False)