from flask import Flask ,render_template,redirect,request,session
from flask import current_app as app
from .models import *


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
                    return redirect("/patient")
                else:
                    return "Invalid user type"
            else:
                return "Incorrect password"
        else:
            return "User does not exist"
            
    return render_template("login.html")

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
@app.route("/add_doctor",methods=["GET", "POST"])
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
    return render_template("patient_dash.html",patient=patient)














@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


