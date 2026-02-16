import { useEffect, useState } from 'react'
import './Dashboard.css'

interface Stats {
    totalPatients: number
    activeAlerts: number
    avgHealthScore: number
    criticalCases: number
}

export default function Dashboard() {
    const [stats, setStats] = useState<Stats>({
        totalPatients: 1247,
        activeAlerts: 23,
        avgHealthScore: 87.5,
        criticalCases: 5
    })

    const recentAlerts = [
        { id: 1, patient: 'John Doe', condition: 'Elevated Heart Rate', severity: 'high', time: '5 min ago' },
        { id: 2, patient: 'Sarah Smith', condition: 'Low Blood Oxygen', severity: 'critical', time: '12 min ago' },
        { id: 3, patient: 'Mike Johnson', condition: 'Irregular Blood Pressure', severity: 'medium', time: '1 hour ago' },
    ]

    return (
        <div className="dashboard">
            <header className="dashboard-header">
                <h1>Dashboard</h1>
                <p>Welcome to HealthIntelligence AI Platform</p>
            </header>

            <div className="stats-grid">
                <div className="stat-card">
                    <div className="stat-icon">👥</div>
                    <div className="stat-content">
                        <h3>Total Patients</h3>
                        <p className="stat-value">{stats.totalPatients}</p>
                    </div>
                </div>

                <div className="stat-card">
                    <div className="stat-icon">🔔</div>
                    <div className="stat-content">
                        <h3>Active Alerts</h3>
                        <p className="stat-value">{stats.activeAlerts}</p>
                    </div>
                </div>

                <div className="stat-card">
                    <div className="stat-icon">📊</div>
                    <div className="stat-content">
                        <h3>Avg Health Score</h3>
                        <p className="stat-value">{stats.avgHealthScore}%</p>
                    </div>
                </div>

                <div className="stat-card critical">
                    <div className="stat-icon">⚠️</div>
                    <div className="stat-content">
                        <h3>Critical Cases</h3>
                        <p className="stat-value">{stats.criticalCases}</p>
                    </div>
                </div>
            </div>

            <div className="alerts-section">
                <h2>Recent Alerts</h2>
                <div className="alerts-list">
                    {recentAlerts.map(alert => (
                        <div key={alert.id} className={`alert-item severity-${alert.severity}`}>
                            <div className="alert-patient">{alert.patient}</div>
                            <div className="alert-condition">{alert.condition}</div>
                            <div className="alert-time">{alert.time}</div>
                        </div>
                    ))}
                </div>
            </div>

            <div className="quick-actions">
                <h2>Quick Actions</h2>
                <div className="actions-grid">
                    <button className="action-button">
                        <span>➕</span>
                        <span>Add Patient</span>
                    </button>
                    <button className="action-button">
                        <span>📝</span>
                        <span>New Report</span>
                    </button>
                    <button className="action-button">
                        <span>💬</span>
                        <span>AI Chatbot</span>
                    </button>
                    <button className="action-button">
                        <span>📈</span>
                        <span>Analytics</span>
                    </button>
                </div>
            </div>
        </div>
    )
}
