from flask import Flask ,render_template,redirect,request,session
from flask import current_app as app
from .models import *
from datetime import datetime
import matplotlib.pyplot as  plt


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password=request.form.get("password")
        this_user= User.query.filter_by(username=username).first() #lhs--> table data , rhs--->form data 
        if this_user:
            if this_user.password == password:
                session['user_id']=this_user.id
                session['user_role']=this_user.role

                if this_user.role == 'admin':
                    return redirect("/admin")
                elif this_user.role == 'doctor':
                    return redirect("/doctor")
                elif this_user.role == 'patient':
                    patient=Patient.query.filter_by(user_id=this_user.id).first()

                    if not patient:
                        patient=Patient(user_id=this_user.id,full_name=username)
                        db.session.add(patient)
                        db.session.commit()
                    return redirect("/patient")
                else:
                    return "Invalid user type"
            else:
                return render_template("incorrect_pass.html")
        else:
            return render_template("not_exists.html")
            
    return render_template("login.html")

@app.route("/")
def home():
    return redirect("/login")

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
    search_word = request.args.get("search")
    key = request.args.get("key")
    results = []  
    if key == "doctor":
        results = Doctor.query.filter(Doctor.full_name.ilike(f"%{search_word}%")).all()
    elif key == "patient":
        results = Patient.query.filter(Patient.full_name.ilike(f"%{search_word}%")).all()

    return render_template("results.html", results=results, key=key)


@app.route('/delete_doctor/<int:doctor_id>', methods=['GET', 'POST'])
def delete_doctor(doctor_id):
    doctor = Doctor.query.get(doctor_id)
    user=User.query.get(doctor.user_id)

    if user:
        db.session.delete(user)
    
    db.session.delete(doctor)
    db.session.commit()
    return redirect("/admin")

@app.route('/delete_patient/<int:patient_id>',methods=['GET', 'POST'])
def delete_patient(patient_id):
    patient=Patient.query.get(patient_id)
    user=User.query.get(patient.user_id)
    if user:
        db.session.delete(user)

    db.session.delete(patient)
    
    db.session.commit()
    return redirect("/admin")

@app.route('/edit_doctor/<int:doctor_id>',methods=['GET'])
def edit_doctor(doctor_id):
    doctor=Doctor.query.get(doctor_id)
    return render_template('edit_doctor.html',doctor=doctor)

@app.route('/edit_patient/<int:patient_id>',methods=['GET','POST'])
def edit_patient(patient_id):
    patient=Patient.query.get(patient_id)
    role = request.args.get('role')  # admin OR patient

    if request.method =='POST':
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
            
            patient.dob=datetime.strptime(dob,"%Y-%m-%d").date()

       db.session.commit()


       if role == 'admin':
            
            return redirect('/admin')
       
       else:
            

            return redirect('/patient')
       
    return render_template('edit_patient.html',patient=patient)

@app.route('/update_doctor/<int:doctor_id>',methods=['POST'])
def update_doctor(doctor_id):
    doctor=Doctor.query.get(doctor_id)
    doctor.full_name=request.form['full_name']
    doctor.email=request.form['email']
    doctor.bio = request.form['bio']
    doctor.is_available = 'is_available' in request.form
    db.session.commit()
    return redirect("/admin")



@app.route("/add_doctor",methods=["GET","POST"])
def add_doctor():
    if request.method=="POST":
        username=request.form.get("email")
        password=request.form.get("password")
        email=request.form.get("email")
        user=User(username=email,password=password,email=email,role="doctor")
        db.session.add(user)
        db.session.commit()

        dept_id = request.form.get("dept_id")
        full_name=request.form.get("full_name")

        new_doctor=Doctor(user_id=user.id,full_name=full_name,experience_years=request.form.get("experience"),dept_id=dept_id,email=request.form.get("email"),bio=request.form.get("bio"),is_available=bool(request.form.get("is_available")))
        db.session.add(new_doctor)
        db.session.commit()


        days=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
         
        for d in days:
            availability=DoctorAvailability(doctor_id=new_doctor.doctor_id,day_of_week=d,morning_slot=False,afternoon_slot=False,evening_slot=False)
            db.session.add(availability)
        
        db.session.commit()
        return redirect("/admin")
    
    departments=Department.query.all()
    return render_template("add_doc.html",departments=departments)
    


@app.route("/doctor")
def doctor_dashboard():
    user_id = session.get('user_id')
    
    appointments = Appointment.query.all()
    doctor = Doctor.query.filter_by(user_id=user_id).first()
    
    if not user_id:
        return redirect('/login')
    
    appointments = Appointment.query.filter_by(doctor_id=doctor.doctor_id,status="booked").all()
    assigned_patients=Appointment.query.filter_by(doctor_id=doctor.doctor_id,status="completed").all()

    if not doctor:
        return "Doctor not found", 404
    return render_template("doctor_dash.html", doctor=doctor,appointments=appointments,assigned_patients=assigned_patients)

@app.route("/doctor_set_avail/<int:doctor_id>",methods=['GET','POST'])

def doc_set_avail(doctor_id):
    doctor=Doctor.query.get(doctor_id)

    if request.method=="POST":

        lis=DoctorAvailability.query.filter_by(doctor_id=doctor_id).all()

        for slot in lis:
            day=slot.day_of_week

            slot.morning_slot=True if request.form.get(f"{day}_morning") else False
            slot.afternoon_slot = True if request.form.get(f"{day}_afternoon") else False
            slot.evening_slot = True if request.form.get(f"{day}_evening") else False

        db.session.commit()
        return redirect(f"/doctor_schedule/{doctor_id}")
    lis = DoctorAvailability.query.filter_by(doctor_id=doctor_id).all()
    week = {slot.day_of_week: slot for slot in lis}

    return render_template("doctor_set_avail.html", doctor=doctor, week=week)

@app.route("/patient_update/<int:appointment_id>",methods=['GET','POST'])

def patient_update(appointment_id):
    appointment=Appointment.query.get(appointment_id)
    
    if appointment.treatment is None:
        new_treat=Treatment(appointment_id=appointment_id,diagnosis="",medicine="",test_done=False)
        db.session.add(new_treat)
        db.session.commit()
    
    treat = appointment.treatment

    if request.method == 'POST':
        treat.diagnosis=request.form.get("diagnosis")
        treat.medicine=request.form.get("medicine")

        treat.test_done ="test_done" in request.form

       

        db.session.commit()

        return redirect("/doctor")
    
    return render_template("update_patient_hist.html",appointment = appointment,treatment = treat,patient = appointment.patient,doctor = appointment.doctor,dept = appointment.department)

@app.route("/patient_hist/<int:appointment_id>",methods=['GET','POST'])

def patient_hist(appointment_id):
    appointment=Appointment.query.get(appointment_id)
    role = request.args.get('role') 
    treat = appointment.treatment

    
    return render_template("patient_hist.html",appointment = appointment,treatment = treat,patient = appointment.patient,doctor = appointment.doctor,dept = appointment.department,role=role)

@app.route("/no_history")
def no_history():
    role = request.args.get("role")
    return render_template("no_history.html", role=role)



    
@app.route("/patient")
def patient_dashboard():
    user_id=session.get('user_id')
    if not user_id:
        return redirect("/login")  
    
    patient=Patient.query.filter_by(user_id=user_id).first()
    if not patient:
        return "Patient not found!"
    
    departments=Department.query.all()
    completed_appointments=Appointment.query.filter_by( patient_id=patient.patient_id, status="completed").all()
    
    latest_appointment = completed_appointments[-1] if completed_appointments else None
    

    if latest_appointment:
        history_link = f"/patient_hist/{latest_appointment.appointment_id}?role=patient"
    else:
        history_link = "/no_history?role=patient"
    return render_template("patient_dash.html",patient=patient,departments=departments,latest_appointment=latest_appointment, history_link=history_link)

@app.route("/cancel/<int:appointment_id>")
def cancel_appointment(appointment_id):

    appointment = Appointment.query.get(appointment_id)
    
    db.session.delete(appointment)
    db.session.commit()
    return redirect("/patient")

@app.route('/view_doctor/<int:dept_id>',methods=['GET'])
def view_doctor(dept_id):
    department=Department.query.get(dept_id)
    doctors=Doctor.query.filter_by(dept_id=dept_id).all()
    return render_template("doctors_list.html",doctors=doctors,dept_id=dept_id,department=department)

@app.route('/doctor_schedule/<int:doctor_id>',methods=['GET'])
def doctor_schedule(doctor_id):
    doctor=Doctor.query.get(doctor_id)
    

    week = {
        "Monday":    {"morning_slot": False, "afternoon_slot": False, "evening_slot": False},
        "Tuesday":   {"morning_slot": False, "afternoon_slot": False, "evening_slot": False},
        "Wednesday": {"morning_slot": False, "afternoon_slot": False, "evening_slot": False},
        "Thursday":  {"morning_slot": False, "afternoon_slot": False, "evening_slot": False},
        "Friday":    {"morning_slot": False, "afternoon_slot": False, "evening_slot": False},
        "Saturday":  {"morning_slot": False, "afternoon_slot": False, "evening_slot": False},
        "Sunday":    {"morning_slot": False, "afternoon_slot": False, "evening_slot": False},
    }

    avail=DoctorAvailability.query.filter_by(doctor_id=doctor_id).all()
    
    for slot in avail:
        day=slot.day_of_week
        
        if day in week:
            week[day]['morning_slot']=slot.morning_slot
            week[day]['afternoon_slot'] = slot.afternoon_slot
            week[day]['evening_slot']=slot.evening_slot


    return render_template("doctor_schedule.html",doctor=doctor,week=week)


@app.route('/check_avail/<int:doctor_id>',methods=['GET'])
def check_avail(doctor_id):
    doctor=Doctor.query.get(doctor_id)
    

    week = {
        "Monday":    {"morning_slot": False, "afternoon_slot": False, "evening_slot": False},
        "Tuesday":   {"morning_slot": False, "afternoon_slot": False, "evening_slot": False},
        "Wednesday": {"morning_slot": False, "afternoon_slot": False, "evening_slot": False},
        "Thursday":  {"morning_slot": False, "afternoon_slot": False, "evening_slot": False},
        "Friday":    {"morning_slot": False, "afternoon_slot": False, "evening_slot": False},
        "Saturday":  {"morning_slot": False, "afternoon_slot": False, "evening_slot": False},
        "Sunday":    {"morning_slot": False, "afternoon_slot": False, "evening_slot": False},
    }

    avail=DoctorAvailability.query.filter_by(doctor_id=doctor_id).all()
    
    for slot in avail:
        day=slot.day_of_week
        
        if day in week:
            week[day]['morning_slot']=slot.morning_slot
            week[day]['afternoon_slot'] = slot.afternoon_slot
            week[day]['evening_slot']=slot.evening_slot


    return render_template("doctor_avail.html",doctor=doctor,week=week,dept_id=doctor.dept_id )



@app.route('/book/<int:doctor_id>/<day>/<slot>',methods=['GET'])
def book_appointment(doctor_id,day,slot):
    user_id=session.get("user_id")
    patient=Patient.query.filter_by(user_id=user_id).first()
    doctor=Doctor.query.get(doctor_id)
    
    existing=Appointment.query.filter_by(patient_id=patient.patient_id,doctor_id=doctor_id,appointment_day=day,appointment_slot=slot).first()


    if existing:
        return "You already booked this slot."
    

    appo = Appointment(
        patient_id=patient.patient_id,
        doctor_id=doctor_id,
        dept_id=Doctor.query.get(doctor_id).dept_id,
        appointment_day=day,
        appointment_slot=slot,
        status="booked"
    )
    db.session.add(appo)
    db.session.commit()

    return render_template("booking_success.html",day=day,slot=slot,doctor=doctor)

@app.route('/appointment_completed/<int:appointment_id>')
def appointment_completed(appointment_id):
    appoint=Appointment.query.get(appointment_id)

    appoint.status="completed"
    db.session.commit()

    return redirect("/doctor")


@app.route("/summary")

def summary():
    tot=User.query.count()
    doc=Doctor.query.count()
    pat=Patient.query.count()
    
# Pie chart
    labels=["Total user","No of doctors","Patients"]
    sizes=[tot,doc,pat]
    colors=["blue","yellow","green"]

    plt.figure(figsize=(6,6))
    plt.pie(sizes, labels=labels, colors=colors, autopct="%1.1f%%")
    plt.title("User Statistics")
    plt.savefig("static/pie.png")
    plt.clf()


    return render_template("summary.html")



@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


