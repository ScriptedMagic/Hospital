from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import db, User, Doctor, Patient, Appointment, Department, Treatment
from datetime import datetime, timedelta

api = Blueprint('api', __name__, url_prefix='/api')

# ==================== DEPARTMENT API ====================
@api.route('/departments', methods=['GET'])
def get_departments():
    """Get all departments"""
    try:
        departments = Department.query.all()
        return jsonify({
            'success': True,
            'data': [{
                'id': dept.id,
                'name': dept.name,
                'description': dept.description,
                'doctors_count': len(dept.doctors)
            } for dept in departments]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api.route('/departments/<int:id>', methods=['GET'])
def get_department(id):
    """Get single department details"""
    try:
        dept = Department.query.get_or_404(id)
        return jsonify({
            'success': True,
            'data': {
                'id': dept.id,
                'name': dept.name,
                'description': dept.description,
                'doctors': [{
                    'id': doctor.id,
                    'name': doctor.user.name,
                    'specialization': doctor.specialization,
                    'experience': doctor.experience
                } for doctor in dept.doctors]
            }
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 404

# ==================== DOCTOR API ====================
@api.route('/doctors', methods=['GET'])
def get_doctors():
    """Get all doctors with optional filters"""
    try:
        specialization = request.args.get('specialization')
        department_id = request.args.get('department_id')
        
        query = Doctor.query
        
        if specialization:
            query = query.filter(Doctor.specialization.ilike(f'%{specialization}%'))
        if department_id:
            query = query.filter_by(department_id=department_id)
        
        doctors = query.all()
        
        return jsonify({
            'success': True,
            'count': len(doctors),
            'data': [{
                'id': doctor.id,
                'name': doctor.user.name,
                'email': doctor.user.email,
                'phone': doctor.user.phone,
                'specialization': doctor.specialization,
                'qualification': doctor.qualification,
                'experience': doctor.experience,
                'department': doctor.department.name if doctor.department else None
            } for doctor in doctors]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api.route('/doctors/<int:id>', methods=['GET'])
def get_doctor(id):
    """Get single doctor details"""
    try:
        doctor = Doctor.query.get_or_404(id)
        
        # Get upcoming availability (next 7 days)
        today = datetime.now().date()
        week_later = today + timedelta(days=7)
        
        appointments = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.date >= today,
            Appointment.date <= week_later,
            Appointment.status == 'Booked'
        ).all()
        
        return jsonify({
            'success': True,
            'data': {
                'id': doctor.id,
                'name': doctor.user.name,
                'email': doctor.user.email,
                'phone': doctor.user.phone,
                'specialization': doctor.specialization,
                'qualification': doctor.qualification,
                'experience': doctor.experience,
                'department': {
                    'id': doctor.department.id,
                    'name': doctor.department.name
                } if doctor.department else None,
                'booked_slots': [{
                    'date': app.date.strftime('%Y-%m-%d'),
                    'time': app.time.strftime('%H:%M')
                } for app in appointments]
            }
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 404

# ==================== PATIENT API ====================
@api.route('/patients', methods=['GET'])
@login_required
def get_patients():
    """Get all patients (Admin only)"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    try:
        patients = Patient.query.all()
        return jsonify({
            'success': True,
            'count': len(patients),
            'data': [{
                'id': patient.id,
                'name': patient.user.name,
                'email': patient.user.email,
                'phone': patient.user.phone,
                'age': patient.age,
                'gender': patient.gender,
                'blood_group': patient.blood_group
            } for patient in patients]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api.route('/patients/<int:id>', methods=['GET'])
@login_required
def get_patient(id):
    """Get single patient details"""
    try:
        patient = Patient.query.get_or_404(id)
        
        # Check authorization
        if current_user.role == 'patient' and patient.user_id != current_user.id:
            return jsonify({'success': False, 'error': 'Unauthorized'}), 403
        
        return jsonify({
            'success': True,
            'data': {
                'id': patient.id,
                'name': patient.user.name,
                'email': patient.user.email,
                'phone': patient.user.phone,
                'age': patient.age,
                'gender': patient.gender,
                'blood_group': patient.blood_group,
                'address': patient.address,
                'medical_history': patient.medical_history
            }
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 404

# ==================== APPOINTMENT API ====================
@api.route('/appointments', methods=['GET'])
@login_required
def get_appointments():
    """Get appointments based on user role"""
    try:
        if current_user.role == 'admin':
            appointments = Appointment.query.all()
        elif current_user.role == 'doctor':
            doctor = Doctor.query.filter_by(user_id=current_user.id).first()
            appointments = Appointment.query.filter_by(doctor_id=doctor.id).all()
        elif current_user.role == 'patient':
            patient = Patient.query.filter_by(user_id=current_user.id).first()
            appointments = Appointment.query.filter_by(patient_id=patient.id).all()
        else:
            return jsonify({'success': False, 'error': 'Invalid role'}), 403
        
        return jsonify({
            'success': True,
            'count': len(appointments),
            'data': [{
                'id': app.id,
                'patient_name': app.patient.user.name,
                'doctor_name': app.doctor.user.name,
                'date': app.date.strftime('%Y-%m-%d'),
                'time': app.time.strftime('%H:%M'),
                'status': app.status,
                'reason': app.reason
            } for app in appointments]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api.route('/appointments/<int:id>', methods=['GET'])
@login_required
def get_appointment(id):
    """Get single appointment details"""
    try:
        appointment = Appointment.query.get_or_404(id)
        
        # Check authorization
        if current_user.role == 'patient':
            patient = Patient.query.filter_by(user_id=current_user.id).first()
            if appointment.patient_id != patient.id:
                return jsonify({'success': False, 'error': 'Unauthorized'}), 403
        elif current_user.role == 'doctor':
            doctor = Doctor.query.filter_by(user_id=current_user.id).first()
            if appointment.doctor_id != doctor.id:
                return jsonify({'success': False, 'error': 'Unauthorized'}), 403
        
        data = {
            'id': appointment.id,
            'patient': {
                'id': appointment.patient.id,
                'name': appointment.patient.user.name,
                'age': appointment.patient.age,
                'gender': appointment.patient.gender
            },
            'doctor': {
                'id': appointment.doctor.id,
                'name': appointment.doctor.user.name,
                'specialization': appointment.doctor.specialization
            },
            'date': appointment.date.strftime('%Y-%m-%d'),
            'time': appointment.time.strftime('%H:%M'),
            'status': appointment.status,
            'reason': appointment.reason
        }
        
        # Include treatment if completed
        if appointment.treatment:
            data['treatment'] = {
                'diagnosis': appointment.treatment.diagnosis,
                'prescription': appointment.treatment.prescription,
                'notes': appointment.treatment.notes
            }
        
        return jsonify({'success': True, 'data': data}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 404

@api.route('/appointments', methods=['POST'])
@login_required
def create_appointment():
    """Create new appointment (Patient only)"""
    if current_user.role != 'patient':
        return jsonify({'success': False, 'error': 'Only patients can book appointments'}), 403
    
    try:
        data = request.get_json()
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        
        # Validate required fields
        required = ['doctor_id', 'date', 'time']
        if not all(field in data for field in required):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        # Parse date and time
        appointment_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
        appointment_time = datetime.strptime(data['time'], '%H:%M').time()
        
        # Check for conflicts
        existing = Appointment.query.filter_by(
            doctor_id=data['doctor_id'],
            date=appointment_date,
            time=appointment_time,
            status='Booked'
        ).first()
        
        if existing:
            return jsonify({'success': False, 'error': 'Time slot already booked'}), 400
        
        # Create appointment
        appointment = Appointment(
            patient_id=patient.id,
            doctor_id=data['doctor_id'],
            date=appointment_date,
            time=appointment_time,
            reason=data.get('reason', ''),
            status='Booked'
        )
        
        db.session.add(appointment)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Appointment booked successfully',
            'data': {
                'id': appointment.id,
                'date': appointment.date.strftime('%Y-%m-%d'),
                'time': appointment.time.strftime('%H:%M')
            }
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@api.route('/appointments/<int:id>', methods=['PUT'])
@login_required
def update_appointment(id):
    """Update appointment status"""
    try:
        appointment = Appointment.query.get_or_404(id)
        data = request.get_json()
        
        # Authorization check
        if current_user.role == 'patient':
            patient = Patient.query.filter_by(user_id=current_user.id).first()
            if appointment.patient_id != patient.id:
                return jsonify({'success': False, 'error': 'Unauthorized'}), 403
        elif current_user.role == 'doctor':
            doctor = Doctor.query.filter_by(user_id=current_user.id).first()
            if appointment.doctor_id != doctor.id:
                return jsonify({'success': False, 'error': 'Unauthorized'}), 403
        
        # Update allowed fields
        if 'status' in data:
            appointment.status = data['status']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Appointment updated successfully',
            'data': {
                'id': appointment.id,
                'status': appointment.status
            }
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@api.route('/appointments/<int:id>', methods=['DELETE'])
@login_required
def delete_appointment(id):
    """Cancel appointment"""
    try:
        appointment = Appointment.query.get_or_404(id)
        
        # Authorization check
        if current_user.role == 'patient':
            patient = Patient.query.filter_by(user_id=current_user.id).first()
            if appointment.patient_id != patient.id:
                return jsonify({'success': False, 'error': 'Unauthorized'}), 403
        
        appointment.status = 'Cancelled'
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Appointment cancelled successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== TREATMENT API ====================
@api.route('/treatments', methods=['GET'])
@login_required
def get_treatments():
    """Get treatment history"""
    try:
        if current_user.role == 'patient':
            patient = Patient.query.filter_by(user_id=current_user.id).first()
            treatments = Treatment.query.join(Appointment).filter(
                Appointment.patient_id == patient.id
            ).all()
        elif current_user.role == 'doctor':
            doctor = Doctor.query.filter_by(user_id=current_user.id).first()
            treatments = Treatment.query.join(Appointment).filter(
                Appointment.doctor_id == doctor.id
            ).all()
        elif current_user.role == 'admin':
            treatments = Treatment.query.all()
        else:
            return jsonify({'success': False, 'error': 'Invalid role'}), 403
        
        return jsonify({
            'success': True,
            'count': len(treatments),
            'data': [{
                'id': treatment.id,
                'appointment_id': treatment.appointment_id,
                'patient_name': treatment.appointment.patient.user.name,
                'doctor_name': treatment.appointment.doctor.user.name,
                'date': treatment.appointment.date.strftime('%Y-%m-%d'),
                'diagnosis': treatment.diagnosis,
                'prescription': treatment.prescription,
                'notes': treatment.notes
            } for treatment in treatments]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== STATISTICS API ====================
@api.route('/stats/dashboard', methods=['GET'])
@login_required
def get_dashboard_stats():
    """Get dashboard statistics based on role"""
    try:
        if current_user.role == 'admin':
            stats = {
                'total_doctors': Doctor.query.count(),
                'total_patients': Patient.query.count(),
                'total_appointments': Appointment.query.count(),
                'booked_appointments': Appointment.query.filter_by(status='Booked').count(),
                'completed_appointments': Appointment.query.filter_by(status='Completed').count(),
                'cancelled_appointments': Appointment.query.filter_by(status='Cancelled').count()
            }
        elif current_user.role == 'doctor':
            doctor = Doctor.query.filter_by(user_id=current_user.id).first()
            stats = {
                'total_appointments': Appointment.query.filter_by(doctor_id=doctor.id).count(),
                'today_appointments': Appointment.query.filter_by(
                    doctor_id=doctor.id,
                    date=datetime.now().date()
                ).count(),
                'completed': Appointment.query.filter_by(
                    doctor_id=doctor.id,
                    status='Completed'
                ).count(),
                'pending': Appointment.query.filter_by(
                    doctor_id=doctor.id,
                    status='Booked'
                ).count()
            }
        elif current_user.role == 'patient':
            patient = Patient.query.filter_by(user_id=current_user.id).first()
            stats = {
                'total_appointments': Appointment.query.filter_by(patient_id=patient.id).count(),
                'upcoming': Appointment.query.filter(
                    Appointment.patient_id == patient.id,
                    Appointment.date >= datetime.now().date(),
                    Appointment.status == 'Booked'
                ).count(),
                'completed': Appointment.query.filter_by(
                    patient_id=patient.id,
                    status='Completed'
                ).count()
            }
        
        return jsonify({'success': True, 'data': stats}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500