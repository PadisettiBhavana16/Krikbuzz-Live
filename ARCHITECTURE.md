# Krikbuzz Live – System Architecture

## 1. Overview

Krikbuzz Live is a full-stack cricket match centre built with React, FastAPI, SQLite, WebSockets and Google Gemini AI.

The application provides match information, simulated live scores, commentary, predictions, leaderboard, fan chat and AI-powered match questions.

## 2. Technology Stack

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
- JWT Authentication
- WebSockets

### AI
- Google Gemini API

## 3. System Architecture

```text
             USERS
                |
                v
       REACT FRONTEND
                |
        HTTP REST API
                |
                v
        FASTAPI BACKEND
          /     |      \
         /      |       \
        v       v        v
   AUTH API  MATCH API  CHAT API
        |       |        |
        v       v        v
              SQLITE
                |
                v
         MATCH SIMULATOR
                |
                v
          WEBSOCKET HUB
                |
                v
          LIVE FRONTEND

         GEMINI AI SERVICE
          /      |       \
         v       v        v
    COMMENTARY   Q&A   MODERATION
    ## 4. Main Components

### Authentication
- User registration
- User login
- Password hashing
- JWT token generation and verification

### Match Management
- Create cricket matches
- Retrieve match information
- Start simulated matches
- Track match status

### Match Simulator
- Generates simulated cricket deliveries
- Updates runs and wickets
- Stores ball information
- Updates match scores

### WebSocket Manager
- Manages connected clients
- Sends match updates to connected clients
- Supports real-time score communication

### Predictions
- Accepts user match predictions
- Stores prediction information
- Displays user predictions

### Fan Chat
- Saves chat messages
- Retrieves match chat history
- Integrates AI-based moderation

### AI Integration
Google Gemini is used for:
- Cricket commentary generation
- Match-related question answering
- Chat message moderation

## 5. Database

SQLite is used for local persistent storage.

Main data entities include:
- Users
- Matches
- Balls
- Predictions
- Chat Messages

## 6. Data Flow

### Live Match Flow
1. Admin starts a match.
2. Simulator generates cricket deliveries.
3. Ball information is stored in the database.
4. Match score is updated.
5. WebSocket sends updates to connected clients.
6. Frontend displays the latest score and commentary.

### Prediction Flow
1. User selects a match.
2. User submits a prediction.
3. Backend validates and stores the prediction.
4. Frontend displays prediction information.

### Fan Chat Flow
1. User sends a chat message.
2. Backend checks the message through moderation.
3. Allowed messages are stored.
4. Frontend displays chat messages.

### Ask the Match Flow
1. User submits a cricket question.
2. Backend processes the question.
3. Gemini AI generates an answer using available match context.
4. Frontend displays the answer.

## 7. Design Trade-offs

- SQLite provides simple local database management.
- FastAPI provides lightweight REST API development.
- WebSockets support real-time communication.
- React provides a component-based frontend.
- Gemini provides AI-powered cricket interactions.

## 8. Current Limitations

- Match data is simulated, not official real-world cricket data.
- Match simulator currently uses manually started matches.
- Continuous demo-match looping requires further implementation.
- Sequence-based reconnect replay requires further verification.
- Over-wise prediction contract requires further implementation.

## 9. Future Improvements

- Always-live demo match
- Increasing ball sequence numbers
- Reconnection and missed-ball replay
- Over-wise prediction buckets
- Fan chat rate limiting
- Scalable WebSocket infrastructure
- Production database deployment
- Public cloud hosting

## 10. Conclusion

Krikbuzz Live combines full-stack development, real-time communication and generative AI to provide an interactive cricket match centre.