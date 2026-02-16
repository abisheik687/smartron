export default function Monitoring() {
    return (
        <div className="monitoring">
            <header className="page-header">
                <h1>Real-Time Monitoring</h1>
                <div className="monitoring-status">
                    <span className="status-dot"></span>
                    Live Monitoring Active
                </div>
            </header>

            <div className="monitoring-grid">
                <div className="monitor-card">
                    <h3>❤️ Heart Rate</h3>
                    <div className="vitals-value">
                        <span className="value">72</span>
                        <span className="unit">BPM</span>
                    </div>
                    <div className="vitals-status normal">Normal</div>
                </div>

                <div className="monitor-card">
                    <h3>🌡️ Body Temperature</h3>
                    <div className="vitals-value">
                        <span className="value">36.8</span>
                        <span className="unit">°C</span>
                    </div>
                    <div className="vitals-status normal">Normal</div>
                </div>

                <div className="monitor-card">
                    <h3>💉 Blood Pressure</h3>
                    <div className="vitals-value">
                        <span className="value">120/80</span>
                        <span className="unit">mmHg</span>
                    </div>
                    <div className="vitals-status normal">Normal</div>
                </div>

                <div className="monitor-card alert">
                    <h3>💨 Blood Oxygen</h3>
                    <div className="vitals-value">
                        <span className="value">94</span>
                        <span className="unit">%</span>
                    </div>
                    <div className="vitals-status warning">Low</div>
                </div>
            </div>

            <div className="active-patients">
                <h2>Currently Monitored Patients</h2>
                <div className="patients-grid">
                    <div className="patient-monitor-card">
                        <div className="patient-info">
                            <h4>John Doe</h4>
                            <p>Room 305</p>
                        </div>
                        <div className="patient-vitals-quick">
                            <span>❤️ 75</span>
                            <span>💉 125/82</span>
                            <span>💨 98%</span>
                        </div>
                    </div>

                    <div className="patient-monitor-card">
                        <div className="patient-info">
                            <h4>Sarah Smith</h4>
                            <p>Room 412</p>
                        </div>
                        <div className="patient-vitals-quick">
                            <span>❤️ 68</span>
                            <span>💉 118/76</span>
                            <span className="warning">💨 94%</span>
                        </div>
                    </div>

                    <div className="patient-monitor-card">
                        <div className="patient-info">
                            <h4>Mike Johnson</h4>
                            <p>Room 201</p>
                        </div>
                        <div className="patient-vitals-quick">
                            <span>❤️ 72</span>
                            <span>💉 122/80</span>
                            <span>💨 97%</span>
                        </div>
                    </div>
                </div>
            </div>

            <style>{`
        .monitoring {
          max-width: 1400px;
        }

        .page-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 30px;
        }

        .page-header h1 {
          font-size: 32px;
          color: #1a1f36;
        }

        .monitoring-status {
          display: flex;
          align-items: center;
          gap: 8px;
          padding: 8px 16px;
          background: #d4edda;
          color: #155724;
          border-radius: 8px;
          font-weight: 600;
        }

        .status-dot {
          width: 8px;
          height: 8px;
          background: #28a745;
          border-radius: 50%;
          animation: pulse 2s infinite;
        }

        @keyframes pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.5; }
        }

        .monitoring-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
          gap: 20px;
          margin-bottom: 30px;
        }

        .monitor-card {
          background: white;
          border-radius: 12px;
          padding: 24px;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }

        .monitor-card.alert {
          border-left: 4px solid #ff9800;
        }

        .monitor-card h3 {
          font-size: 16px;
          margin-bottom: 16px;
          color: #666;
        }

        .vitals-value {
          display: flex;
          align-items: baseline;
          gap: 8px;
          margin-bottom: 12px;
        }

        .vitals-value .value {
          font-size: 36px;
          font-weight: 700;
          color: #1a1f36;
        }

        .vitals-value .unit {
          font-size: 16px;
          color: #999;
        }

        .vitals-status {
          display: inline-block;
          padding: 4px 12px;
          border-radius: 12px;
          font-size: 12px;
          font-weight: 600;
        }

        .vitals-status.normal {
          background: #d4edda;
          color: #155724;
        }

        .vitals-status.warning {
          background: #fff3cd;
          color: #856404;
        }

        .active-patients {
          background: white;
          border-radius: 12px;
          padding: 24px;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }

        .active-patients h2 {
          font-size: 20px;
          margin-bottom: 20px;
          color: #1a1f36;
        }

        .patients-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
          gap: 16px;
        }

        .patient-monitor-card {
          background: #f8f9fa;
          border-radius: 8px;
          padding: 16px;
          display: flex;
          justify-content: space-between;
          align-items: center;
        }

        .patient-info h4 {
          font-size: 16px;
          color: #1a1f36;
          margin-bottom: 4px;
        }

        .patient-info p {
          font-size: 14px;
          color: #666;
        }

        .patient-vitals-quick {
          display: flex;
          gap: 12px;
          font-size: 14px;
        }

        .patient-vitals-quick .warning {
          color: #ff9800;
          font-weight: 600;
        }
      `}</style>
        </div>
    )
}
