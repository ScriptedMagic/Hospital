from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models import db, User, Doctor, Patient, Appointment, Department, Treatment
from datetime import datetime, timedelta
from functools import wraps

main = Blueprint('main', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def doctor_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'doctor':
            flash('Access denied. Doctor privileges required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def patient_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'patient':
            flash('Access denied. Patient privileges required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

# Home route
@main.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('main.admin_dashboard'))
        elif current_user.role == 'doctor':
            return redirect(url_for('main.doctor_dashboard'))
        elif current_user.role == 'patient':
            return redirect(url_for('main.patient_dashboard'))
    return render_template('index.html')

# ==================== ADMIN ROUTES ====================
@main.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    total_doctors = Doctor.query.count()
    total_patients = Patient.query.count()
    total_appointments = Appointment.query.count()
    
    # Recent appointments
    recent_appointments = Appointment.query.order_by(Appointment.date.desc(), Appointment.time.desc()).limit(10).all()
    
    # Appointments by status
    booked = Appointment.query.filter_by(status='Booked').count()
    completed = Appointment.query.filter_by(status='Completed').count()
    cancelled = Appointment.query.filter_by(status='Cancelled').count()
    
    return render_template('admin/dashboard.html',
                         total_doctors=total_doctors,
                         total_patients=total_patients,
                         total_appointments=total_appointments,
                         recent_appointments=recent_appointments,
                         booked=booked,
                         completed=completed,
                         cancelled=cancelled)

@main.route('/admin/doctors')
@login_required
@admin_required
def admin_doctors():
    search = request.args.get('search', '')
    if search:
        doctors = Doctor.query.join(User).filter(
            (User.name.ilike(f'%{search}%')) | 
            (Doctor.specialization.ilike(f'%{search}%'))
        ).all()
    else:
        doctors = Doctor.query.all()
    
    departments = Department.query.all()
    return render_template('admin/doctors.html', doctors=doctors, departments=departments)

@main.route('/admin/doctor/add', methods=['POST'])
@login_required
@admin_required
def add_doctor():
    try:
        # Create user account
        user = User(
            email=request.form.get('email'),
            name=request.form.get('name'),
            phone=request.form.get('phone'),
            role='doctor'
        )
        user.set_password(request.form.get('password'))
        db.session.add(user)
        db.session.flush()
        
        # Create doctor profile
        doctor = Doctor(
            user_id=user.id,
            specialization=request.form.get('specialization'),
            qualification=request.form.get('qualification'),
            experience=request.form.get('experience'),
            department_id=request.form.get('department_id')
        )
        db.session.add(doctor)
        db.session.commit()
        
        flash('Doctor added successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error adding doctor: {str(e)}', 'danger')
    
    return redirect(url_for('main.admin_doctors'))

@main.route('/admin/doctor/edit/<int:id>', methods=['POST'])
@login_required
@admin_required
def edit_doctor(id):
    doctor = Doctor.query.get_or_404(id)
    try:
        doctor.user.name = request.form.get('name')
        doctor.user.email = request.form.get('email')
        doctor.user.phone = request.form.get('phone')
        doctor.specialization = request.form.get('specialization')
        doctor.qualification = request.form.get('qualification')
        doctor.experience = request.form.get('experience')
        doctor.department_id = request.form.get('department_id')
        
        db.session.commit()
        flash('Doctor updated successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error updating doctor: {str(e)}', 'danger')
    
    return redirect(url_for('main.admin_doctors'))

@main.route('/admin/doctor/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete_doctor(id):
    doctor = Doctor.query.get_or_404(id)
    try:
        user = doctor.user
        db.session.delete(doctor)
        db.session.delete(user)
        db.session.commit()
        flash('Doctor removed successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error removing doctor: {str(e)}', 'danger')
    
    return redirect(url_for('main.admin_doctors'))

@main.route('/admin/patients')
@login_required
@admin_required
def admin_patients():
    search = request.args.get('search', '')
    if search:
        patients = Patient.query.join(User).filter(
            (User.name.ilike(f'%{search}%')) | 
            (User.email.ilike(f'%{search}%')) |
            (User.phone.ilike(f'%{search}%'))
        ).all()
    else:
        patients = Patient.query.all()
    
    return render_template('admin/manage_patients.html', patients=patients)

@main.route('/admin/appointments')
@login_required
@admin_required
def admin_appointments():
    status_filter = request.args.get('status', 'all')
    
    if status_filter == 'all':
        appointments = Appointment.query.order_by(Appointment.date.desc(), Appointment.time.desc()).all()
    else:
        appointments = Appointment.query.filter_by(status=status_filter.capitalize()).order_by(Appointment.date.desc(), Appointment.time.desc()).all()
    
    return render_template('admin/appointments.html', appointments=appointments, status_filter=status_filter)

# ==================== DOCTOR ROUTES ====================
@main.route('/doctor/dashboard')
@login_required
@doctor_required
def doctor_dashboard():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    # Get today's date
    today = datetime.now().date()
    week_later = today + timedelta(days=7)
    
    # Upcoming appointments for this week
    upcoming_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.date >= today,
        Appointment.date <= week_later,
        Appointment.status == 'Booked'
    ).order_by(Appointment.date, Appointment.time).all()
    
    # Today's appointments
    today_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.date == today
    ).order_by(Appointment.time).all()
    
    # All patients assigned to this doctor
    patients = Patient.query.join(Appointment).filter(Appointment.doctor_id == doctor.id).distinct().all()
    
    # Statistics
    total_appointments = Appointment.query.filter_by(doctor_id=doctor.id).count()
    completed = Appointment.query.filter_by(doctor_id=doctor.id, status='Completed').count()
    
    return render_template('doctor/dashboard.html',
                         doctor=doctor,
                         upcoming_appointments=upcoming_appointments,
                         today_appointments=today_appointments,
                         patients=patients,
                         total_appointments=total_appointments,
                         completed=completed)

@main.route('/doctor/appointments')
@login_required
@doctor_required
def doctor_appointments():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    appointments = Appointment.query.filter_by(doctor_id=doctor.id).order_by(Appointment.date.desc(), Appointment.time.desc()).all()
    
    return render_template('doctor/appointments.html', appointments=appointments, doctor=doctor)

@main.route('/doctor/appointment/<int:id>/complete', methods=['POST'])
@login_required
@doctor_required
def complete_appointment(id):
    appointment = Appointment.query.get_or_404(id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if appointment.doctor_id != doctor.id:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('main.doctor_appointments'))
    
    try:
        appointment.status = 'Completed'
        db.session.commit()
        flash('Appointment marked as completed!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('main.doctor_appointments'))

@main.route('/doctor/appointment/<int:id>/cancel', methods=['POST'])
@login_required
@doctor_required
def doctor_cancel_appointment(id):
    appointment = Appointment.query.get_or_404(id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if appointment.doctor_id != doctor.id:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('main.doctor_appointments'))
    
    try:
        appointment.status = 'Cancelled'
        db.session.commit()
        flash('Appointment cancelled!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('main.doctor_appointments'))

@main.route('/doctor/treatment/<int:appointment_id>', methods=['GET', 'POST'])
@login_required
@doctor_required
def add_treatment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if appointment.doctor_id != doctor.id:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('main.doctor_appointments'))
    
    if request.method == 'POST':
        try:
            treatment = Treatment(
                appointment_id=appointment.id,
                diagnosis=request.form.get('diagnosis'),
                prescription=request.form.get('prescription'),
                notes=request.form.get('notes')
            )
            appointment.status = 'Completed'
            
            db.session.add(treatment)
            db.session.commit()
            
            flash('Treatment details saved successfully!', 'success')
            return redirect(url_for('main.doctor_appointments'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'danger')
    
    # Get patient history
    patient_history = Treatment.query.join(Appointment).filter(
        Appointment.patient_id == appointment.patient_id
    ).order_by(Treatment.created_at.desc()).all()
    
    return render_template('doctor/treatment.html', 
                         appointment=appointment, 
                         patient_history=patient_history)

@main.route('/doctor/patient/<int:patient_id>/history')
@login_required
@doctor_required
def patient_history(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    treatments = Treatment.query.join(Appointment).filter(
        Appointment.patient_id == patient_id
    ).order_by(Treatment.created_at.desc()).all()
    
    return render_template('doctor/patient_history.html', patient=patient, treatments=treatments)

# ==================== PATIENT ROUTES ====================
@main.route('/patient/dashboard')
@login_required
@patient_required
def patient_dashboard():
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    
    # Get all departments
    departments = Department.query.all()
    
    # Upcoming appointments
    today = datetime.now().date()
    upcoming_appointments = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.date >= today,
        Appointment.status == 'Booked'
    ).order_by(Appointment.date, Appointment.time).limit(5).all()
    
    # Past appointments
    past_appointments = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.status.in_(['Completed', 'Cancelled'])
    ).order_by(Appointment.date.desc(), Appointment.time.desc()).limit(5).all()
    
    return render_template('patient/dashboard.html',
                         patient=patient,
                         departments=departments,
                         upcoming_appointments=upcoming_appointments,
                         past_appointments=past_appointments)

@main.route('/patient/doctors')
@login_required
@patient_required
def patient_doctors():
    specialization = request.args.get('specialization', '')
    search = request.args.get('search', '')
    
    query = Doctor.query.join(User)
    
    if specialization:
        query = query.filter(Doctor.specialization == specialization)
    if search:
        query = query.filter(User.name.ilike(f'%{search}%'))
    
    doctors = query.all()
    departments = Department.query.all()
    
    return render_template('patient/doctors.html', doctors=doctors, departments=departments)

@main.route('/patient/book-appointment/<int:doctor_id>', methods=['GET', 'POST'])
@login_required
@patient_required
def book_appointment(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    
    if request.method == 'POST':
        date_str = request.form.get('date')
        time_str = request.form.get('time')
        
        try:
            appointment_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            appointment_time = datetime.strptime(time_str, '%H:%M').time()
            
            # Check for conflicts
            existing = Appointment.query.filter_by(
                doctor_id=doctor_id,
                date=appointment_date,
                time=appointment_time,
                status='Booked'
            ).first()
            
            if existing:
                flash('This time slot is already booked. Please choose another.', 'warning')
                return redirect(url_for('main.book_appointment', doctor_id=doctor_id))
            
            appointment = Appointment(
                patient_id=patient.id,
                doctor_id=doctor.id,
                date=appointment_date,
                time=appointment_time,
                reason=request.form.get('reason'),
                status='Booked'
            )
            
            db.session.add(appointment)
            db.session.commit()
            
            flash('Appointment booked successfully!', 'success')
            return redirect(url_for('main.patient_appointments'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error booking appointment: {str(e)}', 'danger')
    
    # Get next 7 days for booking
    today = datetime.now().date()
    available_dates = [(today + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(7)]
    
    return render_template('patient/book_appointment.html', doctor=doctor, available_dates=available_dates)

@main.route('/patient/appointments')
@login_required
@patient_required
def patient_appointments():
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(Appointment.date.desc(), Appointment.time.desc()).all()
    
    return render_template('patient/appointments.html', appointments=appointments)

@main.route('/patient/appointment/<int:id>/cancel', methods=['POST'])
@login_required
@patient_required
def cancel_appointment(id):
    appointment = Appointment.query.get_or_404(id)
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    
    if appointment.patient_id != patient.id:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('main.patient_appointments'))
    
    try:
        appointment.status = 'Cancelled'
        db.session.commit()
        flash('Appointment cancelled successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('main.patient_appointments'))

@main.route('/patient/history')
@login_required
@patient_required
def patient_treatment_history():
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    
    treatments = Treatment.query.join(Appointment).filter(
        Appointment.patient_id == patient.id,
        Appointment.status == 'Completed'
    ).order_by(Treatment.created_at.desc()).all()
    
    return render_template('patient/history.html', treatments=treatments)

@main.route('/patient/profile', methods=['GET', 'POST'])
@login_required
@patient_required
def patient_profile():
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    
    if request.method == 'POST':
        try:
            current_user.name = request.form.get('name')
            current_user.phone = request.form.get('phone')
            patient.age = request.form.get('age')
            patient.gender = request.form.get('gender')
            patient.address = request.form.get('address')
            patient.blood_group = request.form.get('blood_group')
            
            db.session.commit()
            flash('Profile updated successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'danger')
    
    return render_template('patient/profile.html', patient=patient)