import { useEffect, useState, useCallback } from "react";
import AppShell from "../components/AppShell";
import client from "../api/client";

function todayStr() {
  return new Date().toISOString().slice(0, 10);
}

export default function Attendance() {
  const [tab, setTab] = useState("mark"); // mark | records | analytics

  return (
    <AppShell title="Attendance Intelligence">
      <div className="tabs">
        <button className={tab === "mark" ? "tab active" : "tab"} onClick={() => setTab("mark")}>
          Mark attendance
        </button>
        <button className={tab === "records" ? "tab active" : "tab"} onClick={() => setTab("records")}>
          Daily records
        </button>
        <button className={tab === "analytics" ? "tab active" : "tab"} onClick={() => setTab("analytics")}>
          Attendance analytics
        </button>
      </div>

      {tab === "mark" && <MarkAttendance />}
      {tab === "records" && <DailyRecords />}
      {tab === "analytics" && <AttendanceAnalytics />}
    </AppShell>
  );
}

function MarkAttendance() {
  const [employees, setEmployees] = useState([]);
  const [employeeId, setEmployeeId] = useState("");
  const [date, setDate] = useState(todayStr());
  const [status, setStatus] = useState("Present");
  const [checkIn, setCheckIn] = useState("");
  const [checkOut, setCheckOut] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    client
      .get("/employees", { params: { per_page: 200 } })
      .then((res) => setEmployees(res.data.employees))
      .catch(() => setError("Couldn't load employees."));
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage("");
    setError("");
    if (!employeeId) {
      setError("Select an employee.");
      return;
    }
    try {
      await client.post("/attendance/mark", {
        employee_id: Number(employeeId),
        attendance_date: date,
        status,
        check_in_time: checkIn || undefined,
        check_out_time: checkOut || undefined,
      });
      setMessage("Attendance recorded.");
      setCheckIn("");
      setCheckOut("");
    } catch (err) {
      setError(err.response?.data?.error || "Couldn't record attendance.");
    }
  };

  return (
    <div className="panel">
      <h2>Record attendance</h2>
      <form onSubmit={handleSubmit} className="inline-form">
        <label>
          Employee
          <select value={employeeId} onChange={(e) => setEmployeeId(e.target.value)} required>
            <option value="">Select employee</option>
            {employees.map((emp) => (
              <option key={emp.id} value={emp.id}>
                {emp.employee_code} — {emp.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Date
          <input type="date" value={date} onChange={(e) => setDate(e.target.value)} required />
        </label>
        <label>
          Status
          <select value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="Present">Present</option>
            <option value="Absent">Absent</option>
            <option value="Half-Day">Half-Day</option>
            <option value="Leave">Leave</option>
          </select>
        </label>
        <label>
          Check-in
          <input type="time" value={checkIn} onChange={(e) => setCheckIn(e.target.value)} />
        </label>
        <label>
          Check-out
          <input type="time" value={checkOut} onChange={(e) => setCheckOut(e.target.value)} />
        </label>
        <button type="submit" className="btn-primary">Save attendance</button>
      </form>
      {message && <div className="banner-success">{message}</div>}
      {error && <div className="banner-error">{error}</div>}
      <p className="muted small">
        Marking attendance again for the same employee and date updates that day's record instead of duplicating it.
      </p>
    </div>
  );
}

function DailyRecords() {
  const [date, setDate] = useState(todayStr());
  const [sortOrder, setSortOrder] = useState("desc");
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(1);
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const fetchRecords = useCallback(() => {
    setLoading(true);
    client
      .get("/attendance", { params: { date, page, limit: 10, sort_order: sortOrder } })
      .then((res) => {
        setRecords(res.data.records);
        setPages(res.data.total_pages || 1);
      })
      .catch(() => setError("Couldn't load attendance records."))
      .finally(() => setLoading(false));
  }, [date, page, sortOrder]);

  const exportCsv = async () => {
    const response = await client.get("/attendance/export", {
      params: { date },
      responseType: "blob",
    });
    const url = URL.createObjectURL(response.data);
    const link = document.createElement("a");
    link.href = url;
    link.download = `attendance-${date}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  };

  useEffect(() => {
    fetchRecords();
  }, [fetchRecords]);

  return (
    <div className="panel">
      <div className="panel-header">
        <h2>Records for a date</h2>
        <div className="panel-actions">
          <input type="date" value={date} onChange={(e) => { setDate(e.target.value); setPage(1); }} />
          <button className="btn-secondary" type="button" onClick={() => setSortOrder((order) => order === "asc" ? "desc" : "asc")}>
            {sortOrder === "asc" ? "Oldest first" : "Newest first"}
          </button>
          <button className="btn-secondary" type="button" onClick={exportCsv}>Export CSV</button>
        </div>
      </div>
      {error && <div className="banner-error">{error}</div>}
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Employee</th>
              <th>Status</th>
              <th>Check-in</th>
              <th>Check-out</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan={4} className="muted">Loading…</td></tr>
            ) : records.length === 0 ? (
              <tr><td colSpan={4} className="muted">No records for this date.</td></tr>
            ) : (
              records.map((r) => (
                <tr key={r.id}>
                  <td>{r.employee_name}</td>
                  <td>
                    <span className={`badge ${r.status === "Present" ? "badge-success" : r.status === "Absent" ? "badge-danger" : "badge-muted"}`}>
                      {r.status}
                    </span>
                  </td>
                  <td>{r.check_in_time || "—"}</td>
                  <td>{r.check_out_time || "—"}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
      {pages > 1 && (
        <div className="pagination">
          <button disabled={page === 1} onClick={() => setPage((current) => current - 1)}>Previous</button>
          <span>Page {page} of {pages}</span>
          <button disabled={page === pages} onClick={() => setPage((current) => current + 1)}>Next</button>
        </div>
      )}
    </div>
  );
}

function AttendanceAnalytics() {
  const [summary, setSummary] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    setLoading(true);
    client
      .get("/attendance/summary")
      .then((res) => setSummary(res.data.summary))
      .catch(() => setError("Couldn't load attendance analytics."))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="panel">
      <h2>Attendance percentage by employee</h2>
      {error && <div className="banner-error">{error}</div>}
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Employee</th>
              <th>Days recorded</th>
              <th>Present days</th>
              <th>Attendance %</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan={4} className="muted">Loading…</td></tr>
            ) : summary.length === 0 ? (
              <tr><td colSpan={4} className="muted">No attendance data yet.</td></tr>
            ) : (
              summary.map((s) => (
                <tr key={s.employee_id}>
                  <td>{s.employee_name}</td>
                  <td>{s.total_days}</td>
                  <td>{s.present_days}</td>
                  <td>
                    <div className="pct-cell">
                      <div className="pct-track">
                        <div className="pct-fill" style={{ width: `${s.attendance_percentage}%` }} />
                      </div>
                      <span>{s.attendance_percentage}%</span>
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
