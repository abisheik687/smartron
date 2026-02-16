import { ReactNode } from 'react'
import { Link, useLocation } from 'react-router-dom'
import './Layout.css'

interface LayoutProps {
    children: ReactNode
    onLogout: () => void
}

export default function Layout({ children, onLogout }: LayoutProps) {
    const location = useLocation()

    const navItems = [
        { path: '/dashboard', label: 'Dashboard', icon: '📊' },
        { path: '/patients', label: 'Patients', icon: '👥' },
        { path: '/monitoring', label: 'Monitoring', icon: '💓' },
    ]

    return (
        <div className="layout">
            <aside className="sidebar">
                <div className="sidebar-header">
                    <h2>🏥 HealthIntelligence</h2>
                    <p>AI Healthcare Platform</p>
                </div>

                <nav className="sidebar-nav">
                    {navItems.map(item => (
                        <Link
                            key={item.path}
                            to={item.path}
                            className={`nav-item ${location.pathname === item.path ? 'active' : ''}`}
                        >
                            <span className="nav-icon">{item.icon}</span>
                            <span>{item.label}</span>
                        </Link>
                    ))}
                </nav>

                <button onClick={onLogout} className="logout-button">
                    🚪 Logout
                </button>
            </aside>

            <main className="main-content">
                {children}
            </main>
        </div>
    )
}
