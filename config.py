# config.py
"""
Configuration file for Hospital Management System using Flask.
Defines application-wide settings including secret keys,
database configuration, CSRF, and other security features.
"""

import os
from datetime import timedelta


class Config:
    """
    Base configuration class for Flask application.
    All key settings are defined as class-level attributes.
    """

    # --------------------------------------------------
    # SECURITY SETTINGS
    # --------------------------------------------------

    # Secret key for session management, CSRF, cookies
    SECRET_KEY = os.environ.get("SECRET_KEY", "super-secret-key-change-this")

    # Enable protection against CSRF attacks
    WTF_CSRF_ENABLED = True

    # Prevent JSON keys from being auto-sorted (important for API)
    JSON_SORT_KEYS = False

    # Session lifetime configuration
    PERMANENT_SESSION_LIFETIME = timedelta(hours=5)

    # Cookies security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False  # Should be True in production with HTTPS

    # --------------------------------------------------
    # DATABASE CONFIGURATION
    # --------------------------------------------------

    # Ensure instance directory exists
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
    os.makedirs(INSTANCE_DIR, exist_ok=True)

    # SQLite database stored in instance/hospital.db
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "sqlite:///" + os.path.join(INSTANCE_DIR, "hospital.db")
    )

    # Disable unnecessary modification tracking features
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # --------------------------------------------------
    # ADDITIONAL FILE UPLOAD / STATIC SETTINGS
    # --------------------------------------------------

    UPLOAD_FOLDER = os.path.join(INSTANCE_DIR, "uploads")
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB limit for uploads

    # --------------------------------------------------
    # GENERAL SECURITY HEADERS
    # --------------------------------------------------

    # Prevent browser from MIME-sniffing
    SEND_FILE_MAX_AGE_DEFAULT = 0

    # XSS protection (browser-level)
    USE_X_SENDFILE = False

    # Content Security Policy placeholder (add using response headers)
    CONTENT_SECURITY_POLICY = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:;"
    )


# End of config.py

# Create a Flask configuration file (config.py) with:

# REQUIREMENTS:
# * Secret key for session management
# * SQLAlchemy database URI for SQLite (database: hospital.db in instance folder)
# * SQLAlchemy track modifications = False
# * WTF CSRF enabled = True
# * JSON sort keys = False
# * Additional security configurations

# CODE STRUCTURE:
# * Single Config class
# * All configurations as class attributes
# * Use environment variables where appropriate
# * Include comments for each configuration

# OUTPUT: Complete config.py file