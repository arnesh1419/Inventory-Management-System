from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate


db = SQLAlchemy()   # Step 1: create db object (not yet linked to app)


app = Flask(__name__)   


app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://flask_user:password@localhost/flaskinvdb'       #configure database
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


db.init_app(app)     #link db to this app

migrate = Migrate(app, db)  


from app import models     


from app.routes import api     


app.register_blueprint(api)     #register routes


with app.app_context():           #create tables
    db.create_all()
