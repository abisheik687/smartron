export default function Patients() {
    const patients = [
        { id: 1, name: 'John Doe', age: 45, condition: 'Diabetes', risk: 'Medium', lastVisit: '2024-02-10' },
        { id: 2, name: 'Sarah Smith', age: 62, condition: 'Hypertension', risk: 'High', lastVisit: '2024-02-12' },
        { id: 3, name: 'Mike Johnson', age: 38, condition: 'Asthma', risk: 'Low', lastVisit: '2024-02-08' },
        { id: 4, name: 'Emily Davis', age: 55, condition: 'Heart Disease', risk: 'High', lastVisit: '2024-02-14' },
        { id: 5, name: 'Robert Wilson', age: 47, condition: 'Obesity', risk: 'Medium', lastVisit: '2024-02-11' },
    ]

    return (
        <div className="patients">
            <header className="page-header">
                <h1>Patients</h1>
                <button className="add-patient-btn">+ Add New Patient</button>
            </header>

            <div className="patients-table-container">
                <table className="patients-table">
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Age</th>
                            <th>Condition</th>
                            <th>Risk Level</th>
                            <th>Last Visit</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {patients.map(patient => (
                            <tr key={patient.id}>
                                <td className="patient-name">{patient.name}</td>
                                <td>{patient.age}</td>
                                <td>{patient.condition}</td>
                                <td>
                                    <span className={`risk-badge risk-${patient.risk.toLowerCase()}`}>
                                        {patient.risk}
                                    </span>
                                </td>
                                <td>{patient.lastVisit}</td>
                                <td>
                                    <div className="action-buttons">
                                        <button className="btn-view">View</button>
                                        <button className="btn-edit">Edit</button>
                                    </div>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            <style>{`
        .patients {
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

        .add-patient-btn {
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
          border: none;
          padding: 12px 24px;
          border-radius: 8px;
          font-size: 14px;
          font-weight: 600;
          cursor: pointer;
          transition: all 0.2s;
        }

        .add-patient-btn:hover {
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
        }

        .patients-table-container {
          background: white;
          border-radius: 12px;
          padding: 24px;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
          overflow-x: auto;
        }

        .patients-table {
          width: 100%;
          border-collapse: collapse;
        }

        .patients-table th {
          text-align: left;
          padding: 12px;
          border-bottom: 2px solid #f0f0f0;
          color: #666;
          font-weight: 600;
          font-size: 14px;
        }

        .patients-table td {
          padding: 16px 12px;
          border-bottom: 1px solid #f0f0f0;
        }

        .patient-name {
          font-weight: 600;
          color: #1a1f36;
        }

        .risk-badge {
          padding: 4px 12px;
          border-radius: 12px;
          font-size: 12px;
          font-weight: 600;
        }

        .risk-low {
          background: #d4edda;
          color: #155724;
        }

        .risk-medium {
          background: # fff3cd;
          color: #856404;
        }

        .risk-high {
          background: #f8d7da;
          color: #721c24;
        }

        .action-buttons {
          display: flex;
          gap: 8px;
        }

        .action-buttons button {
          padding: 6px 12px;
          border-radius: 6px;
          font-size: 12px;
          cursor: pointer;
          transition: background 0.2s;
        }

        .btn-view {
          background: #e3f2fd;
          color: #1976d2;
          border: none;
        }

        .btn-view:hover {
          background: #bbdefb;
        }

        .btn-edit {
          background: #fff3e0;
          color: #e65100;
          border: none;
        }

        .btn-edit:hover {
          background: #ffe0b2;
        }
      `}</style>
        </div>
    )
}
