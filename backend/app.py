from flask import Flask, jsonify, request
from flask_cors import CORS
import os
from datetime import datetime
from openai import OpenAI
from vector_db import initialize_vector_db, get_vector_db

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize OpenAI client (will be set up when needed)
openai_client = None

# Initialize vector database
vector_db = None

# Sample data for demonstration
students = [
    {"id": 1, "name": "John Doe", "grade": "A", "subject": "Mathematics"},
    {"id": 2, "name": "Jane Smith", "grade": "B+", "subject": "Science"},
    {"id": 3, "name": "Mike Johnson", "grade": "A-", "subject": "English"},
]

subjects = [
    {"id": 1, "name": "Mathematics", "description": "Advanced calculus, algebra, and geometry concepts for comprehensive mathematical understanding.", "studentCount": 45, "difficulty": "Hard"},
    {"id": 2, "name": "Physics", "description": "Classical mechanics, thermodynamics, and quantum physics principles with practical applications.", "studentCount": 32, "difficulty": "Hard"},
    {"id": 3, "name": "Chemistry", "description": "Organic and inorganic chemistry, chemical reactions, and laboratory techniques.", "studentCount": 38, "difficulty": "Medium"},
    {"id": 4, "name": "Biology", "description": "Cell biology, genetics, evolution, and ecology with hands-on laboratory work.", "studentCount": 41, "difficulty": "Medium"},
    {"id": 5, "name": "English Literature", "description": "Classic and contemporary literature analysis, creative writing, and critical thinking.", "studentCount": 28, "difficulty": "Easy"},
    {"id": 6, "name": "Computer Science", "description": "Programming fundamentals, data structures, algorithms, and software development.", "studentCount": 52, "difficulty": "Medium"},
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

@app.route('/api/subjects', methods=['GET'])
def get_subjects():
    """Get all subjects"""
    return jsonify({
        "success": True,
        "data": subjects,
        "count": len(subjects)
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "uptime": "running"
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    """Chat endpoint that sends messages to OpenAI API"""
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({
                "success": False,
                "message": "Message is required"
            }), 400
        
        user_message = data['message']
        
        # Check if OpenAI API key is configured
        api_key = os.environ.get('OPENAI_API_KEY')
        if not api_key:
            return jsonify({
                "success": False,
                "message": "OpenAI API key not configured. Please set the OPENAI_API_KEY environment variable or create a .env file with your API key."
            }), 500
        
        # Initialize OpenAI client if not already done
        global openai_client
        if openai_client is None:
            openai_client = OpenAI(api_key=api_key)
        
        # Create a system prompt for the school AI agent
        system_prompt = """You are a helpful AI assistant for a school management system. 
        You help with student-related questions, educational advice, and school administration tasks.
        Keep your responses concise and helpful. If asked about students, you can reference the sample data:
        - John Doe (Mathematics, Grade A)
        - Jane Smith (Science, Grade B+)
        - Mike Johnson (English, Grade A-)
        """
        
        # Send request to OpenAI using the cheapest model (gpt-3.5-turbo)
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            max_tokens=500,
            temperature=0.7
        )
        
        ai_response = response.choices[0].message.content
        
        return jsonify({
            "success": True,
            "response": ai_response,
            "model": "gpt-3.5-turbo"
        })
        
    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        return jsonify({
            "success": False,
            "message": f"Error processing chat request: {str(e)}"
        }), 500

@app.route('/api/vector-db/initialize', methods=['POST'])
def initialize_vector_database():
    """Initialize the vector database with biology PDFs"""
    try:
        global vector_db
        
        # Get data directory from request or use default
        data = request.get_json() or {}
        data_dir = data.get('data_dir', 'data/biology')
        persist_directory = data.get('persist_directory', 'chroma_db')
        
        # Initialize vector database
        vector_db = initialize_vector_db(data_dir, persist_directory)
        
        return jsonify({
            "success": True,
            "message": "Vector database initialized successfully",
            "data_dir": data_dir,
            "persist_directory": persist_directory
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error initializing vector database: {str(e)}"
        }), 500

@app.route('/api/vector-db/process-pdfs', methods=['POST'])
def process_pdfs():
    """Process all PDF files and add them to the vector database"""
    try:
        global vector_db
        
        if vector_db is None:
            return jsonify({
                "success": False,
                "message": "Vector database not initialized. Please call /api/vector-db/initialize first."
            }), 400
        
        # Process all PDFs
        vector_db.process_all_pdfs()
        
        # Get collection stats
        stats = vector_db.get_collection_stats()
        
        return jsonify({
            "success": True,
            "message": "PDFs processed successfully",
            "stats": stats
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error processing PDFs: {str(e)}"
        }), 500

@app.route('/api/vector-db/search', methods=['POST'])
def search_documents():
    """Search for similar documents in the vector database"""
    try:
        global vector_db
        
        if vector_db is None:
            return jsonify({
                "success": False,
                "message": "Vector database not initialized. Please call /api/vector-db/initialize first."
            }), 400
        
        data = request.get_json()
        if not data or 'query' not in data:
            return jsonify({
                "success": False,
                "message": "Query is required"
            }), 400
        
        query = data['query']
        n_results = data.get('n_results', 5)
        filter_metadata = data.get('filter_metadata')
        
        # Search for similar documents
        results = vector_db.search(query, n_results, filter_metadata)
        
        return jsonify({
            "success": True,
            "query": query,
            "results": results,
            "count": len(results)
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error searching documents: {str(e)}"
        }), 500

@app.route('/api/vector-db/stats', methods=['GET'])
def get_vector_db_stats():
    """Get vector database statistics"""
    try:
        global vector_db
        
        if vector_db is None:
            return jsonify({
                "success": False,
                "message": "Vector database not initialized. Please call /api/vector-db/initialize first."
            }), 400
        
        stats = vector_db.get_collection_stats()
        
        return jsonify({
            "success": True,
            "stats": stats
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error getting stats: {str(e)}"
        }), 500

@app.route('/api/vector-db/reset', methods=['POST'])
def reset_vector_database():
    """Reset the vector database (delete all documents)"""
    try:
        global vector_db
        
        if vector_db is None:
            return jsonify({
                "success": False,
                "message": "Vector database not initialized. Please call /api/vector-db/initialize first."
            }), 400
        
        vector_db.reset_collection()
        
        return jsonify({
            "success": True,
            "message": "Vector database reset successfully"
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error resetting vector database: {str(e)}"
        }), 500

@app.route('/api/chat-with-context', methods=['POST'])
def chat_with_context():
    """Chat endpoint that uses vector database context"""
    try:
        global vector_db, openai_client
        
        if vector_db is None:
            return jsonify({
                "success": False,
                "message": "Vector database not initialized. Please call /api/vector-db/initialize first."
            }), 400
        
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({
                "success": False,
                "message": "Message is required"
            }), 400
        
        user_message = data['message']
        n_context_docs = data.get('n_context_docs', 3)
        
        # Check if OpenAI API key is configured
        api_key = os.environ.get('OPENAI_API_KEY')
        if not api_key:
            return jsonify({
                "success": False,
                "message": "OpenAI API key not configured. Please set the OPENAI_API_KEY environment variable."
            }), 500
        
        # Initialize OpenAI client if not already done
        if openai_client is None:
            openai_client = OpenAI(api_key=api_key)
        
        # Search for relevant documents
        search_results = vector_db.search(user_message, n_results=n_context_docs)
        
        # Build context from search results
        context = ""
        if search_results:
            context = "Relevant Biology Exam Content:\n\n"
            for i, result in enumerate(search_results, 1):
                context += f"Document {i} (Year: {result['metadata'].get('year', 'Unknown')}, Level: {result['metadata'].get('level', 'Unknown')}):\n"
                context += f"{result['text']}\n\n"
        
        # Create enhanced system prompt
        system_prompt = f"""You are a helpful AI assistant specialized in Biology education. You have access to biology exam papers and study materials from various years and levels.

{context}

Use this context to provide accurate, detailed answers about biology concepts, exam questions, and study guidance. If the context doesn't contain relevant information, say so and provide general guidance based on your knowledge.

Keep your responses educational and helpful for students studying biology."""
        
        # Send request to OpenAI
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            max_tokens=1000,
            temperature=0.7
        )
        
        ai_response = response.choices[0].message.content
        
        return jsonify({
            "success": True,
            "response": ai_response,
            "model": "gpt-3.5-turbo",
            "context_documents": len(search_results),
            "context_sources": [
                {
                    "filename": result['metadata'].get('filename', 'Unknown'),
                    "year": result['metadata'].get('year', 'Unknown'),
                    "level": result['metadata'].get('level', 'Unknown')
                }
                for result in search_results
            ]
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error processing chat request: {str(e)}"
        }), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5050))
    debug = os.environ.get('FLASK_ENV') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)
