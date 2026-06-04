from app import db
from flask_login import UserMixin
from datetime import datetime

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='student')
    group = db.Column(db.String(20), default='CS 13-25')
    course = db.Column(db.Integer, default=1)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    group = db.Column(db.String(20), default='CS 13-25')
    course = db.Column(db.Integer, default=1)
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    address = db.Column(db.String(200))
    birth = db.Column(db.String(20))
    citizen = db.Column(db.String(50), default='Кыргызстан')
    status = db.Column(db.String(20), default='Учится')

class Teacher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    subjects = db.Column(db.String(200))
    room = db.Column(db.String(20))
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    birth = db.Column(db.String(20))
    citizen = db.Column(db.String(50), default='Кыргызстан')
    experience = db.Column(db.String(20))
    status = db.Column(db.String(20), default='Активен')

class Schedule(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    day = db.Column(db.String(20), nullable=False)
    time_start = db.Column(db.String(10))
    time_end = db.Column(db.String(10))
    subject = db.Column(db.String(100))
    teacher = db.Column(db.String(100))
    room = db.Column(db.String(20))
    group = db.Column(db.String(20), default='CS 13-25')

class Homework(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(100))
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    deadline = db.Column(db.String(50))
    status = db.Column(db.String(20), default='В процессе')
    group = db.Column(db.String(20), default='CS 13-25')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    type = db.Column(db.String(20))  # exam / event
    date = db.Column(db.String(20))
    time = db.Column(db.String(10))
    teacher = db.Column(db.String(100))
    room = db.Column(db.String(50))
    description = db.Column(db.Text)
    group = db.Column(db.String(20), default='CS 13-25')

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'))
    student = db.relationship('Student', backref='attendances')
    date = db.Column(db.String(20))
    status = db.Column(db.String(20), default='present')
    subject = db.Column(db.String(100))

class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_name = db.Column(db.String(100))
    text = db.Column(db.Text)
    time = db.Column(db.String(10))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)