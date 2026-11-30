'''Configuración de la aplicación.'''
import os

DEBUG = True
TESTING = False
PATH = os.path.dirname(os.path.abspath(__file__))
ENV = "development"
SECURITY_PASSWORD_SALT = os.environ.get("SECURITY_PASSWORD_SALT", "dev-only-not-a-secret")
SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "dev-only-not-a-secret")
SQLALCHEMY_DATABASE_URI = 'sqlite://'
SQLALCHEMY_TRACK_MODIFICATIONS = False
