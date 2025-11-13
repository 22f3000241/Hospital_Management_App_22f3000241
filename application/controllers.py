from flask import Flask ,render_template,redirect,request,session
from flask import current_app as app
from .models import *
from datetime import datetime


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password=request.form.get("password")
        this_user= User.query.filter_by(username=username).first() #lhs--> table data , rhs--->form data 
        if this_user:
            if this_user.password == password:
                session['user_id']=this_user.id
                session['user_type']=this_user.type

                if this_user.type == 'admin':
                    return redirect("/admin")
                elif this_user.type == 'doctor':
                    return redirect("/doctor")
                elif this_user.type == 'patient':
                    patient=Patient(user_id=this_user.id,full_name=username)
                    db.session.add(patient)
                    db.session.commit()
                    return redirect("/patient")
                else:
                    return "Invalid user type"
            else:
                return "Incorrect password"
        else:
            return "User does not exist"
            
    return render_template("login.html")


@app.route("/register",methods=["GET","POST"])
def register():
    if request.method=="POST":
        username=request.form["name"]
        email=request.form["email"]
        password=request.form["password"]
        
        user_name=User.query.filter_by(username=username).first()
        user_email=User.query.filter_by(email=email).first()

        if user_name or user_email:
            return render_template("exists.html")
        else:
            user=User(username=username,email=email,password=password)
            db.session.add(user)
            db.session.commit()
        return redirect("/login")
    return render_template("register.html")




@app.route("/admin")
def admin():
    registered_doctors = Doctor.query.all()
    registered_patients = Patient.query.all()
    registered_appointments = Appointment.query.all()

    return render_template(
        "admin_dash.html",
        registered_doctors=registered_doctors,
        registered_patients=registered_patients,
        registered_appointments=registered_appointments
    )

@app.route("/search")
def search():
    search_word=request.args.get("search")
    key=request.args.get("key")
    if key=="Doctor":
        results=Doctor.query.filter(Doctor.full_name.ilike(f"%{search_word}%"))
    else:
        results=Doctor.query.filter(Doctor.full_name.ilike(f"%{search_word}%"))
    return render_template("results.html",results=results,key=key)

@app.route('/delete_doctor/<int:doctor_id>', methods=['GET', 'POST'])
def delete_doctor(doctor_id):
    doctor = Doctor.query.get(doctor_id)
    db.session.delete(doctor)
    db.session.commit()
    return redirect("/admin")

@app.route('/delete_patient/<int:patient_id>',methods=['GET', 'POST'])
def delete_patient(patient_id):
    patient=Patient.query.get(patient_id)
    db.session.delete(patient)
    db.session.commit()
    return redirect("/admin")

@app.route('/edit_doctor/<int:doctor_id>',methods=['GET'])
def edit_doctor(doctor_id):
    doctor=Doctor.query.get(doctor_id)
    return render_template('edit_doctor.html',doctor=doctor)

@app.route('/edit_patient/<int:patient_id>',methods=['GET'])
def edit_patient(patient_id):
    patient=Patient.query.get(patient_id)
    return render_template('edit_patient.html',patient=patient)

@app.route('/update_doctor/<int:doctor_id>',methods=['POST'])
def update_doctor(doctor_id):
    doctor=Doctor.query.get(doctor_id)
    doctor.full_name=request.form['full_name']
    doctor.specialization=request.form['specialization']
    doctor.user_id=request.form['user_id']
    doctor.email=request.form['email']
    doctor.dept_id = request.form['dept_id']
    doctor.bio = request.form['bio']
    doctor.is_available = 'is_available' in request.form
    db.session.commit()
    return redirect("/admin")

@app.route('/update_patient/<int:patient_id>',methods=['POST'])
def update_patient(patient_id):
    patient=Patient.query.get(patient_id)
    patient.user_id=request.form['user_id']
    patient.full_name=request.form['full_name']
    patient.gender=request.form['gender']
    
    patient.contact=request.form['contact']
    patient.email=request.form['email']
    patient.address=request.form['address']
    patient.blood_group=request.form['blood_group']
    
    dob=request.form['dob']
    if dob=='None' or dob=='':
        patient.dob=None
    else:
        patient.dob=datetime.strptime(dob,"%d-%Y-%m").date()


    db.session.commit()
    return redirect("/admin")


@app.route("/add_doctor",methods=["GET","POST"])
def add_doctor():
    if request.method=="POST":
        full_name=request.form.get("full_name")
        specialization=request.form.get("specialization")
        dept_id = request.form.get("dept_id")
        experience_years=request.form.get("experience_years")
        user_id = request.form.get("user_id")
        email=request.form.get("email")
        bio = request.form.get("bio")
        is_available = True if request.form.get("is_available") else False
        

        new_doctor=Doctor(user_id=user_id,full_name=full_name,specialization=specialization,experience_years=experience_years,dept_id=dept_id,email=email,bio=bio,is_available=is_available)
        db.session.add(new_doctor)
        db.session.commit()

        return redirect("/admin")
    return render_template("add_doc.html")
    


@app.route("/doctor")
def doctor_dashboard():
    user_id = session.get('user_id')
    if not user_id:
        return redirect('/login')
    doctor = Doctor.query.filter_by(user_id=user_id).first()
    if not doctor:
        return "Doctor not found", 404
    return render_template("doctor_dash.html", doctor=doctor)


    
@app.route("/patient")
def patient_dashboard():
    user_id=session.get('user_id')
    if not user_id:
        return redirect("/login")  
    
    patient=Patient.query.filter_by(user_id=user_id).first()
    if not patient:
        return "Patient not found!"
    
    doctors = Doctor.query.all()
    branches = db.session.query(Doctor.specialization).distinct().all()
    branches = [b[0] for b in branches]  # list-tup to string

    return render_template("patient_dash.html",patient=patient,doctors=doctors,branches=branches)
    

@app.route('/patient-request/<specialization>')
def view_specialization(specialization):
    doctors=Doctor.query.filter_by(specialization=specialization).all()
    return render_template("doctor_branch.html",doctors=doctors,specialization=specialization)
    

    















@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


