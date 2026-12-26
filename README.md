# 🏏 Krikbuzz Live

## AI-Powered Live Cricket Match Centre

Krikbuzz Live is a full-stack cricket match centre developed using React, FastAPI, SQLite, WebSockets and Google Gemini AI.

The application provides cricket fans with a simulated live scoreboard, ball-by-ball commentary, match predictions, leaderboard, fan chat and AI-powered match questions.

## Features

- User Signup and Login
- JWT Authentication
- Match Creation and Management
- Live Cricket Scoreboard
- Ball-by-Ball Feed
- WebSocket Connectivity
- Match Predictions
- Leaderboard
- Fan Chat
- AI Chat Moderation
- Ask the Match using Gemini AI
- AI-Generated Cricket Commentary

## Technology Stack

### Frontend
- React
- JavaScript
- HTML
- CSS
- Vite

### Backend
- Python
- FastAPI
- SQLite
- WebSockets
- JWT Authentication

### AI Integration
- Google Gemini API
- AI Commentary
- AI Match Q&A
- Chat Moderation

## Project Structure

```text
Krikbuzz-Live/
│
├── backend/
│   ├── ask_routes.py
│   ├── auth.py
│   ├── auth_routes.py
│   ├── ball_routes.py
│   ├── chat_routes.py
│   ├── commentary.py
│   ├── database.py
│   ├── main.py
│   ├── match_routes.py
│   ├── prediction_routes.py
│   ├── simulator.py
│   ├── websocket_manager.py
│   └── websocket_routes.py
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   ├── package.json
│   └── index.html
│
├── .gitignore
├── README.md
└── ARCHITECTURE.md