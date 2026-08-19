import csv
import io
from datetime import datetime, date
from flask import Blueprint, request, jsonify, Response
from flask_jwt_extended import jwt_required
from models import db, Attendance, Employee

attendance_bp = Blueprint("attendance", __name__, url_prefix="/api/attendance")


def _parse_time(value):
    if not value:
        return None
    return datetime.strptime(value, "%H:%M:%S").time() if len(value) > 5 else datetime.strptime(value, "%H:%M").time()


@attendance_bp.route("", methods=["POST"])
@attendance_bp.route("/mark", methods=["POST"])
@jwt_required()
def mark_attendance():
    """
    Marks (or updates, if already marked for that date) an employee's
    attendance for a given date. Upsert behaviour keeps this idempotent
    if check-in/check-out are called separately during the day.
    """
    data = request.get_json(silent=True) or {}
    employee_id = data.get("employee_id")
    attendance_date_str = data.get("attendance_date")
    status = data.get("status", "Present")

    if not employee_id or not attendance_date_str:
        return jsonify({"error": "employee_id and attendance_date are required"}), 400

    employee = Employee.query.get(employee_id)
    if not employee:
        return jsonify({"error": "employee not found"}), 404
    if employee.status != "Active":
        return jsonify({"error": "inactive employees cannot receive attendance"}), 400

    try:
        attendance_date = datetime.strptime(attendance_date_str, "%Y-%m-%d").date()
        check_in = _parse_time(data.get("check_in_time"))
        check_out = _parse_time(data.get("check_out_time"))
    except (TypeError, ValueError):
        return jsonify({"error": "use valid date (YYYY-MM-DD) and time (HH:MM) values"}), 400

    allowed_statuses = {"Present", "Absent", "Late", "Half-Day", "Leave"}
    if status not in allowed_statuses:
        return jsonify({"error": "invalid attendance status"}), 400
    if check_in and check_out and check_out < check_in:
        return jsonify({"error": "check-out cannot be earlier than check-in"}), 400

    record = Attendance.query.filter_by(
        employee_id=employee_id, attendance_date=attendance_date
    ).first()

    if not record:
        record = Attendance(employee_id=employee_id, attendance_date=attendance_date)
        db.session.add(record)

    record.status = status
    if data.get("check_in_time"):
        record.check_in_time = check_in
    if data.get("check_out_time"):
        record.check_out_time = check_out

    db.session.commit()
    return jsonify(record.to_dict()), 200


@attendance_bp.route("", methods=["GET"])
@jwt_required()
def get_attendance_records():
    """List attendance records, optionally filtered by date or employee."""
    attendance_date_str = request.args.get("date")
    employee_id = request.args.get("employee_id", type=int)
    sort_order = request.args.get("sort_order", "desc").lower()
    page = max(request.args.get("page", 1, type=int) or 1, 1)
    limit = request.args.get("limit", type=int)
    per_page = max(limit or request.args.get("per_page", 20, type=int) or 20, 1)

    query = Attendance.query

    if attendance_date_str:
        query = query.filter_by(attendance_date=datetime.strptime(attendance_date_str, "%Y-%m-%d").date())
    if employee_id:
        query = query.filter_by(employee_id=employee_id)

    date_order = Attendance.attendance_date.asc() if sort_order == "asc" else Attendance.attendance_date.desc()
    paginated = query.order_by(date_order).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return jsonify({
        "records": [r.to_dict() for r in paginated.items],
        "total": paginated.total,
        "page": page,
        "limit": per_page,
        "total_pages": paginated.pages,
        "pages": paginated.pages,
        "sort_order": sort_order if sort_order in {"asc", "desc"} else "desc",
    }), 200


@attendance_bp.route("/export", methods=["GET"])
@jwt_required()
def export_attendance():
    """Export filtered attendance records as a spreadsheet-compatible CSV."""
    attendance_date_str = request.args.get("date")
    employee_id = request.args.get("employee_id", type=int)
    query = Attendance.query

    try:
        if attendance_date_str:
            query = query.filter_by(
                attendance_date=datetime.strptime(attendance_date_str, "%Y-%m-%d").date()
            )
    except ValueError:
        return jsonify({"error": "date must use YYYY-MM-DD format"}), 400

    if employee_id:
        query = query.filter_by(employee_id=employee_id)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Attendance ID", "Employee ID", "Employee Name", "Date", "Check-in", "Check-out", "Status"])
    for record in query.order_by(Attendance.attendance_date.desc()).all():
        writer.writerow([
            record.id,
            record.employee_id,
            record.employee.name if record.employee else "",
            record.attendance_date.isoformat(),
            record.check_in_time.strftime("%H:%M:%S") if record.check_in_time else "",
            record.check_out_time.strftime("%H:%M:%S") if record.check_out_time else "",
            record.status,
        ])

    response = Response(output.getvalue(), mimetype="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=attendance-report.csv"
    return response


@attendance_bp.route("/employee/<int:employee_id>/history", methods=["GET"])
@jwt_required()
def employee_attendance_history(employee_id):
    Employee.query.get_or_404(employee_id)
    records = (
        Attendance.query.filter_by(employee_id=employee_id)
        .order_by(Attendance.attendance_date.desc())
        .all()
    )
    return jsonify({"records": [r.to_dict() for r in records]}), 200


@attendance_bp.route("/summary", methods=["GET"])
@jwt_required()
def attendance_summary():
    """
    Attendance percentage summary per employee, optionally scoped to a
    date range via ?start=YYYY-MM-DD&end=YYYY-MM-DD.
    """
    start = request.args.get("start")
    end = request.args.get("end")

    query = db.session.query(
        Attendance.employee_id,
        db.func.count(Attendance.id).label("total_days"),
        db.func.sum(db.case((Attendance.status == "Present", 1), else_=0)).label("present_days"),
    )

    if start:
        query = query.filter(Attendance.attendance_date >= datetime.strptime(start, "%Y-%m-%d").date())
    if end:
        query = query.filter(Attendance.attendance_date <= datetime.strptime(end, "%Y-%m-%d").date())

    results = query.group_by(Attendance.employee_id).all()

    summary = []
    for row in results:
        employee = Employee.query.get(row.employee_id)
        total = row.total_days or 0
        present = row.present_days or 0
        summary.append({
            "employee_id": row.employee_id,
            "employee_name": employee.name if employee else None,
            "total_days": total,
            "present_days": present,
            "attendance_percentage": round((present / total) * 100, 2) if total else 0,
        })

    return jsonify({"summary": summary}), 200
