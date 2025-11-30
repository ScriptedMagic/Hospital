# models.py

"""
SQLAlchemy ORM Models for the Hospital Management System.

Includes:

User (Unified User Model for Admin, Doctor, Patient)
Doctor
Patient
Department
Appointment
Treatment
DoctorAvailability

Uses Werkzeug for password hashing (pbkdf2:sha256).
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin # Import UserMixin for Flask-Login integration

db = SQLAlchemy()

# Unified User Model for Flask-Login
# This model will represent the user logging in, regardless of their specific role (admin, doctor, patient).
class User(db.Model, UserMixin): # Inherit from UserMixin
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), nullable=False, default="patient") # 'admin', 'doctor', 'patient'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships to specific profile tables (one-to-one)
    admin_profile = db.relationship("Admin", back_populates="user", uselist=False, cascade="all, delete-orphan")
    doctor_profile = db.relationship("Doctor", back_populates="user", uselist=False, cascade="all, delete-orphan")
    patient_profile = db.relationship("Patient", back_populates="user", uselist=False, cascade="all, delete-orphan")


    def set_password(self, password):
        """Hash and store the user password."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Check hashed password."""
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"

# Removed separate Admin model and incorporated it into a profile linked to User
class Admin(db.Model):
    __tablename__ = "admins" # Use __tablename__ instead of tablename

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    # Add any specific admin fields here if needed, otherwise this can be minimal

    user = db.relationship("User", back_populates="admin_profile")

    def __repr__(self):
        return f"<Admin UserID={self.user_id}>"

class Doctor(db.Model):
    __tablename__ = "doctors" # Use __tablename__ instead of tablename

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(120), nullable=False, index=True) # Changed 'name' to 'full_name' for consistency with forms/app
    specialization = db.Column(db.String(120), nullable=False, index=True)
    phone = db.Column(db.String(15), unique=True, index=True)
    experience_years = db.Column(db.Integer)
    qualification = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Foreign key to Department
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id')) # Added department_id

    # Relationships
    user = db.relationship("User", back_populates="doctor_profile")
    appointments = db.relationship(
        "Appointment",
        back_populates="doctor",
        cascade="all, delete-orphan"
    )
    treatments = db.relationship(
        "Treatment",
        back_populates="doctor",
        cascade="all, delete-orphan"
    )
    availabilities = db.relationship(
        "DoctorAvailability",
        back_populates="doctor",
        cascade="all, delete-orphan"
    )

    # Removed set_password and check_password as they are handled by the User model.

    def __repr__(self):
        return f"<Doctor {self.full_name} ({self.specialization})>"

class Patient(db.Model):
    __tablename__ = "patients" # Use __tablename__ instead of tablename

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(120), nullable=False, index=True) # Changed 'name' to 'full_name'
    phone = db.Column(db.String(15), unique=True, index=True)
    date_of_birth = db.Column(db.Date)
    gender = db.Column(db.String(20))
    address = db.Column(db.Text)
    blood_group = db.Column(db.String(10))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    user = db.relationship("User", back_populates="patient_profile")
    appointments = db.relationship(
        "Appointment",
        back_populates="patient",
        cascade="all, delete-orphan"
    )
    treatments = db.relationship(
        "Treatment",
        back_populates="patient",
        cascade="all, delete-orphan"
    )

    # Removed set_password and check_password as they are handled by the User model.

    def get_age(self):
        """Return patient age."""
        if not self.date_of_birth:
            return None
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )

    def __repr__(self):
        return f"<Patient {self.full_name}>"

class Department(db.Model):
    __tablename__ = "departments" # Use __tablename__ instead of tablename

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False, index=True)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Department has many doctors — One-to-Many
    doctors = db.relationship("Doctor", backref="department", lazy=True) # Added lazy=True for efficiency

    def __repr__(self):
        return f"<Department {self.name}>"

class Appointment(db.Model):
    __tablename__ = "appointments" # Use __tablename__ instead of tablename

    id = db.Column(db.Integer, primary_key=True)

    patient_id = db.Column(
        db.Integer,
        db.ForeignKey("patients.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    doctor_id = db.Column(
        db.Integer,
        db.ForeignKey("doctors.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    date = db.Column(db.Date, nullable=False) # Changed 'appointment_date' to 'date' for consistency with app.py
    time = db.Column(db.Time, nullable=False) # Changed 'appointment_time' to 'time' for consistency with app.py
    reason = db.Column(db.Text) # Added 'reason' field as used in app.py
    status = db.Column(db.String(20), default="scheduled") # Changed default to 'scheduled' for consistency with app.py
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    patient = db.relationship("Patient", back_populates="appointments")
    doctor = db.relationship("Doctor", back_populates="appointments")

    treatment = db.relationship(
        "Treatment",
        back_populates="appointment",
        uselist=False,
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Appointment Doctor={self.doctor_id} Patient={self.patient_id} {self.date}>"

class Treatment(db.Model):
    __tablename__ = "treatments" # Use __tablename__ instead of tablename

    id = db.Column(db.Integer, primary_key=True)

    appointment_id = db.Column(
        db.Integer,
        db.ForeignKey("appointments.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
    )
    patient_id = db.Column(
        db.Integer,
        db.ForeignKey("patients.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    doctor_id = db.Column(
        db.Integer,
        db.ForeignKey("doctors.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    diagnosis = db.Column(db.Text, nullable=False)
    prescription = db.Column(db.Text)
    notes = db.Column(db.Text)
    # treatment_date is not explicitly set in the form or app, will rely on created_at or explicitly set date
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    appointment = db.relationship("Appointment", back_populates="treatment")
    patient = db.relationship("Patient", back_populates="treatments")
    doctor = db.relationship("Doctor", back_populates="treatments")

    def __repr__(self):
        return f"<Treatment ID={self.id} Appointment={self.appointment_id}>"

class DoctorAvailability(db.Model):
    __tablename__ = "doctor_availabilities" # Use __tablename__ instead of tablename

    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(
        db.Integer,
        db.ForeignKey("doctors.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    available_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    is_available = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship
    doctor = db.relationship("Doctor", back_populates="availabilities")

    def __repr__(self):
        return (
            f"<DoctorAvailability Doctor={self.doctor_id} "
            f"{self.available_date} {self.start_time}-{self.end_time}>"
        )
    
# Create SQLAlchemy database models (models.py) for Hospital Management System.

# REQUIRED MODELS:

# 1. Admin Model
#    * id (primary key, auto-increment)
#    * username (unique, not null)
#    * password_hash (not null)
#    * email (unique)
#    * created_at (timestamp)
#    * Methods: set_password(), check_password()

# 2. Doctor Model
#    * id (primary key)
#    * name (not null)
#    * email (unique, not null)
#    * password_hash (not null)
#    * specialization (not null)
#    * phone (unique)
#    * experience_years (integer)
#    * qualification (text)
#    * is_active (boolean, default True)
#    * created_at (timestamp)
#    * Relationships: appointments, availabilities, treatments
#    * Methods: set_password(), check_password()

# 3. Patient Model
#    * id (primary key)
#    * name (not null)
#    * email (unique, not null)
#    * password_hash (not null)
#    * phone (unique)
#    * date_of_birth (date)
#    * gender (string)
#    * address (text)
#    * blood_group (string)
#    * is_active (boolean, default True)
#    * created_at (timestamp)
#    * Relationships: appointments, treatments
#    * Methods: set_password(), check_password(), get_age()

# 4. Department Model
#    * id (primary key)
#    * name (unique, not null)
#    * description (text)
#    * created_at (timestamp)
#    * Relationships: doctors (count)

# 5. Appointment Model
#    * id (primary key)
#    * patient_id (foreign key -> Patient)
#    * doctor_id (foreign key -> Doctor)
#    * appointment_date (date, not null)
#    * appointment_time (time, not null)
#    * status (string: 'Booked', 'Completed', 'Cancelled')
#    * notes (text)
#    * created_at (timestamp)
#    * updated_at (timestamp)
#    * Relationships: patient, doctor, treatment

# 6. Treatment Model
#    * id (primary key)
#    * appointment_id (foreign key -> Appointment, unique)
#    * patient_id (foreign key -> Patient)
#    * doctor_id (foreign key -> Doctor)
#    * diagnosis (text, not null)
#    * prescription (text)
#    * notes (text)
#    * treatment_date (date)
#    * created_at (timestamp)
#    * Relationships: appointment, patient, doctor

# 7. DoctorAvailability Model
#    * id (primary key)
#    * doctor_id (foreign key -> Doctor)
#    * available_date (date, not null)
#    * start_time (time, not null)
#    * end_time (time, not null)
#    * is_available (boolean, default True)
#    * created_at (timestamp)
#    * Relationships: doctor

# TECHNICAL REQUIREMENTS:
# * Use Flask-SQLAlchemy
# * Use Werkzeug for password hashing (pbkdf2:sha256)
# * Add __repr__ methods for all models
# * Use proper data types (String, Integer, DateTime, Text, Boolean)
# * Add cascade delete where appropriate
# * Include db.relationship() with back_populates
# * Add indexes on frequently queried fields

# OUTPUT: Complete models.py file with all models and methods