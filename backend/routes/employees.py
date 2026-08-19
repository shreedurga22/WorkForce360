from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from models import db, Employee, Attendance

employees_bp = Blueprint("employees", __name__, url_prefix="/api/employees")
MOBILE_NUMBER_ERROR = "Enter a valid 10-digit mobile number."


def _is_valid_mobile_number(value):
    return isinstance(value, str) and len(value) == 10 and value[0] in "6789" and value.isdigit()


@employees_bp.route("", methods=["GET"])
@jwt_required()
def get_employees():
    """List employees with optional search, department filter, and pagination."""
    search = request.args.get("search", "").strip()
    department = request.args.get("department", "").strip()
    status = request.args.get("status", "").strip()
    sort_by = request.args.get("sort_by", "id")
    sort_order = request.args.get("sort_order", "desc").lower()
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)

    query = Employee.query

    if search:
        like = f"%{search}%"
        query = query.filter(
            db.or_(
                Employee.name.ilike(like),
                Employee.employee_code.ilike(like),
                Employee.email.ilike(like),
            )
        )
    if department:
        query = query.filter(Employee.department == department)
    if status:
        query = query.filter(Employee.status == status)

    sort_columns = {
        "id": Employee.id,
        "name": Employee.name,
        "department": Employee.department,
        "status": Employee.status,
        "created_at": Employee.created_at,
    }
    sort_column = sort_columns.get(sort_by, Employee.id)
    order_expression = sort_column.asc() if sort_order == "asc" else sort_column.desc()

    paginated = query.order_by(order_expression).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return jsonify({
        "employees": [e.to_dict() for e in paginated.items],
        "total": paginated.total,
        "page": page,
        "per_page": per_page,
        "pages": paginated.pages,
        "sort_by": sort_by if sort_by in sort_columns else "id",
        "sort_order": sort_order if sort_order in {"asc", "desc"} else "desc",
    }), 200


@employees_bp.route("/<int:employee_id>", methods=["GET"])
@jwt_required()
def get_employee(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    return jsonify(employee.to_dict()), 200


@employees_bp.route("", methods=["POST"])
@jwt_required()
def create_employee():
    data = request.get_json(silent=True) or {}
    required_fields = ["employee_code", "name", "email", "mobile_number", "department", "designation"]
    missing = [f for f in required_fields if not data.get(f)]
    if missing:
        return jsonify({"error": f"missing required fields: {', '.join(missing)}"}), 400
    if not _is_valid_mobile_number(data.get("mobile_number")):
        return jsonify({"error": MOBILE_NUMBER_ERROR}), 400

    if Employee.query.filter_by(employee_code=data["employee_code"]).first():
        return jsonify({"error": "employee_code already exists"}), 409
    if Employee.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "email already exists"}), 409

    employee = Employee(
        employee_code=data["employee_code"],
        name=data["name"],
        email=data["email"],
        mobile_number=data["mobile_number"],
        department=data["department"],
        designation=data["designation"],
        status=data.get("status", "Active"),
    )
    db.session.add(employee)
    db.session.commit()
    return jsonify(employee.to_dict()), 201


@employees_bp.route("/<int:employee_id>", methods=["PUT"])
@jwt_required()
def update_employee(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    data = request.get_json(silent=True) or {}

    if "mobile_number" in data and not _is_valid_mobile_number(data["mobile_number"]):
        return jsonify({"error": MOBILE_NUMBER_ERROR}), 400

    for field in ["name", "email", "mobile_number", "department", "designation", "status"]:
        if field in data:
            setattr(employee, field, data[field])

    db.session.commit()
    return jsonify(employee.to_dict()), 200


@employees_bp.route("/<int:employee_id>", methods=["DELETE"])
@jwt_required()
def delete_employee(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    employee.status = "Inactive"
    db.session.commit()
    return jsonify({"message": "employee deactivated", "employee": employee.to_dict()}), 200


@employees_bp.route("/<int:employee_id>/attendance", methods=["GET"])
@jwt_required()
def employee_attendance(employee_id):
    Employee.query.get_or_404(employee_id)
    records = (
        Attendance.query.filter_by(employee_id=employee_id)
        .order_by(Attendance.attendance_date.desc())
        .all()
    )
    return jsonify({"records": [record.to_dict() for record in records]}), 200
