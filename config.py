from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = 'Roshan'
#configuration:
app.config['SQLALCHEMY_DATABASE_URI']="sqlite:///parking_app.db"
db=SQLAlchemy(app) #initialization
app.app_context().push()
#db.init_app(app)