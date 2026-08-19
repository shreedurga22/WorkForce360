import { useEffect, useState } from "react";
import AppShell from "../components/AppShell";
import client from "../api/client";

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    client
      .get("/dashboard/stats")
      .then((res) => setStats(res.data))
      .catch(() => setError("Couldn't load dashboard stats."));
  }, []);

  const cards = stats
    ? [
        { label: "Total employees", value: stats.total_employees, tone: "default" },
        { label: "Active employees", value: stats.active_employees, tone: "default" },
        { label: "Present today", value: stats.present_today, tone: "success" },
        { label: "Absent today", value: stats.absent_today, tone: "danger" },
      ]
    : [];

  return (
    <AppShell title="Workforce Overview">
      {error && <div className="banner-error">{error}</div>}

      <div className="stat-grid">
        {cards.map((c) => (
          <div key={c.label} className={`stat-card tone-${c.tone}`}>
            <div className="stat-value">{c.value ?? "—"}</div>
            <div className="stat-label">{c.label}</div>
          </div>
        ))}
      </div>

      <div className="panel">
        <h2>Workforce distribution by department</h2>
        {!stats ? (
          <p className="muted">Loading…</p>
        ) : stats.department_wise_count.length === 0 ? (
          <p className="muted">No employees added yet.</p>
        ) : (
          <div className="dept-bars">
            {stats.department_wise_count.map((d) => {
              const max = Math.max(...stats.department_wise_count.map((x) => x.count), 1);
              return (
                <div key={d.department} className="dept-bar-row">
                  <span className="dept-bar-label">{d.department}</span>
                  <div className="dept-bar-track">
                    <div
                      className="dept-bar-fill"
                      style={{ width: `${(d.count / max) * 100}%` }}
                    />
                  </div>
                  <span className="dept-bar-count">{d.count}</span>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </AppShell>
  );
}
