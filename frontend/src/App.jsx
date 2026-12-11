import { useState } from "react";

export default function App() {
  const [file, setFile] = useState(null);
  const [pageUrl, setPageUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  function handleFileChange(selected) {
    if (!selected) return;
    setFile(selected);
    setResult(null);
    setError("");
  }

  function handleDrop(e) {
    e.preventDefault();
    const dropped = e.dataTransfer.files?.[0];
    if (dropped && dropped.type.startsWith("image/")) {
      handleFileChange(dropped);
    }
  }

  async function handleAnalyze(e) {
    e.preventDefault();
    if (!file) {
      setError("Please upload an interface screenshot first.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const formData = new FormData();
      formData.append("screenshot", file);
      if (pageUrl.trim()) {
        formData.append("url", pageUrl.trim());
      }

      const response = await fetch("/api/evaluate", {
        method: "POST",
        body: formData
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || "Evaluation failed");
      }
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  const issues = result?.report?.issues || [];

  return (
    <div className="page">
      <header className="topbar">
        <div>
          <h1>Agentic Usability Evaluator</h1>
          <p>Upload a UI screenshot to see usability errors.</p>
        </div>
      </header>

      <section className="card">
        <form onSubmit={handleAnalyze} className="upload-form">
          <div
            className="dropzone"
            onDragOver={(e) => e.preventDefault()}
            onDrop={handleDrop}
          >
            <input
              id="file-input"
              type="file"
              accept="image/*"
              onChange={(e) => handleFileChange(e.target.files?.[0])}
            />
            <label htmlFor="file-input" className="dropzone-label">
              {file ? (
                <span>Selected: <strong>{file.name}</strong></span>
              ) : (
                <span>Drop a screenshot here or click to browse (PNG, JPG)</span>
              )}
            </label>
          </div>

          <div className="url-row">
            <input
              type="url"
              placeholder="Optional URL (e.g. http://localhost:3000)"
              value={pageUrl}
              onChange={(e) => setPageUrl(e.target.value)}
            />
            <button type="submit" className="btn-primary" disabled={loading || !file}>
              {loading ? "Analyzing..." : "Evaluate Interface"}
            </button>
          </div>
          {error && <div className="error-banner">{error}</div>}
        </form>
      </section>

      {result && (
        <main className="results-grid">
          <section className="card summary-row">
            <div className="stat">
              <span className="stat-value">{result.report.summary.total}</span>
              <span className="stat-label">Total Errors</span>
            </div>
            <div className="stat high">
              <span className="stat-value">{result.report.summary.high}</span>
              <span className="stat-label">High</span>
            </div>
            <div className="stat medium">
              <span className="stat-value">{result.report.summary.medium}</span>
              <span className="stat-label">Medium</span>
            </div>
            <div className="stat low">
              <span className="stat-value">{result.report.summary.low}</span>
              <span className="stat-label">Low</span>
            </div>
          </section>

          <section className="two-col">
            <div className="card">
              <h2>Detected Regions</h2>
              <div className="image-box" style={{ marginTop: "12px" }}>
                <img src={result.annotatedImage} alt="Evaluated interface" />
              </div>
            </div>

            <div className="card">
              <h2>Agents</h2>
              <ul className="trace-list">
                {result.trace.map((step) => (
                  <li key={step.agent} className="trace-item">
                    <strong>{step.agent}</strong>
                    <p>{step.summary}</p>
                  </li>
                ))}
              </ul>
            </div>
          </section>

          <section className="card">
            <h2>Errors Found</h2>
            {issues.length === 0 ? (
              <p className="muted">No usability errors found.</p>
            ) : (
              <div className="issues-list" style={{ marginTop: "12px" }}>
                {issues.map((issue) => (
                  <article key={issue.id} className="issue-card">
                    <div className="issue-head">
                      <div className="issue-title">
                        <span className="issue-id">{issue.id}</span>
                        <h3>{issue.claim}</h3>
                      </div>
                      <div className="badges">
                        <span className={`badge severity-${issue.severity.toLowerCase()}`}>
                          {issue.severity}
                        </span>
                        <span className={`badge status-${issue.status === "verified" ? "verified" : "possible"}`}>
                          {issue.status}
                        </span>
                      </div>
                    </div>
                    <p><strong>Evidence:</strong> {issue.evidence}</p>
                    <p><strong>Fix:</strong> {issue.recommendation}</p>
                  </article>
                ))}
              </div>
            )}
          </section>
        </main>
      )}
    </div>
  );
}
