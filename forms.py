from flask_wtf import FlaskForm
from wtforms import (
    StringField, PasswordField, BooleanField, SubmitField,
    SelectField, TextAreaField, IntegerField, DateField,
    TimeField
)
from wtforms.validators import (
    DataRequired, Email, Length, EqualTo,
    ValidationError, NumberRange
)
import re
from datetime import date

# Import models to use in custom validators for uniqueness checks
# Make sure models.py exports User, Doctor, Patient, Department
from models import User, Doctor, Patient, Department
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, IntegerField, TextAreaField, SelectField, RadioField, SubmitField
from wtforms.validators import DataRequired, Email, Length, Optional


# ---------- Custom validators ----------
def validate_phone(form, field):
    """Validate phone number (must be exactly 10 digits)."""
    if field.data and not re.fullmatch(r'\d{10}', field.data):
        raise ValidationError("Phone number must contain exactly 10 digits.")


def validate_future_date(form, field):
    """Ensure the date is in the future (used for availability)."""
    if field.data and field.data <= date.today():
        raise ValidationError("Please choose a future date.")


def validate_password_strength(form, field):
    """
    Validate password strength.
    Requirements:
    - At least 1 uppercase letter
    - At least 1 lowercase letter
    - At least 1 number
    - Minimum length = 6
    """
    password = field.data or ""
    if password:
        if len(password) < 6:
            raise ValidationError("Password must be at least 6 characters long.")
        if not re.search(r"[A-Z]", password):
            raise ValidationError("Password must contain at least one uppercase letter.")
        if not re.search(r"[a-z]", password):
            raise ValidationError("Password must contain at least one lowercase letter.")
        if not re.search(r"\d", password):
            raise ValidationError("Password must contain at least one number.")


def validate_time_range(form, field):
    """
    Validate time range: end_time must be greater than start_time.
    (This validator is attached to end_time.)
    """
    start = getattr(form, "start_time", None)
    end = getattr(form, "end_time", None)
    if start and end and start.data and end.data and end.data <= start.data:
        raise ValidationError("End time must be later than start time.")


# ---------- Forms ----------
class LoginForm(FlaskForm):
    username = StringField(
        "Username or Email",
        validators=[DataRequired()],
        render_kw={"placeholder": "Enter username or email"}
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired()],
        render_kw={"placeholder": "Enter your password"}
    )
    remember_me = BooleanField("Remember Me")
    submit = SubmitField("Login")


class RegistrationForm(FlaskForm):
    full_name = StringField(
        "Full Name",
        validators=[DataRequired(), Length(min=2, max=100)],
        render_kw={"placeholder": "John David"}
    )
    username = StringField(
        "Username",
        validators=[DataRequired(), Length(min=2, max=50)],
        render_kw={"placeholder": "Enter a username"}
    )
    email = StringField(
        "Email",
        validators=[DataRequired(), Email()],
        render_kw={"placeholder": "example@email.com"}
    )
    # Single phone field named `phone` to keep DB / validators consistent
    phone = StringField(
        "Phone Number",
        validators=[DataRequired(), validate_phone],
        render_kw={"placeholder": "10-digit mobile number"}
    )
    date_of_birth = DateField(
        "Date of Birth",
        validators=[DataRequired()],
        format='%Y-%m-%d'
    )
    gender = SelectField(
        "Gender",
        choices=[("Male", "Male"), ("Female", "Female"), ("Other", "Other")],
        validators=[DataRequired()]
    )
    blood_group = SelectField(
        "Blood Group",
        choices=[("A+", "A+"), ("A-", "A-"), ("B+", "B+"), ("B-", "B-"),
                 ("O+", "O+"), ("O-", "O-"), ("AB+", "AB+"), ("AB-", "AB-")],
        validators=[DataRequired()]
    )
    address = TextAreaField("Address (Optional)")

    password = PasswordField(
        "Password",
        validators=[DataRequired(), validate_password_strength],
        render_kw={"placeholder": "Choose a strong password"}
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo('password', message="Passwords must match.")],
        render_kw={"placeholder": "Repeat your password"}
    )

    terms = BooleanField("I agree to the Terms and Privacy Policy", validators=[DataRequired()])
    submit = SubmitField("Register")

    # --- DB uniqueness validators ---
    def validate_username(self, username):
        if username.data and User.query.filter_by(username=username.data).first():
            raise ValidationError("That username is taken. Please choose a different one.")

    def validate_email(self, email):
        if email.data and User.query.filter_by(email=email.data).first():
            raise ValidationError("That email is already registered. Please use a different email.")

    def validate_phone(self, phone):
        # Check Patient (or User) table for phone uniqueness depending on your schema
        if phone.data and Patient.query.filter_by(phone=phone.data).first():
            raise ValidationError("That phone number is already registered.")

class DoctorForm(FlaskForm):
    full_name = StringField(
        "Full Name",
        validators=[DataRequired(), Length(min=3, max=100)]
    )

    email = StringField(
        "Email",
        validators=[DataRequired(), Email()]
    )

    phone_number = StringField(
        "Phone Number",
        validators=[DataRequired(), Length(min=10, max=10, message="Phone number must be 10 digits")]
    )

    # ✅ FIXED: department now has validator + dynamic choices
    department = SelectField(
        "Department",
        coerce=int,
        validators=[DataRequired()]
    )

    password = PasswordField(
        "Password",
        validators=[Optional(), Length(min=6)],
    )

    specialization = SelectField(
        "Specialization",
        choices=[
            ("Cardiologist", "Cardiologist"),
            ("Dermatologist", "Dermatologist"),
            ("Neurologist", "Neurologist"),
            ("Orthopedist", "Orthopedist"),
            ("Pediatrician", "Pediatrician"),
            ("General Physician", "General Physician")
        ],
        validators=[DataRequired()],
    )

    experience = IntegerField(
        "Experience (Years)",
        validators=[DataRequired()]
    )

    qualification = TextAreaField(
        "Qualification",
        validators=[DataRequired(), Length(max=500)]
    )

    status = RadioField(
        "Status",
        choices=[("Active", "Active"), ("Inactive", "Inactive")],
        default="Active",
        validators=[DataRequired()]
    )

    submit = SubmitField("Save Doctor")

    # ✅ THIS WAS MISSING — THIS IS THE MAIN BUG FIX
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        try:
            from models import Department
            self.department.choices = [
                (d.id, d.name)
                for d in Department.query.order_by(Department.name).all()
            ]
        except Exception as e:
            print("Department load error:", e)
            self.department.choices = []

    def __init__(self, *args, **kwargs):
        super(DoctorForm, self).__init__(*args, **kwargs)
        # Dynamically load department choices (ensure Department.query works)
        try:
            self.department.choices = [(d.id, d.name) for d in Department.query.order_by(Department.name).all()]
        except Exception:
            # Fallback empty choices if DB not ready - prevents import-time errors
            self.department.choices = []

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        # If you use an obj for edit operations, keep this pattern; else simple check:
        if user:
            raise ValidationError("That username is taken. Please choose a different one.")

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError("That email is already registered. Please use a different email.")

    def validate_phone(self, phone):
        doctor = Doctor.query.filter_by(phone=phone.data).first()
        if doctor:
            raise ValidationError("That phone number is already registered for another doctor.")


class AppointmentForm(FlaskForm):
    doctor = SelectField(
        "Select Doctor",
        coerce=int,
        validators=[DataRequired()]
    )
    date = DateField(
        "Appointment Date",
        validators=[DataRequired(), validate_future_date],
        format='%Y-%m-%d'
    )
    time = SelectField(
        "Appointment Time",
        choices=[
            ("09:00", "09:00 AM"), ("09:30", "09:30 AM"), ("10:00", "10:00 AM"), ("10:30", "10:30 AM"),
            ("11:00", "11:00 AM"), ("11:30", "11:30 AM"), ("12:00", "12:00 PM"), ("12:30", "12:30 PM"),
            ("13:00", "01:00 PM"), ("13:30", "01:30 PM"), ("14:00", "02:00 PM"), ("14:30", "02:30 PM"),
            ("15:00", "03:00 PM"), ("15:30", "03:30 PM"), ("16:00", "04:00 PM"), ("16:30", "04:30 PM"),
            ("17:00", "05:00 PM")
        ],
        validators=[DataRequired()]
    )
    reason = TextAreaField("Reason for Appointment", validators=[DataRequired()])
    submit = SubmitField("Book Appointment")

    def __init__(self, *args, **kwargs):
        super(AppointmentForm, self).__init__(*args, **kwargs)
        try:
            self.doctor.choices = [(d.id, f"{d.full_name} - {d.specialization}") for d in Doctor.query.all()]
        except Exception:
            self.doctor.choices = []


class TreatmentForm(FlaskForm):
    diagnosis = TextAreaField("Diagnosis", validators=[DataRequired()])
    prescription = TextAreaField("Prescription", validators=[DataRequired()])
    notes = TextAreaField("Additional Notes (Optional)")
    submit = SubmitField("Save Treatment")


class AvailabilityForm(FlaskForm):
    available_date = DateField(
        "Available Date",
        validators=[DataRequired(), validate_future_date],
        format='%Y-%m-%d'
    )
    start_time = TimeField(
        "Start Time",
        validators=[DataRequired()],
        format='%H:%M'
    )
    end_time = TimeField(
        "End Time",
        validators=[DataRequired(), validate_time_range],
        format='%H:%M'
    )
    submit = SubmitField("Add Availability")


class SearchForm(FlaskForm):
    query = StringField(
        "Search",
        validators=[DataRequired()],
        render_kw={"placeholder": "Search..."}
    )
    search_type = SelectField(
        "Search For",
        choices=[("doctor", "Doctor"), ("patient", "Patient"), ("appointment", "Appointment")],
        validators=[DataRequired()]
    )
    submit = SubmitField("Search")


class ProfileForm(FlaskForm):
    full_name = StringField(
        "Full Name",
        validators=[DataRequired(), Length(min=2, max=100)],
        render_kw={"placeholder": "John David"}
    )
    phone = StringField(
        "Phone Number",
        validators=[DataRequired(), validate_phone],
        render_kw={"placeholder": "10-digit mobile number"}
    )
    date_of_birth = DateField(
        "Date of Birth",
        validators=[DataRequired()],
        format='%Y-%m-%d'
    )
    gender = SelectField(
        "Gender",
        choices=[("Male", "Male"), ("Female", "Female"), ("Other", "Other")],
        validators=[DataRequired()]
    )
    blood_group = SelectField(
        "Blood Group",
        choices=[("A+", "A+"), ("A-", "A-"), ("B+", "B+"), ("B-", "B-"),
                 ("O+", "O+"), ("O-", "O-"), ("AB+", "AB+"), ("AB-", "AB-")],
        validators=[DataRequired()]
    )
    address = TextAreaField("Address (Optional)")
    submit = SubmitField("Update Profile")

    def validate_phone(self, phone):
        # Allow current user's phone number
        from flask_login import current_user
        patient = Patient.query.filter_by(phone=phone.data).first()
        if patient and patient.user_id != current_user.id:
            raise ValidationError("That phone number is already registered for another patient.")
