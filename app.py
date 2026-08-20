import os
from flask import Flask, render_template, request, redirect, url_for, flash, session, send_file, Response
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, Doctor, Patient
from datetime import datetime, date, timedelta
import pandas as pd
from analytics import AnalyticsManager
from ml_model import PredictionManager

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey_change_in_production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

analytics_mgr = AnalyticsManager(app=app)
prediction_mgr = PredictionManager()

@login_manager.user_loader
def load_user(user_id):
    return Doctor.query.get(int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        doctor = Doctor.query.filter_by(email=email).first()
        if doctor and check_password_hash(doctor.password_hash, password):
            login_user(doctor)
            return redirect(url_for('dashboard'))
        else:
            flash('Login failed. Check your email and password.', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        doctor = Doctor.query.filter_by(email=email).first()
        if doctor:
            flash('Email address already exists', 'danger')
            return redirect(url_for('register')) 

        new_doctor = Doctor(
            name=name,
            email=email,
            password_hash=generate_password_hash(password, method='scrypt')
        )
        db.session.add(new_doctor)
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    today = date.today()
    patients = Patient.query.filter_by(doctor_id=current_user.id).all()
    
    due_today = sum(1 for p in patients if p.followup_date == today and p.status != 'Completed')
    completed = sum(1 for p in patients if p.status == 'Completed')
    missed = sum(1 for p in patients if p.followup_date < today and p.status != 'Completed')
    
    due_patients = [p for p in patients if p.status != 'Completed' and (today - timedelta(days=7)) <= p.followup_date <= (today + timedelta(days=7))]
    due_patients.sort(key=lambda x: x.followup_date)
    
    df = analytics_mgr.get_db_data()
    metrics = analytics_mgr.calculate_metrics(df)
    if not df.empty:
        analytics_mgr.generate_disease_distribution(df)
        analytics_mgr.generate_age_distribution(df)
        
    return render_template('dashboard.html', metrics=metrics, due_today=due_today, 
                           completed=completed, missed=missed, due_patients=due_patients, today=today)

@app.route('/patients')
@login_required
def patients():
    search_query = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    
    query = Patient.query.filter_by(doctor_id=current_user.id)
    
    if search_query:
        query = query.filter(db.or_(
            Patient.name.ilike(f'%{search_query}%'),
            Patient.patient_id.ilike(f'%{search_query}%'),
            Patient.disease.ilike(f'%{search_query}%')
        ))
        
    if status_filter:
        query = query.filter_by(status=status_filter)
        
    patients_list = query.all()
    return render_template('patients.html', patients=patients_list, search=search_query, status=status_filter)

@app.route('/patient/add', methods=['GET', 'POST'])
@login_required
def add_patient():
    if request.method == 'POST':
        try:
            new_patient = Patient(
                patient_id=request.form.get('patient_id'),
                name=request.form.get('name'),
                age=int(request.form.get('age')),
                gender=request.form.get('gender'),
                phone=request.form.get('phone'),
                disease=request.form.get('disease'),
                diagnosis_date=datetime.strptime(request.form.get('diagnosis_date'), '%Y-%m-%d').date(),
                followup_date=datetime.strptime(request.form.get('followup_date'), '%Y-%m-%d').date(),
                status=request.form.get('status', 'Active'),
                notes=request.form.get('notes', ''),
                doctor_id=current_user.id
            )
            db.session.add(new_patient)
            db.session.commit()
            flash('Patient added successfully', 'success')
            return redirect(url_for('patients'))
        except Exception as e:
            flash(f'Error adding patient: {str(e)}', 'danger')
            
    return render_template('add_patient.html')

@app.route('/patient/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_patient(id):
    patient = Patient.query.get_or_404(id)
    if patient.doctor_id != current_user.id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('patients'))
        
    if request.method == 'POST':
        try:
            patient.name = request.form.get('name')
            patient.age = int(request.form.get('age'))
            patient.gender = request.form.get('gender')
            patient.phone = request.form.get('phone')
            patient.disease = request.form.get('disease')
            patient.diagnosis_date = datetime.strptime(request.form.get('diagnosis_date'), '%Y-%m-%d').date()
            patient.followup_date = datetime.strptime(request.form.get('followup_date'), '%Y-%m-%d').date()
            patient.status = request.form.get('status')
            patient.notes = request.form.get('notes')
            
            db.session.commit()
            flash('Patient updated successfully', 'success')
            return redirect(url_for('patients'))
        except Exception as e:
            flash(f'Error updating patient: {str(e)}', 'danger')
            
    return render_template('edit_patient.html', patient=patient)

@app.route('/patient/delete/<int:id>', methods=['POST'])
@login_required
def delete_patient(id):
    patient = Patient.query.get_or_404(id)
    if patient.doctor_id == current_user.id:
        db.session.delete(patient)
        db.session.commit()
        flash('Patient deleted successfully', 'success')
    return redirect(url_for('patients'))

@app.route('/analytics')
@login_required
def analytics():
    df = analytics_mgr.get_db_data()
    metrics = analytics_mgr.calculate_metrics(df)
    if not df.empty:
        analytics_mgr.generate_disease_distribution(df)
        analytics_mgr.generate_age_distribution(df)
    return render_template('analytics.html', metrics=metrics, has_data=not df.empty)

@app.route('/prediction', methods=['GET', 'POST'])
@login_required
def prediction():
    result = None
    risk = None
    
    if request.method == 'POST':
        patient_data = {
            'Age': int(request.form.get('age')),
            'Gender': request.form.get('gender'),
            'Disease Type': request.form.get('disease'),
            'Previous Follow-Ups': int(request.form.get('previous_followups')),
            'Missed Count': int(request.form.get('missed_count')),
            'Follow-Up Gap': int(request.form.get('followup_gap'))
        }
        pred, risk_pct = prediction_mgr.predict_risk(patient_data)
        if pred is not None:
            result = 'Likely to Miss' if pred == 1 else 'Likely to Attend'
            risk = round(risk_pct, 1)
        else:
            flash('Error making prediction. Model may not be trained.', 'danger')
            
    accuracy = round(prediction_mgr.accuracy * 100, 1) if hasattr(prediction_mgr, 'accuracy') and prediction_mgr.accuracy else "N/A"
            
    return render_template('prediction.html', result=result, risk=risk, accuracy=accuracy)

@app.route('/export')
@login_required
def export():
    return render_template('export.html')

@app.route('/export/download')
@login_required
def export_download():
    export_type = request.args.get('type', 'all')
    patients = Patient.query.filter_by(doctor_id=current_user.id)
    today = date.today()
    
    if export_type == 'due':
        patients = patients.filter(Patient.followup_date >= today, Patient.status != 'Completed')
    elif export_type == 'missed':
        patients = patients.filter(Patient.followup_date < today, Patient.status != 'Completed')
        
    patients = patients.all()
    
    data = [{
        'Patient ID': p.patient_id,
        'Name': p.name,
        'Age': p.age,
        'Gender': p.gender,
        'Phone': p.phone,
        'Disease': p.disease,
        'Diagnosis Date': p.diagnosis_date,
        'Follow-Up Date': p.followup_date,
        'Status': p.status,
        'Notes': p.notes
    } for p in patients]
    
    df = pd.DataFrame(data)
    csv_data = df.to_csv(index=False)
    
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-disposition": f"attachment; filename=patients_{export_type}.csv"}
    )

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=8080)
