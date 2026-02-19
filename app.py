from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from flask_socketio import SocketIO, emit
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
import pymongo
import bcrypt
import uuid
import os
from datetime import datetime, timedelta
import json
from bson.objectid import ObjectId
import pandas as pd
import numpy as np
from ml_analytics import ConceptualWeaknessAnalyzer, InterventionTracker

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['JWT_SECRET_KEY'] = 'jwt-secret-string'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

socketio = SocketIO(app, cors_allowed_origins="*")
CORS(app)
jwt = JWTManager(app)

# Initialize ML components
weakness_analyzer = ConceptualWeaknessAnalyzer()
intervention_tracker = InterventionTracker()

# MongoDB connection
try:
    client = pymongo.MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=5000)
    # Test connection
    client.server_info()
    print("MongoDB connected successfully")
except pymongo.errors.ServerSelectionTimeoutError:
    print("MongoDB not available - running in demo mode without database")
    client = None

db = client["smart_classroom"] if client else None
teachers_collection = db["teachers"] if db is not None else None
students_collection = db["students"] if db is not None else None
sessions_collection = db["sessions"] if db is not None else None
doubts_collection = db["doubts"] if db is not None else None
assessments_collection = db["assessments"] if db is not None else None
topics_collection = db["topics"] if db is not None else None

# Initialize database with sample topics
def initialize_database():
    if topics_collection is None:
        print("Skipping database initialization - no database connection")
        return
        
    if topics_collection.count_documents({}) == 0:
        sample_topics = [
            {"name": "Physics - Mechanics", "grade": "9", "subject": "Physics", "concepts": ["Newton's Laws", "Motion", "Force", "Energy"]},
            {"name": "Chemistry - Atomic Structure", "grade": "9", "subject": "Chemistry", "concepts": ["Atoms", "Molecules", "Periodic Table", "Chemical Bonds"]},
            {"name": "Mathematics - Algebra", "grade": "9", "subject": "Mathematics", "concepts": ["Linear Equations", "Quadratic Equations", "Polynomials", "Inequalities"]},
            {"name": "Biology - Cell Structure", "grade": "9", "subject": "Biology", "concepts": ["Cell Organelles", "Cell Division", "DNA", "Proteins"]},
            {"name": "Physics - Electricity", "grade": "10", "subject": "Physics", "concepts": ["Current", "Voltage", "Resistance", "Circuits"]},
            {"name": "Chemistry - Chemical Reactions", "grade": "10", "subject": "Chemistry", "concepts": ["Balancing Equations", "Types of Reactions", "Acids & Bases", "Oxidation"]},
            {"name": "Mathematics - Geometry", "grade": "10", "subject": "Mathematics", "concepts": ["Triangles", "Circles", "Coordinate Geometry", "Trigonometry"]},
            {"name": "Biology - Human Anatomy", "grade": "10", "subject": "Biology", "concepts": ["Digestive System", "Circulatory System", "Nervous System", "Respiratory System"]}
        ]
        topics_collection.insert_many(sample_topics)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/teacher')
def teacher():
    return render_template('teacher.html')

@app.route('/student')
def student():
    return render_template('student.html')

@app.route('/api/teacher/register', methods=['POST'])
def teacher_register():
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    institution = data.get('institution')
    
    if teachers_collection.find_one({'email': email}):
        return jsonify({'error': 'Email already registered'}), 400
    
    hashed_password = generate_password_hash(password)
    teacher = {
        'name': name,
        'email': email,
        'password': hashed_password,
        'institution': institution,
        'created_at': datetime.now()
    }
    
    teachers_collection.insert_one(teacher)
    return jsonify({'message': 'Teacher registered successfully'}), 201

@app.route('/api/teacher/login', methods=['POST'])
def teacher_login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    teacher = teachers_collection.find_one({'email': email})
    if teacher and check_password_hash(teacher['password'], password):
        access_token = create_access_token(identity=str(teacher['_id']))
        return jsonify({
            'access_token': access_token,
            'teacher': {
                'id': str(teacher['_id']),
                'name': teacher['name'],
                'email': teacher['email'],
                'institution': teacher['institution']
            }
        }), 200
    
    return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/api/session/create', methods=['POST'])
@jwt_required()
def create_session():
    teacher_id = get_jwt_identity()
    data = request.get_json()
    session_name = data.get('session_name')
    grade = data.get('grade')
    subject = data.get('subject')
    
    session_code = str(uuid.uuid4())[:8].upper()
    
    session_data = {
        'teacher_id': teacher_id,
        'session_name': session_name,
        'grade': grade,
        'subject': subject,
        'session_code': session_code,
        'created_at': datetime.now(),
        'is_active': True
    }
    
    sessions_collection.insert_one(session_data)
    return jsonify({'session_code': session_code}), 201

@app.route('/api/student/join', methods=['POST'])
def student_join_session():
    data = request.get_json()
    session_code = data.get('session_code')
    student_name = data.get('student_name')
    
    session_data = sessions_collection.find_one({'session_code': session_code, 'is_active': True})
    if not session_data:
        return jsonify({'error': 'Invalid session code'}), 404
    
    student_id = str(uuid.uuid4())
    student = {
        'student_id': student_id,
        'name': student_name,
        'session_id': str(session_data['_id']),
        'joined_at': datetime.now()
    }
    
    students_collection.insert_one(student)
    return jsonify({
        'student_id': student_id,
        'session_name': session_data['session_name'],
        'subject': session_data['subject']
    }), 200

@app.route('/api/doubts/submit', methods=['POST'])
def submit_doubt():
    data = request.get_json()
    student_id = data.get('student_id')
    session_id = data.get('session_id')
    doubt_text = data.get('doubt_text')
    topic = data.get('topic')
    is_anonymous = data.get('is_anonymous', False)
    
    doubt = {
        'student_id': student_id,
        'session_id': session_id,
        'doubt_text': doubt_text,
        'topic': topic,
        'is_anonymous': is_anonymous,
        'upvotes': 0,
        'created_at': datetime.now(),
        'status': 'pending'
    }
    
    doubts_collection.insert_one(doubt)
    
    # Emit real-time update to teacher
    socketio.emit('new_doubt', {
        'doubt_id': str(doubt['_id']),
        'doubt_text': doubt_text,
        'topic': topic,
        'is_anonymous': is_anonymous,
        'created_at': doubt['created_at'].isoformat()
    }, room=session_id)
    
    return jsonify({'message': 'Doubt submitted successfully'}), 201

@app.route('/api/doubts/upvote', methods=['POST'])
def upvote_doubt():
    data = request.get_json()
    doubt_id = data.get('doubt_id')
    student_id = data.get('student_id')
    
    # Check if student already upvoted
    doubt = doubts_collection.find_one({'_id': ObjectId(doubt_id)})
    if not doubt:
        return jsonify({'error': 'Doubt not found'}), 404
    
    if student_id in doubt.get('upvoted_by', []):
        return jsonify({'error': 'Already upvoted'}), 400
    
    doubts_collection.update_one(
        {'_id': ObjectId(doubt_id)},
        {
            '$inc': {'upvotes': 1},
            '$push': {'upvoted_by': student_id}
        }
    )
    
    return jsonify({'message': 'Doubt upvoted successfully'}), 200

@app.route('/api/doubts/session/<session_id>')
@jwt_required()
def get_session_doubts(session_id):
    doubts = list(doubts_collection.find({'session_id': session_id}).sort('created_at', -1))
    for doubt in doubts:
        doubt['_id'] = str(doubt['_id'])
        doubt['created_at'] = doubt['created_at'].isoformat()
    
    return jsonify(doubts), 200

@app.route('/api/analytics/session/<session_id>')
@jwt_required()
def get_session_analytics(session_id):
    # Get doubts data
    doubts = list(doubts_collection.find({'session_id': session_id}))
    
    # Topic-wise doubt distribution
    topic_counts = {}
    for doubt in doubts:
        topic = doubt.get('topic', 'General')
        topic_counts[topic] = topic_counts.get(topic, 0) + 1
    
    # Participation metrics
    total_students = students_collection.count_documents({'session_id': session_id})
    participating_students = len(set(doubt['student_id'] for doubt in doubts))
    
    # Time-based analysis
    hourly_doubts = {}
    for doubt in doubts:
        hour = doubt['created_at'].hour
        hourly_doubts[hour] = hourly_doubts.get(hour, 0) + 1
    
    analytics = {
        'total_doubts': len(doubts),
        'topic_distribution': topic_counts,
        'participation_rate': (participating_students / total_students * 100) if total_students > 0 else 0,
        'hourly_distribution': hourly_doubts,
        'top_topics': sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    }
    
    return jsonify(analytics), 200

@app.route('/api/analytics/session/<session_id>/ml-insights')
@jwt_required()
def get_ml_insights(session_id):
    doubts = list(doubts_collection.find({'session_id': session_id}))
    
    # Convert ObjectId to string for JSON serialization
    for doubt in doubts:
        doubt['_id'] = str(doubt['_id'])
        doubt['created_at'] = doubt['created_at'].isoformat()
    
    # Get ML insights
    insights = weakness_analyzer.analyze_conceptual_patterns(doubts)
    
    return jsonify(insights), 200

@app.route('/api/intervention/baseline', methods=['POST'])
@jwt_required()
def set_baseline():
    data = request.get_json()
    session_id = data.get('session_id')
    metrics = data.get('metrics')
    
    intervention_tracker.set_baseline(session_id, metrics)
    
    return jsonify({'message': 'Baseline set successfully'}), 200

@app.route('/api/intervention/progress', methods=['POST'])
@jwt_required()
def track_progress():
    data = request.get_json()
    session_id = data.get('session_id')
    week_number = data.get('week_number')
    metrics = data.get('metrics')
    
    intervention_tracker.track_progress(session_id, week_number, metrics)
    
    return jsonify({'message': 'Progress tracked successfully'}), 200

@app.route('/api/intervention/report/<session_id>')
@jwt_required()
def get_progress_report(session_id):
    report = intervention_tracker.generate_progress_report(session_id)
    
    return jsonify(report), 200

@app.route('/api/topics')
def get_topics():
    grade = request.args.get('grade')
    subject = request.args.get('subject')
    
    query = {}
    if grade:
        query['grade'] = grade
    if subject:
        query['subject'] = subject
    
    topics = list(topics_collection.find(query))
    for topic in topics:
        topic['_id'] = str(topic['_id'])
    
    return jsonify(topics), 200

@socketio.on('join_session')
def on_join_session(data):
    session_id = data['session_id']
    join_room(session_id)
    emit('joined_session', {'session_id': session_id})

if __name__ == '__main__':
    initialize_database()
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
