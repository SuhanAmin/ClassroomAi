# ClassroomAi (Lecture Intelligence Platform)

An AI-powered lecture intelligence platform that transcribes, indexes, and transforms classroom lectures and course materials into interactive knowledge bases, structured study guides, quizzes, and conversational AI personas.

---

## 🚀 Key Features

- **Audio Transcription & Processing**: Automated audio transcription powered by OpenAI Whisper.
- **RAG & Semantic Search**: Retrieval-Augmented Generation using FAISS vector store and sentence transformers for context-aware Q&A over lecture content.
- **AI-Generated Study Materials**: Automatically extracts key concepts, structured notes, summaries, and revision flashcards.
- **AI Persona & Voice Synthesis**: Interactive conversational assistant with custom persona profiles and voice cloning support via Fish Audio API.
- **Course & Lecture Management**: Teacher and student roles with class organization, lecture sessions, document uploads, and analytics.
- **Modern Web Interface**: High-performance dashboard built with React 19, Vite, and responsive styling.
- *Roadmap*: Integrated real-time video conferencing for online classrooms (in development).

---

## 🏗️ Architecture & Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.10+)
- **Database**: PostgreSQL with asyncpg & SQLAlchemy ORM
- **Migrations**: Alembic
- **Vector Search**: FAISS (`all-MiniLM-L6-v2` embeddings)
- **AI Services**: OpenAI API, Whisper, Fish Audio API
- **Task Queue / Cache**: Redis

### Frontend
- **Framework**: React 19 with Vite
- **Routing**: React Router DOM
- **Icons**: Lucide React
- **Markdown Rendering**: React Markdown

---

## 📂 Project Structure

```text
ClassroomAi/
├── backend/
│   ├── alembic/                # Database migrations
│   ├── app/
│   │   ├── ai/                 # Transcription, RAG, embeddings & voice cloning
│   │   ├── api/routes/         # FastAPI endpoints (auth, classes, lectures, chat, etc.)
│   │   ├── core/               # Configuration, security & database setup
│   │   ├── models/             # SQLAlchemy database models
│   │   ├── repositories/       # Data access layer
│   │   ├── schemas/            # Pydantic schemas
│   │   ├── services/           # Business logic
│   │   ├── storage/            # File storage managers
│   │   └── workers/            # Async processing pipelines
│   ├── storage/                # Local data storage directories
│   ├── .env.example            # Environment variables template
│   ├── alembic.ini             # Alembic configuration
│   ├── requirements.txt        # Python dependencies
│   └── main.py                 # Application entry point
├── frontend/
│   ├── public/                 # Static assets & icons
│   ├── src/
│   │   ├── api/                # Axios API client modules
│   │   ├── context/            # Authentication & application state
│   │   ├── layouts/            # Dashboard & page layout components
│   │   ├── pages/              # View pages (Lectures, Classes, Chat, Notes, etc.)
│   │   ├── router/             # App routing definitions
│   │   ├── App.jsx             # Root component
│   │   └── main.jsx            # Entry point
│   ├── package.json
│   └── vite.config.js
├── .gitignore                  # Git ignore rules
└── README.md
```

---

## ⚙️ Setup and Installation

### 1. Prerequisites
- Python 3.10+
- Node.js 18+ and npm
- PostgreSQL database
- Redis server (optional for async caching/tasks)

---

### 2. Backend Setup

1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables:
   ```bash
   cp .env.example .env
   ```
   Update `.env` with your database credentials and API keys (e.g., `OPENAI_API_KEY`, `FISH_AUDIO_API_KEY`).

5. Run database migrations:
   ```bash
   alembic upgrade head
   ```

6. Start the backend development server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   API interactive docs will be available at: `http://localhost:8000/api/docs`.

---

### 3. Frontend Setup

1. Navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the frontend development server:
   ```bash
   npm run dev
   ```
   The web application will be accessible at: `http://localhost:5173`.

---

## 🔒 Security & Privacy Notice

Sensitive files such as `.env`, production secret keys, and local generated runtime files are strictly excluded from version control. Never commit live credentials or sensitive materials to public repositories.
