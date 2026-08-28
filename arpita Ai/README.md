# ⚡ Zeno AI Assistant (v2.0)

A high-performance, responsive, glassmorphic AI assistant web application powered by **Google Gemini 3.5 Flash** with an enterprise-grade modular **Python Flask REST API** backend and a lightweight **Pure Vanilla HTML5/CSS3/JavaScript** frontend.

---

## 📸 Overview & Key Features

- **💎 Gemini 3.5 Flash as Primary LLM**: Configured for `gemini-3.5-flash` with an automated fallback matrix (`gemini-2.5-flash`, `gemini-2.0-flash`, `gemini-1.5-flash`) to ensure zero chat downtime.
- **✨ Pure Vanilla Frontend**: Zero heavy external UI frameworks (no React, Tailwind, or Bootstrap) ensuring ultra-fast load times, glassmorphic glow aesthetics, and smooth 60fps micro-animations.
- **🧠 Intelligent NLP & Intent Pipeline**: Real-time intent detection (Coding, Debugging, Conceptual Explanation, Creative Ideation, Reasoning, Casual Chat) with adaptive system prompts and markdown formatting.
- **🔄 Sliding-Window Conversation Memory**: Efficient multi-turn context budgeting that preserves key recent dialog without exceeding token limits.
- **💻 Syntax-Highlighted Code Fences**: Automatic code block formatting with language identifiers and one-click "Copy Code" with visual feedback.
- **💬 Multi-Chat Persistence**: Local storage chat manager with auto-naming, instant search filtering, rename, delete, clear, and Markdown export.
- **🛡️ Enterprise Flask Architecture**: Application Factory pattern, Blueprints, typed Models, Service layers, structured Logging, and custom Exception Handlers.
- **📱 Responsive Glassmorphic UI**: Desktop, tablet, and mobile off-canvas drawer navigation.

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| **Frontend** | HTML5, Vanilla CSS3 (Custom Design Tokens & Glassmorphism), Vanilla JavaScript (ES6+) |
| **Backend** | Python 3.9+, Flask (Application Factory & Blueprints), Flask-CORS, python-dotenv |
| **AI Engine** | Google Gemini API (`gemini-3.5-flash` with `google-genai` & `google-generativeai`) |
| **Architecture** | Modular REST API (`POST /api/chat`, `GET /api/health`, `GET /api/models`) |
| **Storage** | Client `localStorage` for conversation persistence |

---

## 📁 Project Structure

```text
d:\arpita Ai\
├── .env                              # Environment variables (API keys, models, configs)
├── .env.example                      # Template with Gemini 3.5 Flash & fallback chain
├── .gitignore                        # Git ignore rules for virtualenv, cache, and secrets
├── README.md                         # Project documentation
│
├── backend/
│   ├── app/                          # Core modular application package
│   │   ├── __init__.py               # Flask application factory (create_app) & CORS setup
│   │   ├── config.py                 # Centralized configuration (Base, Dev, Prod, Testing)
│   │   ├── routes/                   # Flask Blueprints
│   │   │   ├── __init__.py
│   │   │   ├── chat_routes.py        # POST /api/chat (validation & NLP pipeline)
│   │   │   ├── health_routes.py      # GET /api/health & GET /api/models
│   │   │   └── static_routes.py      # Static frontend file serving & fallback
│   │   ├── services/                 # Business logic & AI services
│   │   │   ├── __init__.py
│   │   │   ├── gemini_service.py     # Gemini client with fallback chain & token management
│   │   │   └── nlp_service.py        # Intent detection, context window & persona conditioning
│   │   ├── models/                   # Typed data models & schemas
│   │   │   ├── __init__.py
│   │   │   └── chat_models.py        # ChatMessage, ChatRequest, ChatResponse, HealthResponse
│   │   └── utils/                    # Helper utilities
│   │       ├── __init__.py
│   │       ├── logger.py             # Structured logger with color & formatting
│   │       ├── error_handlers.py     # Centralized HTTP & Gemini error handlers
│   │       └── validators.py         # Request payload validation
│   │
│   ├── tests/                        # Automated unit & integration tests
│   │   ├── __init__.py
│   │   ├── test_app.py               # Application factory & health routes
│   │   ├── test_chat.py              # Chat payload validation & error handling
│   │   └── test_nlp.py               # Intent classification & context memory
│   │
│   ├── app.py                        # Backward-compatible entrypoint
│   ├── run.py                        # Dedicated server launcher
│   └── requirements.txt              # Pinned Python dependencies
│
└── frontend/
    ├── index.html                    # Semantic HTML5 layout and modals
    ├── style.css                     # Vanilla CSS3 glassmorphic design system
    └── script.js                     # Vanilla JS controller & markdown parser
```

---

## 🚀 Quickstart & Setup Guide

### 1. Prerequisites
- Python 3.9 or higher installed on your computer.
- A free Google Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey).
- Any modern web browser (Chrome, Edge, Firefox, Safari, Brave).

---

### 2. Configure Environment Variables
Open or create your `.env` file in the project root:

```env
# Google Gemini API Key
GEMINI_API_KEY=AIzaSyYourActualGeminiApiKeyHere12345

# Primary Model
GEMINI_MODEL=gemini-3.5-flash

# Fallback Models (tried automatically if primary encounters 404 or quota issues)
GEMINI_FALLBACK_MODELS=gemini-2.5-flash,gemini-2.0-flash,gemini-1.5-flash

# Generation Parameters & Token Limits
MAX_OUTPUT_TOKENS=8192
TEMPERATURE=0.7
TOP_P=0.95
TOP_K=40

# Server Config
FLASK_ENV=development
PORT=5000
```

---

### 3. Install Dependencies
```bash
pip install -r backend/requirements.txt
```

---

### 4. Start the Flask Backend Server
```bash
python backend/app.py
```
*Alternatively:* `python backend/run.py`

Output:
```text
=================================================================
 🚀 ZENO AI ASSISTANT - FLASK BACKEND SERVER (v2.0)
=================================================================
 • Server URL:      http://127.0.0.1:5000
 • Chat API:        http://127.0.0.1:5000/api/chat
 • Health Check:    http://127.0.0.1:5000/api/health
 • Primary Model:   gemini-3.5-flash
 • Fallback Models: ['gemini-2.5-flash', 'gemini-2.0-flash', 'gemini-1.5-flash']
 • Frontend Folder: .../frontend
=================================================================
```

---

### 5. Access the Frontend
1. **Direct via Backend (Recommended)**: Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.
2. **Standalone / Live Server**: Double-click `frontend/index.html` or run with VS Code Live Server.

---

## 📡 API Reference

### `POST /api/chat`
Send user message and receive AI response.

**Request Payload:**
```json
{
  "message": "Explain WebSockets vs HTTP polling",
  "history": [
    {"role": "user", "text": "Hi"},
    {"role": "model", "text": "Hello! How can I help?"}
  ],
  "system_instruction": "You are an expert architect.",
  "model": "gemini-3.5-flash"
}
```

**Response (200 OK):**
```json
{
  "response": "WebSockets establish a persistent, bi-directional TCP connection...",
  "model": "gemini-3.5-flash",
  "intent": "explanation",
  "usage": {
    "prompt_tokens": 42,
    "candidates_tokens": 180,
    "total_tokens": 222
  }
}
```

---

### `GET /api/health`
Health check and Gemini model status.

**Response (200 OK):**
```json
{
  "status": "online",
  "service": "Zeno AI Assistant Backend",
  "version": "2.0.0",
  "gemini": {
    "configured": true,
    "primary_model": "gemini-3.5-flash",
    "fallback_models": ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"],
    "sdk": "google-genai",
    "api_key_set": true
  }
}
```

---

### `GET /api/models`
Returns active primary and fallback model chain.

---

## 🧪 Running Automated Tests

Run backend tests using Python's built-in unittest runner:
```bash
python -m unittest discover -s backend/tests -p "test_*.py"
```
