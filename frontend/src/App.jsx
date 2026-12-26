
import { useEffect, useState } from 'react'
import './App.css'

const API = (
  import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
).replace(/\/+$/, '')

const WS_API = API.replace(/^http/, 'ws')

function App() {
  const [matches, setMatches] = useState([])
  const [selectedMatch, setSelectedMatch] = useState(null)
  const [balls, setBalls] = useState([])
  const [connected, setConnected] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  // Authentication
  const [authMode, setAuthMode] = useState('login')
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [authError, setAuthError] = useState('')
  const [token, setToken] = useState(
    localStorage.getItem('token') || ''
  )

  // Predictions
  const [predictionMatchId, setPredictionMatchId] = useState('')
  const [predictedTeam, setPredictedTeam] = useState('')
  const [myPredictions, setMyPredictions] = useState([])
  const [predictionMessage, setPredictionMessage] = useState('')
  const [predictionError, setPredictionError] = useState('')

  // Leaderboard
  const [leaderboard, setLeaderboard] = useState([])

  // Fan Chat
  const [chatMessages, setChatMessages] = useState([])
  const [chatInput, setChatInput] = useState('')
  const [chatError, setChatError] = useState('')
  const [chatMessage, setChatMessage] = useState('')

  // Ask the Match
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [askError, setAskError] = useState('')
  const [asking, setAsking] = useState(false)

  useEffect(() => {
    loadMatches()
    loadLeaderboard()
  }, [])

  useEffect(() => {
    if (token) {
      loadMyPredictions()
    } else {
      setMyPredictions([])
    }
  }, [token])

  useEffect(() => {
    const upcoming = matches.find(m => m.status === 'upcoming')

    if (upcoming) {
      setPredictionMatchId(String(upcoming.id))
      setPredictedTeam(upcoming.team_a)
    } else {
      setPredictionMatchId('')
      setPredictedTeam('')
    }
  }, [matches])

  async function loadMatches() {
    try {
      const response = await fetch(`${API}/api/matches/`)

      if (!response.ok) {
        throw new Error('Could not load matches')
      }

      const data = await response.json()
      setMatches(data)

      if (data.length > 0) {
        const liveMatch = data.find(m => m.status === 'live')
        await selectMatch(liveMatch || data[0])
      }
    } catch (err) {
      setError('Backend connection failed.')
    } finally {
      setLoading(false)
    }
  }

  async function selectMatch(match) {
    setSelectedMatch(match)
    setBalls([])
    setChatMessages([])

    try {
      const response = await fetch(
        `${API}/api/matches/${match.id}/balls`
      )

      if (response.ok) {
        const data = await response.json()
        setBalls(Array.isArray(data) ? data : [])
      }
    } catch (err) {
      console.error('Ball loading error:', err)
    }

    loadChat(match.id)
  }

  // WebSocket live updates
  useEffect(() => {
    if (!selectedMatch) return

    const socket = new WebSocket(
      `${WS_API}/ws/matches/${selectedMatch.id}`
    )

    socket.onopen = () => setConnected(true)
    socket.onclose = () => setConnected(false)
    socket.onerror = () => setConnected(false)

    socket.onmessage = event => {
      try {
        const data = JSON.parse(event.data)

        if (data.type === 'ball_update') {
          setSelectedMatch(previous => {
            if (!previous) return previous

            return {
              ...previous,
              runs: data.score,
              wickets: data.wickets,
              balls: data.ball_number,
              innings: data.innings,
              status: data.status,
              winner_team: data.winner
            }
          })

          setMatches(previous =>
            previous.map(match =>
              match.id === data.match_id
                ? {
                    ...match,
                    runs: data.score,
                    wickets: data.wickets,
                    balls: data.ball_number,
                    innings: data.innings,
                    status: data.status,
                    winner_team: data.winner
                  }
                : match
            )
          )

          setBalls(previous => [
            {
              ball_number: data.ball_number,
              runs: data.runs,
              wicket: data.wicket,
              commentary: data.commentary
            },
            ...previous
          ])
        }
      } catch (err) {
        console.error('WebSocket message error:', err)
      }
    }

    return () => {
      socket.close()
      setConnected(false)
    }
  }, [selectedMatch?.id])

  // Authentication
  async function handleAuth(event) {
    event.preventDefault()
    setAuthError('')

    try {
      const endpoint = authMode === 'login' ? 'login' : 'signup'

      const body = {
        name: username.trim(),
        email: email.trim(),
        password
      }

      const response = await fetch(
        `${API}/api/auth/${endpoint}`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(body)
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Check your details'
        )
      }

      const accessToken = data.access_token || data.token

      if (!accessToken) {
        throw new Error('Token not received')
      }

      localStorage.setItem('token', accessToken)
      setToken(accessToken)
      setPassword('')
      setAuthError('')
    } catch (err) {
      setAuthError(err.message)
    }
  }

  function logout() {
    localStorage.removeItem('token')
    setToken('')
    setUsername('')
    setEmail('')
    setPassword('')
    setAuthError('')
    setAuthMode('login')
  }

  function authHeaders() {
    return {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`
    }
  }

  // Predictions
  async function submitPrediction(event) {
    event.preventDefault()
    setPredictionMessage('')
    setPredictionError('')

    try {
      const response = await fetch(`${API}/api/predictions/`, {
        method: 'POST',
        headers: authHeaders(),
        body: JSON.stringify({
          match_id: Number(predictionMatchId),
          predicted_team: predictedTeam
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Prediction failed')
      }

      setPredictionMessage(data.message)
      loadMyPredictions()
      loadLeaderboard()
    } catch (err) {
      setPredictionError(err.message)
    }
  }

  async function loadMyPredictions() {
    if (!token) return

    try {
      const response = await fetch(
        `${API}/api/predictions/me`,
        {
          headers: {
            Authorization: `Bearer ${token}`
          }
        }
      )

      if (response.ok) {
        const data = await response.json()
        setMyPredictions(data)
      }
    } catch (err) {
      console.error('Predictions loading error:', err)
    }
  }

  // Leaderboard
  async function loadLeaderboard() {
    try {
      const response = await fetch(
        `${API}/api/predictions/leaderboard`
      )

      if (response.ok) {
        const data = await response.json()
        setLeaderboard(data)
      }
    } catch (err) {
      console.error('Leaderboard loading error:', err)
    }
  }

  // Fan Chat
  async function loadChat(matchId) {
    try {
      const response = await fetch(
        `${API}/api/chat/${matchId}`
      )

      if (response.ok) {
        const data = await response.json()
        setChatMessages(
          Array.isArray(data) ? [...data].reverse() : []
        )
      }
    } catch (err) {
      console.error('Chat loading error:', err)
    }
  }

  async function sendChatMessage(event) {
    event.preventDefault()
    setChatError('')
    setChatMessage('')

    if (!selectedMatch || !chatInput.trim()) return

    try {
      const response = await fetch(`${API}/api/chat/`, {
        method: 'POST',
        headers: authHeaders(),
        body: JSON.stringify({
          match_id: selectedMatch.id,
          message: chatInput.trim()
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Message failed')
      }

      setChatInput('')
      setChatMessage('Message sent successfully')
      await loadChat(selectedMatch.id)
    } catch (err) {
      setChatError(err.message)
    }
  }

  // Ask the Match
  async function askMatch(event) {
    event.preventDefault()
    setAskError('')
    setAnswer('')

    if (!selectedMatch || !question.trim()) return

    setAsking(true)

    try {
      const response = await fetch(`${API}/api/ask/`, {
        method: 'POST',
        headers: authHeaders(),
        body: JSON.stringify({
          match_id: selectedMatch.id,
          question: question.trim()
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Question failed')
      }

      setAnswer(data.answer)
    } catch (err) {
      setAskError(err.message)
    } finally {
      setAsking(false)
    }
  }

  const upcomingMatches = matches.filter(
    match => match.status === 'upcoming'
  )

  const predictionMatch = matches.find(
    match => String(match.id) === predictionMatchId
  )

  return (
    <div className="app">

      <header className="header">
        <h1>🏏 Krikbuzz Live</h1>
        <p>Live Cricket Match Centre</p>

        <span className={connected ? 'online' : 'offline'}>
          {connected ? '● Live Connected' : '● Disconnected'}
        </span>
      </header>

      <main className="container">

        {/* LOGIN / SIGNUP */}
        <section className="ball-section">
          {token ? (
            <>
              <h2>Login Successful</h2>
              <button className="match-button" onClick={logout}>
                Logout
              </button>
            </>
          ) : (
            <>
              <h2>
                {authMode === 'login' ? 'Login' : 'Signup'}
              </h2>

              <form onSubmit={handleAuth}>
                <input
                  className="auth-input"
                  placeholder="Name"
                  value={username}
                  onChange={e => setUsername(e.target.value)}
                  required
                />

                <input
                  className="auth-input"
                  type="email"
                  placeholder="Email"
                  value={email}
                  onChange={e => setEmail(e.target.value)}
                  required
                />

                <input
                  className="auth-input"
                  type="password"
                  placeholder="Password"
                  value={password}
                  onChange={e => setPassword(e.target.value)}
                  required
                />

                <button className="match-button" type="submit">
                  {authMode === 'login' ? 'Login' : 'Signup'}
                </button>
              </form>

              {authError && <p className="error">{authError}</p>}

              <button
                className="match-button"
                onClick={() => {
                  setAuthMode(
                    authMode === 'login' ? 'signup' : 'login'
                  )
                  setAuthError('')
                }}
              >
                {authMode === 'login'
                  ? 'Create Account'
                  : 'Already registered? Login'}
              </button>
            </>
          )}
        </section>

        {/* MATCH LIST */}
        <h2>Matches</h2>

        {loading && <p>Loading matches...</p>}
        {error && <p className="error">{error}</p>}

        <div className="match-list">
          {matches.map(match => (
            <button
              key={match.id}
              className="match-button"
              onClick={() => selectMatch(match)}
            >
              {match.team_a} vs {match.team_b}
              <span> {match.status}</span>
            </button>
          ))}
        </div>

        {/* SCOREBOARD */}
        {selectedMatch && (
          <>
            <section className="score-card">
              <h2>
                {selectedMatch.team_a} vs {selectedMatch.team_b}
              </h2>

              <p>{selectedMatch.venue}</p>

              <h1>
                {selectedMatch.runs}/{selectedMatch.wickets}
              </h1>

              <h3>
                Overs: {Math.floor(selectedMatch.balls / 6)}.
                {selectedMatch.balls % 6}
              </h3>

              <p>Innings: {selectedMatch.innings}</p>
              <p>Status: {selectedMatch.status}</p>

              {selectedMatch.winner_team && (
                <p>Winner: {selectedMatch.winner_team}</p>
              )}
            </section>

            {/* BALL COMMENTARY */}
            <section className="ball-section">
              <h2>Ball-by-Ball Commentary</h2>

              {balls.map((ball, index) => (
                <div className="ball-card" key={index}>
                  <strong>Ball {ball.ball_number}</strong>
                  <p>Runs: {ball.runs}</p>
                  <p>
                    {ball.wicket ? 'WICKET!' : 'Runs scored'}
                  </p>
                  <p>{ball.commentary}</p>
                </div>
              ))}
            </section>
          </>
        )}

        {/* PREDICTIONS */}
        {token && (
          <section className="ball-section">
            <h2>🏆 Match Predictions</h2>

            {upcomingMatches.length > 0 ? (
              <form onSubmit={submitPrediction}>
                <select
                  className="auth-input"
                  value={predictionMatchId}
                  onChange={e => {
                    const id = e.target.value
                    setPredictionMatchId(id)

                    const match = matches.find(
                      m => String(m.id) === id
                    )

                    if (match) {
                      setPredictedTeam(match.team_a)
                    }
                  }}
                  required
                >
                  {upcomingMatches.map(match => (
                    <option key={match.id} value={match.id}>
                      {match.team_a} vs {match.team_b}
                    </option>
                  ))}
                </select>

                {predictionMatch && (
                  <select
                    className="auth-input"
                    value={predictedTeam}
                    onChange={e => setPredictedTeam(e.target.value)}
                  >
                    <option value={predictionMatch.team_a}>
                      {predictionMatch.team_a}
                    </option>
                    <option value={predictionMatch.team_b}>
                      {predictionMatch.team_b}
                    </option>
                  </select>
                )}

                <button className="match-button" type="submit">
                  Submit Prediction
                </button>
              </form>
            ) : (
              <p>No upcoming matches available for predictions.</p>
            )}

            {predictionMessage && (
              <p>{predictionMessage}</p>
            )}
            {predictionError && (
              <p className="error">{predictionError}</p>
            )}

            <h3>My Predictions</h3>

            {myPredictions.length === 0 ? (
              <p>No predictions yet.</p>
            ) : (
              myPredictions.map(item => (
                <div className="ball-card" key={item.id}>
                  <p>Match ID: {item.match_id}</p>
                  <p>Predicted Team: {item.predicted_team}</p>
                  <p>Points: {item.points}</p>
                </div>
              ))
            )}
          </section>
        )}

        {/* LEADERBOARD */}
        <section className="ball-section">
          <h2>🥇 Leaderboard</h2>

          <button
            className="match-button"
            onClick={loadLeaderboard}
          >
            Refresh Leaderboard
          </button>

          {leaderboard.length === 0 ? (
            <p>No leaderboard entries yet.</p>
          ) : (
            leaderboard.map((user, index) => (
              <div className="ball-card" key={user.id}>
                <strong>#{index + 1}</strong>
                <p>{user.email}</p>
                <p>Total Points: {user.total_points}</p>
              </div>
            ))
          )}
        </section>

        {/* FAN CHAT */}
        {token && selectedMatch && (
          <section className="ball-section">
            <h2>💬 Fan Chat</h2>

            <button
              className="match-button"
              onClick={() => loadChat(selectedMatch.id)}
            >
              Refresh Chat
            </button>

            {chatMessages.map(message => (
              <div className="ball-card" key={message.id}>
                <strong>{message.username}</strong>
                <p>{message.message}</p>
                <small>{message.created_at}</small>
              </div>
            ))}

            <form onSubmit={sendChatMessage}>
              <input
                className="auth-input"
                placeholder="Write a message..."
                value={chatInput}
                onChange={e => setChatInput(e.target.value)}
                maxLength={500}
                required
              />

              <button className="match-button" type="submit">
                Send Message
              </button>
            </form>

            {chatMessage && <p>{chatMessage}</p>}
            {chatError && <p className="error">{chatError}</p>}
          </section>
        )}

        {/* ASK THE MATCH */}
        {token && selectedMatch && (
          <section className="ball-section">
            <h2>🤖 Ask the Match</h2>

            <form onSubmit={askMatch}>
              <input
                className="auth-input"
                placeholder="Ask something about this match..."
                value={question}
                onChange={e => setQuestion(e.target.value)}
                maxLength={500}
                required
              />

              <button
                className="match-button"
                type="submit"
                disabled={asking}
              >
                {asking ? 'Please wait...' : 'Ask Question'}
              </button>
            </form>

            {answer && (
              <div className="ball-card">
                <strong>AI Answer</strong>
                <p>{answer}</p>
              </div>
            )}

            {askError && <p className="error">{askError}</p>}
          </section>
        )}

      </main>
    </div>
  )
}

export default App