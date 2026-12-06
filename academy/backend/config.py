import os

BASE = os.path.dirname(__file__)
DATABASE = os.path.join(BASE, "academy.db")
UPLOAD_FOLDER = os.path.join(BASE, "uploads")
FRONTEND_FOLDER = os.path.join(BASE, "..", "frontend")
SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-secret-key")
MAX_UPLOAD_MB = 20
ALLOWED_FILES = {"pdf", "doc", "docx", "ppt", "pptx", "xls", "xlsx", "png", "jpg", "jpeg", "txt", "zip"}
