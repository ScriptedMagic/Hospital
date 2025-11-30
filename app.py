import os
from flask import Flask, render_template, redirect, url_for, flash, request, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from datetime import datetime, date

from config import Config
from models import db, User, Doctor, Patient, Department, Appointment, Treatment, Admin, DoctorAvailability
from forms import LoginForm, RegistrationForm, DoctorForm, AvailabilityForm, AppointmentForm, TreatmentForm, SearchForm, ProfileForm
from utils import init_db, check_appointment_conflict, get_available_time_slots, calculate_dashboard_stats, admin_required, doctor_required, patient_required

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "auth.login"
login_manager.login_message_category = "info"

@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except Exception as e:
        app.logger.error(f"Error loading user {user_id}: {e}")
        return None

from flask import Blueprint

auth_bp = Blueprint('auth', __name__)

@auth_bp.route("/")
def index():
    if current_user.is_authenticated:
        if current_user.role == "admin":
            return redirect(url_for("admin.dashboard"))
        elif current_user.role == "doctor":
            return redirect(url_for("doctor.dashboard"))
        elif current_user.role == "patient":
            return redirect(url_for("patient.dashboard"))
    return render_template("index.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("auth.index"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter(
            (User.username == form.username.data) | (User.email == form.username.data)
        ).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember_me.data)
            flash("Logged in successfully.", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("auth.index"))
        else:
            flash("Invalid username or password.", "danger")
    return render_template("auth/login.html", form=form)

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.index"))

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("auth.index"))
    form = RegistrationForm()
    if form.validate_on_submit():
        try:
            user = User(
                username=form.username.data,
                email=form.email.data,
                role="patient"
            )
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.flush()

            patient = Patient(
                user_id=user.id,
                full_name=form.full_name.data,
                phone=form.phone.data,
                date_of_birth=form.date_of_birth.data,
                gender=form.gender.data,
                blood_group=form.blood_group.data,
                address=form.address.data
            )
            db.session.add(patient)
            db.session.commit()
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("auth.login"))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Error registering patient: {e}")
            flash("An error occurred while registering. Please try again.", "danger")
    return render_template("auth/register.html", form=form)

admin_bp = Blueprint('admin', __name__)

@admin_bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    stats = calculate_dashboard_stats()
    return render_template("admin/dashboard.html", stats=stats)

@admin_bp.route("/doctors")
@login_required
@admin_required
def doctors():
    doctors = Doctor.query.all()
    return render_template("admin/doctors/list.html", doctors=doctors)

@admin_bp.route("/doctors/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_doctor():
    form = DoctorForm()

    # Debug: confirm department choices are loaded
    print("DEPARTMENT CHOICES:", form.department.choices)

    if form.validate_on_submit():
        try:
            print("FORM DATA:", request.form)

            # ✅ FIRST CREATE USER (LOGIN ACCOUNT)
            user = User(
                username=form.email.data,
                email=form.email.data,
                role="doctor"
            )
            user.set_password(form.password.data)

            db.session.add(user)
            db.session.flush()   # ✅ Generates user.id

            doctor = Doctor(
                full_name=form.full_name.data,
                phone=form.phone_number.data,
                specialization=form.specialization.data,
                qualification=form.qualification.data,
                experience_years=form.experience.data,
                department_id=form.department.data,
                is_active=True,
                user_id=user.id
            )


            db.session.add(doctor)
            db.session.commit()

            flash("Doctor added successfully!", "success")
            return redirect(url_for("admin.doctors"))

        except Exception as e:
            db.session.rollback()
            print("ADD DOCTOR ERROR:", e)
            flash("Failed to add doctor. Check logs.", "danger")

    else:
        if request.method == "POST":
            print("FORM ERRORS:", form.errors)
            flash("Form validation failed!", "danger")

    return render_template("admin/add_doctor.html", form=form)




@admin_bp.route("/doctors/edit/<int:id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_doctor(id):
    doctor = Doctor.query.get_or_404(id)
    user = User.query.get_or_404(doctor.user_id)
    form = DoctorForm(obj=doctor)

    if form.validate_on_submit():
        try:
            # Update user email (username is typically the email)
            user.email = form.email.data
            user.username = form.email.data  # If username should match email
            
            # Only update password if a new one is provided
            if form.password.data:
                user.set_password(form.password.data)

            # Update doctor details
            doctor.full_name = form.full_name.data
            doctor.phone = form.phone_number.data
            doctor.specialization = form.specialization.data
            doctor.department_id = form.department.data
            doctor.experience_years = form.experience.data
            doctor.qualification = form.qualification.data

            db.session.commit()
            flash("Doctor updated successfully.", "success")
            return redirect(url_for("admin.doctors"))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Failed to edit doctor: {e}")
            flash("Failed to update doctor.", "danger")
    
    elif request.method == 'GET':
        # Populate form with existing data
        form.email.data = user.email
        form.full_name.data = doctor.full_name
        form.phone_number.data = doctor.phone
        form.specialization.data = doctor.specialization
        form.experience.data = doctor.experience_years
        form.qualification.data = doctor.qualification
        form.department.data = doctor.department_id
    
    return render_template("admin/manage_doctors.html", form=form, doctor=doctor)

@admin_bp.route("/doctors/delete/<int:id>")
@login_required
@admin_required
def delete_doctor(id):
    doctor = Doctor.query.get_or_404(id)
    user = User.query.get_or_404(doctor.user_id)
    try:
        db.session.delete(doctor)
        db.session.delete(user)
        db.session.commit()
        flash("Doctor and associated user deleted.", "success")
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Failed to delete doctor: {e}")
        flash("Failed to delete doctor.", "danger")
    return redirect(url_for("admin.doctors"))

@admin_bp.route("/patients")
@login_required
@admin_required
def patients():
    patients = Patient.query.all()
    return render_template("admin/patients/list.html", patients=patients)

@admin_bp.route("/patients/delete/<int:id>")
@login_required
@admin_required
def delete_patient(id):
    patient = Patient.query.get_or_404(id)
    user = User.query.get_or_404(patient.user_id)
    try:
        db.session.delete(patient)
        db.session.delete(user)
        db.session.commit()
        flash("Patient and user account deleted.", "success")
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Failed to delete patient: {e}")
        flash("Failed to delete patient.", "danger")
    return redirect(url_for("admin.patients"))

@admin_bp.route("/appointments")
@login_required
@admin_required
def appointments():
    appointments = Appointment.query.order_by(Appointment.date.desc(), Appointment.time.desc()).all()
    return render_template("admin/appointments.html", appointments=appointments,
                       status_filter=status_filter, search_query=search)

@admin_bp.route("/search", methods=["GET", "POST"])
@login_required
@admin_required
def search():
    form = SearchForm()
    results = {}
    if form.validate_on_submit():
        q = form.query.data.strip()
        if form.search_type.data == "doctor":
            results["doctors"] = Doctor.query.filter(Doctor.full_name.ilike(f"%{q}%")).all()
        elif form.search_type.data == "patient":
            results["patients"] = Patient.query.filter(Patient.full_name.ilike(f"%{q}%")).all()
        elif form.search_type.data == "appointment":
            results["appointments"] = Appointment.query.join(Doctor).join(Patient).\
                filter(
                    (Doctor.full_name.ilike(f"%{q}%")) |
                    (Patient.full_name.ilike(f"%{q}%")) |
                    (Appointment.reason.ilike(f"%{q}%"))
                ).all()
        else:
            results["doctors"] = Doctor.query.filter(Doctor.full_name.ilike(f"%{q}%")).all()
            results["patients"] = Patient.query.filter(Patient.full_name.ilike(f"%{q}%")).all()
            results["appointments"] = Appointment.query.join(Doctor).join(Patient).\
                filter(
                    (Doctor.full_name.ilike(f"%{q}%")) |
                    (Patient.full_name.ilike(f"%{q}%")) |
                    (Appointment.reason.ilike(f"%{q}%"))
                ).all()
    return render_template("admin/search.html", form=form, results=results)

doctor_bp = Blueprint('doctor', __name__)

@doctor_bp.route("/dashboard")
@login_required
@doctor_required
def dashboard():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if not doctor:
        flash("Doctor profile not found. Please contact administration.", "danger")
        logout_user()
        return redirect(url_for("auth.login"))

    today = date.today()
    from datetime import timedelta
    week_later = today + timedelta(days=7)
    
    today_appointments = Appointment.query.filter_by(
        doctor_id=doctor.id, 
        date=today
    ).order_by(Appointment.time.asc()).all()
    
    stats = {
        "my_appointments_today": len(today_appointments),
        "my_upcoming": Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.date >= today,
            Appointment.status == "scheduled"
        ).count(),
    }
    
    total_treated = Appointment.query.filter_by(
        doctor_id=doctor.id,
        status="completed"
    ).count()
    
    upcoming_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.date > today,
        Appointment.date <= week_later,
        Appointment.status == "scheduled"
    ).order_by(Appointment.date.asc()).all()
    
    upcoming_grouped = {}
    for appt in upcoming_appointments:
        if appt.date not in upcoming_grouped:
            upcoming_grouped[appt.date] = 0
        upcoming_grouped[appt.date] += 1
    
    recent_treatments = Treatment.query.filter_by(
        doctor_id=doctor.id
    ).order_by(Treatment.created_at.desc()).limit(5).all()
    
    recent_patients = []
    for treatment in recent_treatments:
        recent_patients.append({
            'patient_id': treatment.patient_id,
            'patient_name': treatment.patient.full_name,
            'date': treatment.created_at
        })
    
    availabilities = DoctorAvailability.query.filter_by(
        doctor_id=doctor.id
    ).order_by(DoctorAvailability.available_date.desc()).limit(10).all()
    
    return render_template("doctor/dashboard.html", 
                         doctor=doctor, 
                         stats=stats,
                         total_treated=total_treated,
                         today_appointments=today_appointments,
                         upcoming_grouped=upcoming_grouped,
                         recent_patients=recent_patients,
                         availabilities=availabilities)

@doctor_bp.route("/appointments")
@login_required
@doctor_required
def appointments():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    appointments = Appointment.query.filter_by(doctor_id=doctor.id).order_by(Appointment.date.asc(), Appointment.time.asc()).all()
    return render_template("doctor/appointments/list.html", appointments=appointments)

@doctor_bp.route("/appointment/<int:id>/complete", methods=["GET", "POST"])
@login_required
@doctor_required
def complete_appointment(id):
    appt = Appointment.query.get_or_404(id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    if appt.doctor_id != doctor.id:
        flash("You don't have permission to modify this appointment.", "danger")
        return abort(403)

    form = TreatmentForm()
    if form.validate_on_submit():
        try:
            appt.status = "completed"
            treatment = Treatment(
                appointment_id=appt.id,
                doctor_id=doctor.id,
                patient_id=appt.patient_id,
                diagnosis=form.diagnosis.data,
                prescription=form.prescription.data,
                notes=form.notes.data,
            )
            db.session.add(treatment)
            db.session.commit()
            flash("Appointment marked complete and treatment saved.", "success")
            return redirect(url_for("doctor.appointments"))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Failed to complete appointment: {e}")
            flash("Failed to complete appointment.", "danger")
    return render_template("doctor/appointments/complete.html", appointment=appt, form=form)

@doctor_bp.route("/appointment/<int:id>/cancel")
@login_required
@doctor_required
def cancel_appointment(id):
    appt = Appointment.query.get_or_404(id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    if appt.doctor_id != doctor.id:
        flash("You don't have permission to cancel this appointment.", "danger")
        return abort(403)
    try:
        appt.status = "cancelled"
        db.session.commit()
        flash("Appointment cancelled.", "info")
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Failed to cancel appointment: {e}")
        flash("Failed to cancel appointment.", "danger")
    return redirect(url_for("doctor.appointments"))

@doctor_bp.route("/patient/<int:id>/history")
@login_required
@doctor_required
def patient_history(id):
    patient = Patient.query.get_or_404(id)
    treatments = Treatment.query.filter_by(patient_id=patient.id).order_by(Treatment.created_at.desc()).all()
    return render_template("doctor/patients/history.html", patient=patient, treatments=treatments)

@doctor_bp.route("/availability", methods=["GET", "POST"])
@login_required
@doctor_required
def availability():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    form = AvailabilityForm()

    if form.validate_on_submit():
        try:
            availability = DoctorAvailability.query.filter_by(
                doctor_id=doctor.id,
                available_date=form.available_date.data
            ).first()

            if availability:
                availability.start_time = form.start_time.data
                availability.end_time = form.end_time.data
                flash("Availability updated.", "success")
            else:
                availability = DoctorAvailability(
                    doctor_id=doctor.id,
                    available_date=form.available_date.data,
                    start_time=form.start_time.data,
                    end_time=form.end_time.data,
                    is_available=True
                )
                db.session.add(availability)
                flash("Availability added.", "success")

            db.session.commit()
            return redirect(url_for("doctor.availability"))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Failed to set availability: {e}")
            flash("Failed to update availability.", "danger")
    
    availabilities = DoctorAvailability.query.filter_by(
        doctor_id=doctor.id
    ).order_by(DoctorAvailability.available_date.asc()).all()
    
    return render_template("doctor/availability.html", form=form, doctor=doctor, availabilities=availabilities)

@doctor_bp.route("/availability/delete/<int:id>")
@login_required
@doctor_required
def delete_availability(id):
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    availability = DoctorAvailability.query.get_or_404(id)
    
    if availability.doctor_id != doctor.id:
        flash("You don't have permission to delete this availability.", "danger")
        return abort(403)
    
    try:
        db.session.delete(availability)
        db.session.commit()
        flash("Availability deleted successfully.", "success")
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Failed to delete availability: {e}")
        flash("Failed to delete availability.", "danger")
    
    return redirect(url_for("doctor.availability"))

patient_bp = Blueprint('patient', __name__)

@patient_bp.route("/dashboard")
@login_required
@patient_required
def dashboard():
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    
    # Get upcoming appointments
    upcoming = Appointment.query.filter_by(patient_id=patient.id).filter(
        Appointment.date >= date.today(),
        Appointment.status == "scheduled"
    ).order_by(Appointment.date.asc()).all()
    
    # Get next appointment
    next_appointment = upcoming[0] if upcoming else None
    
    # Get all appointments for stats
    all_appointments = Appointment.query.filter_by(patient_id=patient.id).all()
    completed_count = sum(1 for a in all_appointments if a.status == 'completed')
    
    # Get recent appointments
    recent_appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(
        Appointment.date.desc()
    ).limit(5).all()
    
    # Get last visit
    last_visit = Appointment.query.filter_by(
        patient_id=patient.id,
        status='completed'
    ).order_by(Appointment.date.desc()).first()
    
    return render_template("patient/dashboard.html", 
                         patient=patient, 
                         upcoming=upcoming,
                         next_appointment=next_appointment,
                         completed_count=completed_count,
                         total_appointments=len(all_appointments),
                         recent_appointments=recent_appointments,
                         last_visit=last_visit)

@patient_bp.route("/book", methods=["GET", "POST"])
@login_required
@patient_required
def book():
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    form = AppointmentForm()
    doctors = Doctor.query.all()

    if form.validate_on_submit():
        appt_date = form.date.data
        appt_time_str = form.time.data
        try:
            appt_time = datetime.strptime(appt_time_str, "%H:%M").time()
        except ValueError:
            flash("Invalid time format.", "danger")
            return render_template("patient/book_appointment.html", form=form, doctors=doctors)

        if check_appointment_conflict(form.doctor.data, appt_date, appt_time):
            flash("Selected time slot is not available. Please choose another.", "warning")
            return render_template("patient/book_appointment.html", form=form, doctors=doctors)

        try:
            appt = Appointment(
                doctor_id=form.doctor.data,
                patient_id=patient.id,
                date=appt_date,
                time=appt_time,
                reason=form.reason.data,
                status="scheduled",
                created_at=datetime.utcnow(),
            )
            db.session.add(appt)
            db.session.commit()
            flash("Appointment booked successfully.", "success")
            return redirect(url_for("patient.appointments"))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Failed to book appointment: {e}")
            flash("Failed to book appointment.", "danger")
    return render_template("patient/book_appointment.html", form=form, doctors=doctors)

@patient_bp.route("/book-appointment", methods=["GET", "POST"])
@login_required
@patient_required
def book_appointment():
    return redirect(url_for("patient.book"))

@patient_bp.route("/appointments")
@login_required
@patient_required
def appointments():
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    all_appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(Appointment.date.asc(), Appointment.time.asc()).all()
    
    upcoming_appointments = [appt for appt in all_appointments if appt.date >= date.today() and appt.status == "scheduled"]
    
    return render_template("patient/appointments.html", 
                         appointments=all_appointments,
                         upcoming_appointments=upcoming_appointments)

@patient_bp.route("/my-appointments")
@login_required
@patient_required
def my_appointments():
    return redirect(url_for("patient.appointments"))

@patient_bp.route("/appointment/<int:id>/cancel", methods=["GET", "POST"])
@login_required
@patient_required
def cancel_appointment(id):
    appt = Appointment.query.get_or_404(id)
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    if appt.patient_id != patient.id:
        flash("You don't have permission to cancel this appointment.", "danger")
        return abort(403)
    try:
        if appt.status == "scheduled":
            appt.status = "cancelled"
            db.session.commit()
            flash("Appointment cancelled.", "info")
        else:
            flash(f"Appointment cannot be cancelled as its status is '{appt.status}'.", "warning")
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Failed to cancel appointment: {e}")
        flash("Failed to cancel appointment.", "danger")
    return redirect(url_for("patient.appointments"))

@patient_bp.route("/history")
@login_required
@patient_required
def history():
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    treatments = Treatment.query.filter_by(patient_id=patient.id).order_by(Treatment.created_at.desc()).all()
    return render_template("patient/history.html", treatments=treatments)

@patient_bp.route("/appointment-history")
@login_required
@patient_required
def appointment_history():
    return redirect(url_for("patient.history"))

@patient_bp.route("/profile", methods=["GET", "POST"])
@login_required
@patient_required
def profile():
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    form = ProfileForm(obj=patient)

    if form.validate_on_submit():
        try:
            patient.full_name = form.full_name.data
            patient.phone = form.phone.data
            patient.date_of_birth = form.date_of_birth.data
            patient.gender = form.gender.data
            patient.blood_group = form.blood_group.data
            patient.address = form.address.data
            db.session.commit()
            flash("Profile updated.", "success")
            return redirect(url_for("patient.dashboard"))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Failed to update profile: {e}")
            flash("Failed to update profile.", "danger")
    elif request.method == 'GET':
        form.full_name.data = patient.full_name
        form.phone.data = patient.phone
        form.date_of_birth.data = patient.date_of_birth
        form.gender.data = patient.gender
        form.blood_group.data = patient.blood_group
        form.address.data = patient.address
    return render_template("patient/profile.html", form=form, patient=patient)

@patient_bp.route("/edit-profile", methods=["GET", "POST"])
@login_required
@patient_required
def edit_profile():
    return redirect(url_for("patient.profile"))

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(doctor_bp, url_prefix='/doctor')
app.register_blueprint(patient_bp, url_prefix='/patient')

@app.errorhandler(404)
def not_found_error(error):
    return render_template("errors/404.html"), 404

@app.errorhandler(500)
def internal_error(error):
    try:
        db.session.rollback()
    except Exception:
        pass
    return render_template("errors/500.html"), 500

@app.errorhandler(403)
def forbidden_error(error):
    return render_template("errors/403.html"), 403

if __name__ == "__main__":
    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except Exception as e:
        app.logger.error(f"Failed to create instance path: {e}")

    with app.app_context():
        init_db()

    app.run(debug=True, host="0.0.0.0", port=5000)