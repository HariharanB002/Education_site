class Config:
    SECRET_KEY = "secret123"
    JWT_SECRET_KEY = "jwt-secret"

    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:12345@localhost/education"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
