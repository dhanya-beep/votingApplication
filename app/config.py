import os


class Config:
    SECRET_KEY = "supersecret"
    SQLALCHEMY_DATABASE_URI = 'postgresql://postgres:postgres@localhost:5432/voting'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

