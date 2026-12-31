
import { useEffect, useState } from "react";
import { AlertCircle, CheckCircle, Info, Activity } from "lucide-react";

// The backend API address.
const API_URL = "http://127.0.0.1:8000";

function DataQuality() {
  // Store the diagnostics returned by the backend.
  const [diagnostics, setDiagnostics] = useState(null);

  // Track loading and error states for the API request.
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Fetch data quality diagnostics when the component loads.
  useEffect(() => {
    async function fetchDiagnostics() {
      try {
        const response = await fetch(`${API_URL}/api/diagnostics`);

        if (!response.ok) {
          throw new Error("Failed to fetch data quality diagnostics.");
        }

        const data = await response.json();
        setDiagnostics(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }

    fetchDiagnostics();
  }, []);

  // Show a loading message while waiting for the backend.
  if (loading) {
    return <p>Loading data quality diagnostics...</p>;
  }

  // Show an error if the API request fails.
  if (error) {
    return <p className="error-message">{error}</p>;
  }

  // Separate issues by severity for the dashboard summary.
  const warnings = diagnostics.issues.filter(
    (issue) => issue.severity === "warning"
  );

  const informationalIssues = diagnostics.issues.filter(
    (issue) => issue.severity === "info"
  );

  return (
    <section className="data-quality-section">
      {/* Section heading */}
      <div className="data-quality-heading">
        <div>
          <h2>Data Quality Monitoring</h2>
          <p>Monitor tracking issues and campaign data health.</p>
        </div>

        <span className="data-quality-status">
          {diagnostics.total_issues === 0
            ? "All checks passed"
            : `${diagnostics.total_issues} issue(s) found`}
        </span>
      </div>

      {/* Summary metrics */}
      <div className="data-quality-metrics">
        <div className="data-quality-card">
          <div className="data-quality-card-top">
            <span>Events checked</span>
            <Activity size={19} />
          </div>
          <h3>{diagnostics.events_checked}</h3>
          <p>Total advertising events reviewed</p>
        </div>

        <div className="data-quality-card">
          <div className="data-quality-card-top">
            <span>Campaigns checked</span>
            <CheckCircle size={19} />
          </div>
          <h3>{diagnostics.campaigns_checked}</h3>
          <p>Total campaigns reviewed</p>
        </div>

        <div className="data-quality-card">
          <div className="data-quality-card-top">
            <span>Warnings</span>
            <AlertCircle size={19} />
          </div>
          <h3>{warnings.length}</h3>
          <p>Issues requiring attention</p>
        </div>

        <div className="data-quality-card">
          <div className="data-quality-card-top">
            <span>Informational issues</span>
            <Info size={19} />
          </div>
          <h3>{informationalIssues.length}</h3>
          <p>Items worth reviewing</p>
        </div>
      </div>

      {/* Display individual diagnostics */}
      <div className="issues-card">
        <div className="issues-header">
          <h3>Detected Issues</h3>
          <span>{diagnostics.total_issues} total</span>
        </div>

        {diagnostics.issues.length === 0 ? (
          <div className="no-issues">
            <CheckCircle size={22} />
            <p>No data quality issues detected.</p>
          </div>
        ) : (
          <div className="issues-list">
            {diagnostics.issues.map((issue, index) => (
              <div className="issue-item" key={`${issue.issue_type}-${index}`}>
                <div className="issue-icon">
                  {issue.severity === "warning" ? (
                    <AlertCircle size={20} />
                  ) : (
                    <Info size={20} />
                  )}
                </div>

                <div className="issue-content">
                  <strong>
                    {issue.issue_type.replaceAll("_", " ")}
                  </strong>
                  <p>{issue.message}</p>
                  {issue.campaign_id !== null && (
                    <span>Campaign ID: {issue.campaign_id}</span>
                  )}
                  {issue.event_id !== null && (
                    <span>Event ID: {issue.event_id}</span>
                  )}
                </div>

                <span className={`issue-severity ${issue.severity}`}>
                  {issue.severity}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}

export default DataQuality;
