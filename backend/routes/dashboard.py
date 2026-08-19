from datetime import date
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from models import db, Employee, Attendance

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@dashboard_bp.route("/stats", methods=["GET"])
@jwt_required()
def dashboard_stats():
    today = date.today()

    total_employees = Employee.query.count()
    active_employees = Employee.query.filter_by(status="Active").count()

    present_today = Attendance.query.filter_by(attendance_date=today, status="Present").count()
    absent_today = Attendance.query.filter_by(attendance_date=today, status="Absent").count()

    department_counts = (
        db.session.query(Employee.department, db.func.count(Employee.id))
        .group_by(Employee.department)
        .all()
    )

    return jsonify({
        "total_employees": total_employees,
        "active_employees": active_employees,
        "present_today": present_today,
        "absent_today": absent_today,
        "department_wise_count": [
            {"department": dept, "count": count} for dept, count in department_counts
        ],
    }), 200
