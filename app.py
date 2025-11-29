from flask import Flask

from application.database import db

app=None

def create_app():
    app=Flask(__name__)
    app.secret_key = "your_secret_key_here"
    app.debug=True
    app.config["SQLALCHEMY_DATABASE_URI"]="sqlite:///management_app.sqlite3"
    db.init_app(app)
    app.app_context().push()
    return app

app=create_app()
from application.controllers import *

if __name__=='__main__':
    
    if db.session.query(User).filter_by(username="admin123").first() is None:
        admin=User(username="admin123",email="admin@user.com",password="1234",role="admin")
        db.session.add(admin)
        db.session.commit()

    if db.session.query(Department).count() == 0:
        
        depts=[
            Department(dept_name="Cardiology", description="Heart related"),
            Department(dept_name="Gynecology", description="Women health"),
            Department(dept_name="Physiotherapy", description="Physical therapy"),
            Department(dept_name="Neurology", description="Brain and nerves"),
            Department(dept_name="Pediatrics", description="Child health"),
            Department(dept_name="Orthopedics", description="Bone and joints"),
            Department(dept_name="Dermatology", description="Skin"),
            Department(dept_name="ENT", description="Ear, Nose, Throat"),
            Department(dept_name="Oncology", description="Cancer"),
            Department(dept_name="Gastroenterology", description="Digestive system")


        ]
        db.session.add_all(depts)
        db.session.commit()


    app.run()
