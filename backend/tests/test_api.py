import os
import unittest
from datetime import timedelta

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["TESTING"] = "1"

from app import create_app
from flask_jwt_extended import create_access_token
from models import db


class ApiTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config.update(TESTING=True)

    def setUp(self):
        self.client = self.app.test_client()
        with self.app.app_context():
            db.drop_all()
            db.create_all()
        self.client.post("/api/auth/register", json={"username": "admin", "password": "password"})
        response = self.client.post("/api/auth/login", json={"username": "admin", "password": "password"})
        self.headers = {"Authorization": f"Bearer {response.json['access_token']}"}

    def test_invalid_login_is_rejected(self):
        response = self.client.post("/api/auth/login", json={"username": "admin", "password": "wrong"})
        self.assertEqual(response.status_code, 401)

    def test_protected_endpoint_requires_authentication(self):
        response = self.client.get("/api/employees")
        self.assertEqual(response.status_code, 401)

    def test_invalid_jwt_is_rejected(self):
        response = self.client.get(
            "/api/employees",
            headers={"Authorization": "Bearer definitely-not-a-valid-token"},
        )
        self.assertEqual(response.status_code, 401)

    def test_expired_jwt_is_rejected(self):
        with self.app.app_context():
            token = create_access_token(identity="1", expires_delta=timedelta(seconds=-1))
        response = self.client.get(
            "/api/employees",
            headers={"Authorization": f"Bearer {token}"},
        )
        self.assertEqual(response.status_code, 401)

    def test_employee_creation_and_duplicate_email(self):
        employee = {
            "employee_code": "EMP-001",
            "name": "Asha Rao",
            "email": "asha@example.com",
            "mobile_number": "9876543210",
            "department": "Engineering",
            "designation": "Software Engineer",
        }
        created = self.client.post("/api/employees", json=employee, headers=self.headers)
        duplicate = self.client.post("/api/employees", json={**employee, "employee_code": "EMP-002"}, headers=self.headers)
        self.assertEqual(created.status_code, 201)
        self.assertEqual(duplicate.status_code, 409)

    def test_mobile_number_validation_on_create_and_update(self):
        employee_data = {
            "employee_code": "EMP-MOBILE",
            "name": "Mobile Test",
            "email": "mobile@example.com",
            "mobile_number": "9876543210",
            "department": "Engineering",
            "designation": "Tester",
        }
        valid_created = self.client.post("/api/employees", json=employee_data, headers=self.headers)
        self.assertEqual(valid_created.status_code, 201)
        self.assertEqual(valid_created.json["mobile_number"], "9876543210")

        invalid_numbers = [
            "91505",
            "123456789",
            "12345678901",
            "5123456789",
            "abc1234567",
            "98765abc10",
            "98765 43210",
            "98765-43210",
            "98765.43210",
            -9876543210,
        ]
        for number in invalid_numbers:
            with self.subTest(number=number):
                response = self.client.post(
                    "/api/employees",
                    json={**employee_data, "employee_code": f"EMP-{str(number)[:8]}", "email": f"{str(number)[:8]}@example.com", "mobile_number": number},
                    headers=self.headers,
                )
                self.assertEqual(response.status_code, 400)
                self.assertIn("10-digit", response.json["error"])

        employee_id = valid_created.json["id"]
        invalid_update = self.client.put(
            f"/api/employees/{employee_id}",
            json={"mobile_number": "6381234567x"},
            headers=self.headers,
        )
        valid_update = self.client.put(
            f"/api/employees/{employee_id}",
            json={"mobile_number": "6381234567"},
            headers=self.headers,
        )
        self.assertEqual(invalid_update.status_code, 400)
        self.assertEqual(valid_update.status_code, 200)
        self.assertEqual(valid_update.json["mobile_number"], "6381234567")

    def test_attendance_validation_and_duplicate_prevention(self):
        employee = self.client.post("/api/employees", json={
            "employee_code": "EMP-002",
            "name": "Ben Lee",
            "email": "ben@example.com",
            "mobile_number": "6381234567",
            "department": "Operations",
            "designation": "Coordinator",
        }, headers=self.headers).json
        payload = {
            "employee_id": employee["id"],
            "attendance_date": "2026-08-19",
            "status": "Present",
            "check_in_time": "09:00",
            "check_out_time": "17:00",
        }
        first = self.client.post("/api/attendance", json=payload, headers=self.headers)
        second = self.client.post("/api/attendance", json={**payload, "check_out_time": "17:30"}, headers=self.headers)
        invalid = self.client.post("/api/attendance", json={**payload, "check_out_time": "08:00"}, headers=self.headers)
        list_response = self.client.get("/api/attendance?page=1&limit=1", headers=self.headers)
        records = list_response.json["records"]
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(invalid.status_code, 400)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["check_out_time"], "17:30:00")
        self.assertEqual(list_response.json["page"], 1)
        self.assertEqual(list_response.json["limit"], 1)
        self.assertEqual(list_response.json["total"], 1)
        self.assertEqual(list_response.json["total_pages"], 1)

    def test_inactive_employee_cannot_receive_attendance(self):
        employee = self.client.post("/api/employees", json={
            "employee_code": "EMP-003",
            "name": "Casey Wong",
            "email": "casey@example.com",
            "mobile_number": "7876543210",
            "department": "People",
            "designation": "Partner",
        }, headers=self.headers).json
        self.client.delete(f"/api/employees/{employee['id']}", headers=self.headers)
        response = self.client.post("/api/attendance", json={
            "employee_id": employee["id"],
            "attendance_date": "2026-08-19",
            "status": "Present",
        }, headers=self.headers)
        self.assertEqual(response.status_code, 400)

    def test_attendance_export_and_employee_sorting(self):
        employee = self.client.post("/api/employees", json={
            "employee_code": "EMP-004",
            "name": "Zoe Smith",
            "email": "zoe@example.com",
            "mobile_number": "8987654321",
            "department": "Finance",
            "designation": "Analyst",
        }, headers=self.headers).json
        self.client.post("/api/attendance", json={
            "employee_id": employee["id"],
            "attendance_date": "2026-08-19",
            "status": "Present",
        }, headers=self.headers)
        sorted_response = self.client.get(
            "/api/employees?sort_by=name&sort_order=asc", headers=self.headers
        )
        export = self.client.get(
            "/api/attendance/export?date=2026-08-19", headers=self.headers
        )
        self.assertEqual(sorted_response.status_code, 200)
        self.assertEqual(export.status_code, 200)
        self.assertIn("text/csv", export.content_type)
        self.assertIn("Employee Name", export.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
