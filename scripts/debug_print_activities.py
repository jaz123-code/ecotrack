
from flask import Flask
from app.models.user import db, UserActivity, User
from config import config
import os

def make_app():
    app = Flask(__name__, template_folder='../app/templates', static_folder='../app/static')
    app.config.from_object(config['default'])
    config['default'].init_app(app)
    db.init_app(app)
    return app

app = make_app()

    activities = UserActivity.query.all()
    for act in activities:
        user = User.query.get(act.user_id)
        username = user.username if user else 'Unknown'
        print(f"ID: {act.id}, User: {act.user_id} ({username}), Type: {act.activity_type}, Emission: {act.carbon_emission}, Date: {act.activity_date}, Source: {act.data_source}")
    if not activities:
        print("No activities found in the database.")
