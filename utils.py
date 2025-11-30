# utis.py
from datetime import datetime, timedelta, date, time
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from flask import flash, redirect, url_for, abort
from flask_login import current_user
import re

STATUS_SCHEDULED = 'scheduled'
STATUS_COMPLETED = 'completed'
STATUS_CANCELLED = 'cancelled'

SPECIALIZATIONS = [
    'Cardiology', 'Neurology', 'Orthopedics', 'Pediatrics', 
    'Dermatology', 'ENT', 'General Medicine', 'Psychiatry',
    'Ophthalmology', 'Gynecology', 'Urology'
]

BLOOD_GROUPS = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']

TIME_SLOTS = [
    time(9, 0), time(9, 30), time(10, 0), time(10, 30),
    time(11, 0), time(11, 30), time(12, 0), time(12, 30),
    time(14, 0), time(14, 30), time(15, 0), time(15, 30),
    time(16, 0), time(16, 30), time(17, 0), time(17, 30)
]

GENDER_CHOICES = ['Male', 'Female', 'Other']

def hash_password(password):
    return generate_password_hash(password, method='pbkdf2:sha256')

def verify_password(password_hash, password):
    return check_password_hash(password_hash, password)

def validate_password_strength(password):
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    
    has_letter = any(c.isalpha() for c in password)
    has_number = any(c.isdigit() for c in password)
    
    if not (has_letter and has_number):
        return False, "Password must contain at least one letter and one number"
    
    return True, ""

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    cleaned = re.sub(r'\D', '', phone)
    if len(cleaned) == 10:
        return True, cleaned
    return False, cleaned

def validate_date_range(start_date, end_date):
    return end_date >= start_date

def is_future_date(date_str):
    try:
        date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        return date_obj >= date.today()
    except (ValueError, TypeError):
        return False

def is_past_date(date_str):
    try:
        date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        return date_obj < date.today()
    except (ValueError, TypeError):
        return False

def format_date(date_obj, format_str='%Y-%m-%d'):
    if date_obj is None:
        return ""
    return date_obj.strftime(format_str)

def format_time(time_obj, format_str='%H:%M'):
    if time_obj is None:
        return ""
    return time_obj.strftime(format_str)

def parse_date(date_str):
    formats = ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%d-%m-%Y']
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt).date()
        except (ValueError, TypeError):
            continue
    return None

def parse_time(time_str):
    try:
        return datetime.strptime(time_str, '%H:%M').time()
    except (ValueError, TypeError):
        return None

def get_date_range(days=7):
    today = date.today()
    return [today + timedelta(days=i) for i in range(days + 1)]

def calculate_age(birth_date):
    if birth_date is None:
        return 0
    today = date.today()
    age = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age

def get_weekday_name(date_obj):
    return date_obj.strftime('%A')

def time_to_minutes(time_obj):
    return time_obj.hour * 60 + time_obj.minute

def minutes_to_time(minutes):
    hours = minutes // 60
    mins = minutes % 60
    return time(hours, mins)

def check_appointment_conflict(doctor_id, appt_date, appt_time, exclude_id=None):
    from models import Appointment
    
    query = Appointment.query.filter_by(
        doctor_id=doctor_id,
        date=appt_date,
        time=appt_time
    ).filter(Appointment.status.notin_([STATUS_CANCELLED, STATUS_COMPLETED]))
    
    if exclude_id:
        query = query.filter(Appointment.id != exclude_id)
    
    return query.first() is not None

def get_available_time_slots(doctor_id, appt_date):
    from models import Appointment, DoctorAvailability
    
    doctor_availability = DoctorAvailability.query.filter_by(
        doctor_id=doctor_id,
        available_date=appt_date,
        is_available=True
    ).first()

    if doctor_availability:
        start_time_limit = doctor_availability.start_time
        end_time_limit = doctor_availability.end_time
    else:
        start_time_limit = time(hour=9, minute=0)
        end_time_limit = time(hour=17, minute=0)

    start_dt = datetime.combine(appt_date, start_time_limit)
    end_dt = datetime.combine(appt_date, end_time_limit)
    
    slots = []
    current_slot_dt = start_dt
    while current_slot_dt < end_dt:
        slot_time = current_slot_dt.time()
        if not check_appointment_conflict(doctor_id, appt_date, slot_time):
            slots.append(slot_time.strftime("%H:%M"))
        current_slot_dt += timedelta(minutes=30)
    return slots

def generate_time_slots(start_time, end_time, interval=30):
    slots = []
    start_minutes = time_to_minutes(start_time)
    end_minutes = time_to_minutes(end_time)
    
    current_minutes = start_minutes
    while current_minutes < end_minutes:
        slots.append(minutes_to_time(current_minutes))
        current_minutes += interval
    
    return slots

def is_slot_available(doctor_id, appt_date, appt_time):
    return appt_time.strftime("%H:%M") in get_available_time_slots(doctor_id, appt_date)

def search_doctors(query, specialization=None):
    from models import Doctor
    
    search = Doctor.query
    
    if query:
        search_pattern = f"%{query}%"
        search = search.filter(
            Doctor.full_name.ilike(search_pattern) |
            Doctor.specialization.ilike(search_pattern)
        )
    
    if specialization:
        search = search.filter_by(specialization=specialization)
    
    return search.all()

def search_patients(query):
    from models import Patient
    
    if not query:
        return Patient.query.all()
    
    search_pattern = f"%{query}%"
    return Patient.query.filter(
        Patient.full_name.ilike(search_pattern) |
        Patient.phone.ilike(search_pattern)
    ).all()

def search_appointments(query, user_type=None, user_id=None):
    from models import Appointment, Doctor, Patient
    
    search = Appointment.query
    
    if user_type == 'doctor' and user_id:
        search = search.filter(Appointment.doctor_id == user_id)
    elif user_type == 'patient' and user_id:
        search = search.filter(Appointment.patient_id == user_id)
    
    if query:
        search_pattern = f"%{query}%"
        search = search.join(Doctor, Doctor.id == Appointment.doctor_id)\
                       .join(Patient, Patient.id == Appointment.patient_id)\
                       .filter(
                           Doctor.full_name.ilike(search_pattern) |
                           Patient.full_name.ilike(search_pattern)
                       )
    
    return search.all()

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

def doctor_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'doctor':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

def patient_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'patient':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

def role_required(roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role not in roles:
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def calculate_dashboard_stats():
    from models import Doctor, Patient, Appointment
    
    total_doctors = Doctor.query.count()
    total_patients = Patient.query.count()
    total_appointments = Appointment.query.count()
    today = date.today()
    todays_appointments = Appointment.query.filter_by(date=today).count()
    upcoming = Appointment.query.filter(
        Appointment.date >= today,
        Appointment.status == STATUS_SCHEDULED
    ).count()
    
    return {
        "total_doctors": total_doctors,
        "total_patients": total_patients,
        "total_appointments": total_appointments,
        "todays_appointments": todays_appointments,
        "upcoming_appointments": upcoming,
    }

def get_dashboard_stats(user_type, user_id=None):
    from models import Doctor, Patient, Appointment, Treatment
    
    stats = {}
    
    if user_type == 'admin':
        stats['total_patients'] = Patient.query.count()
        stats['total_doctors'] = Doctor.query.count()
        stats['total_appointments'] = Appointment.query.count()
        stats['total_treatments'] = Treatment.query.count()
        stats['today_appointments'] = Appointment.query.filter_by(date=date.today()).count()
        
    elif user_type == 'doctor' and user_id:
        stats['today_appointments'] = Appointment.query.filter_by(
            doctor_id=user_id,
            date=date.today()
        ).filter(Appointment.status != STATUS_CANCELLED).count()  
        
        stats['total_patients'] = Appointment.query.filter_by(
            doctor_id=user_id
        ).distinct(Appointment.patient_id).count()
        
        stats['pending_appointments'] = Appointment.query.filter_by(
            doctor_id=user_id,
            status=STATUS_SCHEDULED   
        ).filter(Appointment.date >= date.today()).count()
        
        stats['completed_appointments'] = Appointment.query.filter_by(
            doctor_id=user_id,
            status=STATUS_COMPLETED   
        ).count()
        
    elif user_type == 'patient' and user_id:
        stats['total_appointments'] = Appointment.query.filter_by(patient_id=user_id).count()
        
        stats['upcoming_appointments'] = Appointment.query.filter_by(
            patient_id=user_id,
            status=STATUS_SCHEDULED  
        ).filter(Appointment.date >= date.today()).count()
        
        stats['completed_appointments'] = Appointment.query.filter_by(
            patient_id=user_id,
            status=STATUS_COMPLETED   
        ).count()
        
        stats['total_treatments'] = Treatment.query.filter_by(patient_id=user_id).count()
    
    return stats


def get_appointment_status_counts(doctor_id=None, patient_id=None):
    from models import Appointment
    
    query = Appointment.query
    
    if doctor_id:
        query = query.filter_by(doctor_id=doctor_id)
    if patient_id:
        query = query.filter_by(patient_id=patient_id)
    
    counts = {
        'scheduled': query.filter_by(status=STATUS_SCHEDULED).count(),  
        'completed': query.filter_by(status=STATUS_COMPLETED).count(),    
        'cancelled': query.filter_by(status=STATUS_CANCELLED).count()     
    }
    
    return counts

def send_notification(user_id, message, notification_type):
    try:
        pass
    except Exception as e:
        print(f"Error sending notification: {e}")
        return None

def send_email_notification(email, subject, body):
    try:
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def sanitize_input(text):
    if not text:
        return ""
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.DOTALL | re.IGNORECASE)
    text = text.strip()
    return text

def clean_phone_number(phone):
    return re.sub(r'\D', '', phone)

def paginate_query(query, page, per_page=10):
    try:
        return query.paginate(page=page, per_page=per_page, error_out=False)
    except Exception as e:
        print(f"Pagination error: {e}")
        return None

def handle_db_error(error):
    print(f"Database error: {error}")
    flash('An error occurred while processing your request. Please try again.', 'danger')

def log_activity(user_id, action, details):
    try:
        log_entry = f"[{datetime.now()}] User {user_id}: {action} - {details}"
        print(log_entry)
    except Exception as e:
        print(f"Logging error: {e}")

def init_db():
    from models import db, User, Admin, Department
    from flask import current_app
    
    db.create_all()

    admin_user = User.query.filter_by(username="admin").first()
    if not admin_user:
        try:
            admin_user = User(
                username="admin",
                email="admin@example.com",
                role="admin",
            )
            admin_user.set_password("admin123")
            db.session.add(admin_user)
            db.session.flush()
            
            admin_profile = Admin(user_id=admin_user.id)
            db.session.add(admin_profile)

            db.session.commit()
            current_app.logger.info("Created default admin user (admin/admin123).")
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Failed to create default admin: {e}")

    sample_departments = ["General Medicine", "Cardiology", "Orthopedics", "ENT", "Pediatrics"]
    for dept_name in sample_departments:
        if not Department.query.filter_by(name=dept_name).first():
            try:
                d = Department(name=dept_name)
                db.session.add(d)
            except Exception as e:
                current_app.logger.error(f"Failed to add department {dept_name}: {e}")
    try:
        db.session.commit()
        current_app.logger.info("Sample departments ensured.")
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Commit failed while adding sample departments: {e}")