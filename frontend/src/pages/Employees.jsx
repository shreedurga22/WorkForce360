import { useEffect, useState, useCallback } from "react";
import AppShell from "../components/AppShell";
import client from "../api/client";

const emptyForm = {
  employee_code: "",
  name: "",
  email: "",
  mobile_number: "",
  department: "",
  designation: "",
  status: "Active",
};

const validMobileNumber = (value) => /^[6-9][0-9]{9}$/.test(value);

export default function Employees() {
  const [employees, setEmployees] = useState([]);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(1);
  const [search, setSearch] = useState("");
  const [department, setDepartment] = useState("");
  const [status, setStatus] = useState("");
  const [sortBy, setSortBy] = useState("id");
  const [sortOrder, setSortOrder] = useState("desc");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(emptyForm);
  const [editingId, setEditingId] = useState(null);
  const [formError, setFormError] = useState("");
  const [mobileError, setMobileError] = useState("");
  const [selectedEmployee, setSelectedEmployee] = useState(null);

  const fetchEmployees = useCallback(() => {
    setLoading(true);
    client
      .get("/employees", { params: { page, per_page: 8, search, department, status, sort_by: sortBy, sort_order: sortOrder } })
      .then((res) => {
        setEmployees(res.data.employees);
        setPages(res.data.pages || 1);
      })
      .catch(() => setError("Couldn't load employees."))
      .finally(() => setLoading(false));
  }, [page, search, department, status, sortBy, sortOrder]);

  useEffect(() => {
    fetchEmployees();
  }, [fetchEmployees]);

  const openAddForm = () => {
    setForm(emptyForm);
    setEditingId(null);
    setFormError("");
    setMobileError("");
    setShowForm(true);
  };

  const openEditForm = (emp) => {
    setForm({ ...emp });
    setEditingId(emp.id);
    setFormError("");
    setMobileError("");
    setShowForm(true);
  };

  const handleFormChange = (e) => {
    const { name, value } = e.target;
    setForm({ ...form, [name]: value });
    if (name === "mobile_number") {
      setMobileError(value && !validMobileNumber(value) ? "Enter a valid 10-digit mobile number." : "");
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setFormError("");
    if (!validMobileNumber(form.mobile_number)) {
      setMobileError("Enter a valid 10-digit mobile number.");
      return;
    }
    setMobileError("");
    try {
      if (editingId) {
        await client.put(`/employees/${editingId}`, form);
      } else {
        await client.post("/employees", form);
      }
      setShowForm(false);
      fetchEmployees();
    } catch (err) {
      setFormError(err.response?.data?.error || "Couldn't save employee.");
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Deactivate this employee? Their attendance history will be preserved.")) return;
    try {
      await client.delete(`/employees/${id}`);
      fetchEmployees();
    } catch {
      setError("Couldn't delete employee.");
    }
  };

  return (
    <AppShell title="Workforce">
      <div className="toolbar">
        <input
          type="text"
          className="search-input"
          placeholder="Search by name, code, or email…"
          value={search}
          onChange={(e) => {
            setSearch(e.target.value);
            setPage(1);
          }}
        />
        <input
          type="text"
          className="filter-input"
          placeholder="Filter by department"
          value={department}
          onChange={(e) => {
            setDepartment(e.target.value);
            setPage(1);
          }}
        />
        <select
          className="filter-input"
          value={status}
          onChange={(e) => {
            setStatus(e.target.value);
            setPage(1);
          }}
          aria-label="Filter by status"
        >
          <option value="">All statuses</option>
          <option value="Active">Active</option>
          <option value="Inactive">Inactive</option>
        </select>
        <select className="filter-input" value={sortBy} onChange={(e) => setSortBy(e.target.value)} aria-label="Sort employees by">
          <option value="id">Sort: newest</option>
          <option value="name">Sort: name</option>
          <option value="department">Sort: department</option>
          <option value="status">Sort: status</option>
        </select>
        <button
          className="btn-secondary sort-direction"
          type="button"
          onClick={() => setSortOrder((order) => order === "asc" ? "desc" : "asc")}
          title="Toggle sort direction"
        >
          {sortOrder === "asc" ? "A-Z" : "Z-A"}
        </button>
        <button className="btn-primary" onClick={openAddForm}>
          + Add employee
        </button>
      </div>

      {error && <div className="banner-error">{error}</div>}

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Code</th>
              <th>Name</th>
              <th>Email</th>
              <th>Department</th>
              <th>Designation</th>
              <th>Status</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr>
                <td colSpan={7} className="muted">Loading…</td>
              </tr>
            ) : employees.length === 0 ? (
              <tr>
                <td colSpan={7} className="muted">No employees found.</td>
              </tr>
            ) : (
              employees.map((emp) => (
                <tr key={emp.id}>
                  <td>{emp.employee_code}</td>
                  <td>{emp.name}</td>
                  <td>{emp.email}</td>
                  <td>{emp.department}</td>
                  <td>{emp.designation}</td>
                  <td>
                    <span className={`badge ${emp.status === "Active" ? "badge-success" : "badge-muted"}`}>
                      {emp.status}
                    </span>
                  </td>
                  <td className="row-actions">
                    <button className="link-btn" onClick={() => setSelectedEmployee(emp)}>View</button>
                    <button className="link-btn" onClick={() => openEditForm(emp)}>Edit</button>
                    {emp.status === "Active" && (
                      <button className="link-btn danger" onClick={() => handleDelete(emp.id)}>Deactivate</button>
                    )}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {pages > 1 && (
        <div className="pagination">
          <button disabled={page === 1} onClick={() => setPage((p) => p - 1)}>Previous</button>
          <span>Page {page} of {pages}</span>
          <button disabled={page === pages} onClick={() => setPage((p) => p + 1)}>Next</button>
        </div>
      )}

      {showForm && (
        <div className="modal-backdrop" onClick={() => setShowForm(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h2>{editingId ? "Edit employee" : "Add employee"}</h2>
            <form onSubmit={handleSubmit} className="modal-form">
              <label>
                Employee code
                <input name="employee_code" value={form.employee_code} onChange={handleFormChange} required disabled={!!editingId} />
              </label>
              <label>
                Name
                <input name="name" value={form.name} onChange={handleFormChange} required />
              </label>
              <label>
                Email
                <input name="email" type="email" value={form.email} onChange={handleFormChange} required />
              </label>
              <label>
                Mobile number
                <input
                  name="mobile_number"
                  type="tel"
                  inputMode="numeric"
                  value={form.mobile_number}
                  onChange={handleFormChange}
                  pattern="[6-9][0-9]{9}"
                  aria-invalid={!!mobileError}
                  aria-describedby={mobileError ? "mobile-number-error" : undefined}
                  required
                />
                {mobileError && <span id="mobile-number-error" className="field-error">{mobileError}</span>}
              </label>
              <label>
                Department
                <input name="department" value={form.department} onChange={handleFormChange} required />
              </label>
              <label>
                Designation
                <input name="designation" value={form.designation} onChange={handleFormChange} required />
              </label>
              <label>
                Status
                <select name="status" value={form.status} onChange={handleFormChange}>
                  <option value="Active">Active</option>
                  <option value="Inactive">Inactive</option>
                </select>
              </label>

              {formError && <div className="form-error">{formError}</div>}

              <div className="modal-actions">
                <button type="button" className="btn-secondary" onClick={() => setShowForm(false)}>
                  Cancel
                </button>
                <button type="submit" className="btn-primary">
                  {editingId ? "Save changes" : "Add employee"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {selectedEmployee && (
        <div className="modal-backdrop" onClick={() => setSelectedEmployee(null)}>
          <div className="modal details-modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-heading">
              <div>
                <p className="eyebrow">Employee profile</p>
                <h2>{selectedEmployee.name}</h2>
              </div>
              <span className={`badge ${selectedEmployee.status === "Active" ? "badge-success" : "badge-muted"}`}>
                {selectedEmployee.status}
              </span>
            </div>
            <dl className="details-grid">
              <div><dt>Employee code</dt><dd>{selectedEmployee.employee_code}</dd></div>
              <div><dt>Department</dt><dd>{selectedEmployee.department}</dd></div>
              <div><dt>Designation</dt><dd>{selectedEmployee.designation}</dd></div>
              <div><dt>Email</dt><dd>{selectedEmployee.email}</dd></div>
              <div><dt>Mobile number</dt><dd>{selectedEmployee.mobile_number}</dd></div>
              <div><dt>Record ID</dt><dd>#{selectedEmployee.id}</dd></div>
            </dl>
            <div className="modal-actions">
              <button type="button" className="btn-secondary" onClick={() => setSelectedEmployee(null)}>Close</button>
              <button type="button" className="btn-primary" onClick={() => {
                setSelectedEmployee(null);
                openEditForm(selectedEmployee);
              }}>Edit employee</button>
            </div>
          </div>
        </div>
      )}
    </AppShell>
  );
}
