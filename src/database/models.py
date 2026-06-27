# tạo bảng users trong database
from database.db import db
from datetime import datetime

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    phone = db.Column(
        db.String(20)
    )
    old = db.Column(db.Integer)
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )