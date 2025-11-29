from .database import db

class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    username = db.Column(db.String(), unique=True, nullable=False)
    email = db.Column(db.String(), unique=True, nullable=False)
    password = db.Column(db.String(), nullable=False)
    role = db.Column(db.String(), default='patient') # admin, doctor, or patient



class Patient(db.Model):
    __tablename__ = 'patient'
    patient_id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False,unique=True)
    full_name = db.Column(db.String(), nullable=False)
    gender = db.Column(db.String())
    dob = db.Column(db.Date)
    contact = db.Column(db.String())
    email = db.Column(db.String())
    address = db.Column(db.Text)
    blood_group = db.Column(db.String())
    appointments = db.relationship('Appointment', backref='patient', cascade='all, delete-orphan')


class Department(db.Model):
    __tablename__ = 'department'
    dept_id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    dept_name = db.Column(db.String(100), unique=True)
    description = db.Column(db.Text)
    doctors = db.relationship('Doctor', backref='department', cascade='all, delete-orphan')


class Doctor(db.Model):
    __tablename__ = 'doctor'
    doctor_id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'),unique=True)
    full_name = db.Column(db.String())
    dept_id = db.Column(db.Integer, db.ForeignKey('department.dept_id'))
    experience_years = db.Column(db.Integer)
    email = db.Column(db.String())
    bio = db.Column(db.Text)
    is_available = db.Column(db.Boolean, default=True)
    appointments = db.relationship('Appointment', backref='doctor', cascade='all, delete-orphan')
    availability = db.relationship('DoctorAvailability', backref='doctor', cascade='all, delete-orphan')


class DoctorAvailability(db.Model):
    __tablename__ = 'doctor_availability'
    availability_id = db.Column(db.Integer, primary_key=True)
    day_of_week = db.Column(db.String(10), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.doctor_id', ondelete='CASCADE'))
    morning_slot = db.Column(db.Boolean, default=False)
    afternoon_slot = db.Column(db.Boolean, default=False)
    evening_slot = db.Column(db.Boolean, default=False)


class Appointment(db.Model):
    __tablename__ = 'appointment'
    appointment_id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.patient_id', ondelete='CASCADE'))
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.doctor_id', ondelete='CASCADE'))
    dept_id = db.Column(db.Integer, db.ForeignKey('department.dept_id'))
    appointment_day = db.Column(db.String(10), nullable=False)
    appointment_slot = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default='booked')
    treatment = db.relationship('Treatment', backref='appointment', uselist=False, cascade='all, delete-orphan')
    department = db.relationship('Department')

class Treatment(db.Model):
    __tablename__ = 'treatment'
    treatment_id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.appointment_id', ondelete='CASCADE'))
    diagnosis = db.Column(db.Text)
    medicine = db.Column(db.Text)
    test_done = db.Column(db.Boolean,default=False)

    



