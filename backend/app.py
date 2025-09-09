from flask import Flask, jsonify, request
from flask_cors import CORS
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Sample data for demonstration
students = [
    {"id": 1, "name": "John Doe", "grade": "A", "subject": "Mathematics"},
    {"id": 2, "name": "Jane Smith", "grade": "B+", "subject": "Science"},
    {"id": 3, "name": "Mike Johnson", "grade": "A-", "subject": "English"},
]

@app.route('/')
def home():
    return jsonify({
        "message": "School AI Agent API",
        "version": "1.0.0",
        "status": "running",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/students', methods=['GET'])
def get_students():
    """Get all students"""
    return jsonify({
        "success": True,
        "data": students,
        "count": len(students)
    })

@app.route('/api/students/<int:student_id>', methods=['GET'])
def get_student(student_id):
    """Get a specific student by ID"""
    student = next((s for s in students if s["id"] == student_id), None)
    if student:
        return jsonify({
            "success": True,
            "data": student
        })
    return jsonify({
        "success": False,
        "message": "Student not found"
    }), 404

@app.route('/api/students', methods=['POST'])
def create_student():
    """Create a new student"""
    data = request.get_json()
    
    if not data or not all(key in data for key in ["name", "grade", "subject"]):
        return jsonify({
            "success": False,
            "message": "Missing required fields: name, grade, subject"
        }), 400
    
    new_student = {
        "id": max([s["id"] for s in students]) + 1 if students else 1,
        "name": data["name"],
        "grade": data["grade"],
        "subject": data["subject"]
    }
    
    students.append(new_student)
    
    return jsonify({
        "success": True,
        "data": new_student,
        "message": "Student created successfully"
    }), 201

@app.route('/api/students/<int:student_id>', methods=['PUT'])
def update_student(student_id):
    """Update a student by ID"""
    student = next((s for s in students if s["id"] == student_id), None)
    if not student:
        return jsonify({
            "success": False,
            "message": "Student not found"
        }), 404
    
    data = request.get_json()
    if not data:
        return jsonify({
            "success": False,
            "message": "No data provided"
        }), 400
    
    # Update student fields
    for key, value in data.items():
        if key in student and key != "id":
            student[key] = value
    
    return jsonify({
        "success": True,
        "data": student,
        "message": "Student updated successfully"
    })

@app.route('/api/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    """Delete a student by ID"""
    global students
    student = next((s for s in students if s["id"] == student_id), None)
    if not student:
        return jsonify({
            "success": False,
            "message": "Student not found"
        }), 404
    
    students = [s for s in students if s["id"] != student_id]
    
    return jsonify({
        "success": True,
        "message": "Student deleted successfully"
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "uptime": "running"
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)
