import { useState, FormEvent } from 'react'
import './Login.css'

interface LoginProps {
    onLogin: (token: string) => void
}

export default function Login({ onLogin }: LoginProps) {
    const [email, setEmail] = useState('admin@healthintelligence.com')
    const [password, setPassword] = useState('admin123')
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault()
        setLoading(true)
        setError('')

        try {
            const response = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/auth/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password })
            })

            if (!response.ok) {
                throw new Error('Invalid credentials')
            }

            const data = await response.json()
            onLogin(data.access_token || 'mock-token')
        } catch (err) {
            // If backend is not ready, use mock login for demo
            console.warn('Backend not available, using mock authentication')
            if (email === 'admin@healthintelligence.com' && password === 'admin123') {
                onLogin('mock-token-' + Date.now())
            } else {
                setError('Invalid email or password')
            }
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="login-container">
            <div className="login-card">
                <div className="login-header">
                    <h1>HealthIntelligence AI</h1>
                    <p>AI-Powered Healthcare Platform</p>
                </div>

                <form onSubmit={handleSubmit} className="login-form">
                    <div className="form-group">
                        <label htmlFor="email">Email</label>
                        <input
                            id="email"
                            type="email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            placeholder="admin@healthintelligence.com"
                            required
                        />
                    </div>

                    <div className="form-group">
                        <label htmlFor="password">Password</label>
                        <input
                            id="password"
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            placeholder="admin123"
                            required
                        />
                    </div>

                    {error && <div className="error-message">{error}</div>}

                    <button type="submit" className="login-button" disabled={loading}>
                        {loading ? 'Logging in...' : 'Login'}
                    </button>

                    <div className="demo-credentials">
                        <small>Demo credentials: admin@healthintelligence.com / admin123</small>
                    </div>
                </form>
            </div>
        </div>
    )
}
