
import { useState } from 'react'
import './App.css'

function App() {
  const [isListening, setIsListening] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [apiStatus, setApiStatus] = useState('SYSTEM READY')

  const handleVoiceToggle = async () => {
    if (isLoading) return

    setIsLoading(true)

    try {
      const endpoint = isListening
        ? 'http://127.0.0.1:8000/api/voice/stop'
        : 'http://127.0.0.1:8000/api/voice/start'

      const response = await fetch(endpoint, {
        method: 'POST',
      })

      if (!response.ok) {
        throw new Error('API request failed')
      }

      const data = await response.json()

      if (
        data.status === 'started' ||
        data.status === 'already_running'
      ) {
        setIsListening(true)
        setApiStatus('LISTENING')
      } else if (data.status === 'stopped') {
        setIsListening(false)
        setApiStatus('SYSTEM READY')
      }
    } catch (error) {
      console.error('Voice API Error:', error)
      setApiStatus('CONNECTION ERROR')
      alert('AKASH AI API connect nahi ho raha. Backend check karo.')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="dashboard">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">A</div>
          <div className="brand-name">
            <h2>AKASH <span>AI</span></h2>
            <small>PERSONAL AI CORE</small>
          </div>
        </div>

        <div className="sidebar-line" />

        <div className="side-label">INTERFACE</div>

        <div className="nav-item active">
          <span className="nav-symbol">◈</span>
          <span>Command Center</span>
        </div>

        <div className="sidebar-bottom">
          <div className="connection-dot" />
          <div>
            <strong>LOCAL SYSTEM</strong>
            <small>Private connection</small>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="eyebrow">PERSONAL VOICE ASSISTANT</p>
            <h1>AKASH <span>AI</span></h1>
          </div>

          <div className="top-status">
            <span className={`status-dot ${isListening ? 'active' : ''}`} />
            <span>{apiStatus}</span>
          </div>
        </header>

        <section className="voice-workspace">
          <div className="core-heading">
            <span className="core-line" />
            <p>{isListening ? 'VOICE MODULE ACTIVE' : 'AI CORE STANDBY'}</p>
            <span className="core-line" />
          </div>

          <div className={`orb-container ${isListening ? 'listening' : ''}`}>
            <div className="orb-grid" />
            <div className="orb-ring ring-outer" />
            <div className="orb-ring ring-middle" />
            <div className="orb-ring ring-inner" />

            <div className="orb">
              <div className="orb-glow" />
              <div className="orb-letter">A</div>
            </div>

            <div className="orb-point point-one" />
            <div className="orb-point point-two" />
            <div className="orb-point point-three" />
          </div>

          <div className="voice-info">
            <h2>
              {isLoading
                ? 'Initializing...'
                : isListening
                  ? 'Listening'
                  : 'Ready'}
            </h2>

            <p>
              {isListening
                ? 'AKASH AI is listening for your command'
                : 'Activate your personal AI assistant'}
            </p>
          </div>

          <button
            className={`voice-button ${isListening ? 'active' : ''}`}
            onClick={handleVoiceToggle}
            disabled={isLoading}
          >
            <span className="button-icon">
              {isLoading ? '◌' : isListening ? '■' : '◉'}
            </span>

            {isLoading
              ? 'PLEASE WAIT'
              : isListening
                ? 'STOP LISTENING'
                : 'ACTIVATE AKASH AI'}
          </button>

          <div className="voice-hint">
            <span>MICROPHONE</span>
            <span className="hint-divider">/</span>
            <span>VOICE CONTROL</span>
            <span className="hint-divider">/</span>
            <span>LOCAL AI</span>
          </div>
        </section>

        <footer className="main-footer">
          <span>AKASH AI <b>v1.0.0</b></span>
          <span className="footer-status">
            <span className="status-dot" />
            SYSTEM ONLINE
          </span>
        </footer>
      </main>
    </div>
  )
}

export default App
