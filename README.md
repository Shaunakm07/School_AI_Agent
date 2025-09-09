# School AI Agent

A full-stack web application with Next.js frontend and Flask REST API backend for managing school data and AI-powered features.

## 🚀 Tech Stack

- **Frontend**: Next.js 14, TypeScript, Tailwind CSS
- **Backend**: Python Flask, Flask-CORS
- **Development**: Docker, Docker Compose

## 📁 Project Structure

```
School_AI_Agent/
├── frontend/                 # Next.js application
│   ├── src/
│   │   ├── app/             # App Router pages
│   │   └── components/      # React components
│   ├── public/              # Static assets
│   ├── Dockerfile
│   └── package.json
├── backend/                  # Flask API
│   ├── app.py              # Main Flask application
│   ├── config.py           # Configuration settings
│   ├── requirements.txt    # Python dependencies
│   └── Dockerfile
├── docker-compose.yml       # Multi-container setup
├── package.json            # Root package.json for scripts
└── README.md
```

## 🛠️ Getting Started

### Prerequisites

- Node.js 18+ and npm
- Python 3.11+
- OpenAI API Key (for AI chat functionality)
- Docker and Docker Compose (optional)

### Option 1: Local Development

1. **Clone and install dependencies:**
   ```bash
   git clone <your-repo-url>
   cd School_AI_Agent
   npm run install:all
   ```

2. **Set up OpenAI API key:**
   ```bash
   # Copy the example environment file
   cp backend/env.example backend/.env
   
   # Edit backend/.env and add your OpenAI API key
   # OPENAI_API_KEY=your_actual_api_key_here
   ```

3. **Start both frontend and backend:**
   ```bash
   npm run dev
   ```
   
   This will start:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5050

4. **Or run them separately:**
   ```bash
   # Terminal 1 - Backend
   cd backend
   pip install -r requirements.txt
   python app.py

   # Terminal 2 - Frontend
   cd frontend
   npm run dev
   ```

### Option 2: Docker Development

1. **Build and start with Docker Compose:**
   ```bash
   docker-compose up --build
   ```

2. **Access the applications:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5050

## 🔧 Available Scripts

- `npm run dev` - Start both frontend and backend concurrently
- `npm run dev:frontend` - Start only the Next.js frontend
- `npm run dev:backend` - Start only the Flask backend
- `npm run build` - Build the frontend for production
- `npm run install:all` - Install all dependencies (frontend + backend)

## 📡 API Endpoints

The Flask backend provides the following REST API endpoints:

- `GET /` - API health check and info
- `GET /api/students` - Get all students
- `GET /api/students/:id` - Get specific student
- `POST /api/students` - Create new student
- `PUT /api/students/:id` - Update student
- `DELETE /api/students/:id` - Delete student
- `POST /api/chat` - Send message to AI assistant
- `GET /api/health` - Health check

### Example API Usage

```bash
# Get all students
curl http://localhost:5050/api/students

# Create a new student
curl -X POST http://localhost:5050/api/students \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice Johnson", "grade": "A+", "subject": "Computer Science"}'

# Send a message to the AI assistant
curl -X POST http://localhost:5050/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Tell me about the students in the system"}'
```

## 🐳 Docker Commands

```bash
# Build and start all services
docker-compose up --build

# Start in background
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# Rebuild specific service
docker-compose up --build frontend
```

## 🚀 Deployment

### Frontend (Vercel/Netlify)
The Next.js app can be deployed to Vercel, Netlify, or any static hosting service.

### Backend (Heroku/Railway/DigitalOcean)
The Flask API can be deployed to any Python hosting service.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is open source and available under the [MIT License](LICENSE).
