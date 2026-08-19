import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class Config:
    """
    Central app config.

    DATABASE_URL supports either MySQL (production/submission target) or
    SQLite (fast local dev with zero setup). Default is SQLite so the app
    runs out of the box; set DATABASE_URL to a MySQL URI for the real DB.

    Example MySQL URI:
        mysql+pymysql://root:password@localhost:3306/attendance_db
    """
    SECRET_KEY = os.environ.get("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///attendance.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
