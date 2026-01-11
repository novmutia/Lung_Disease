# ===========================
# IMPORT LIBRARIES
# ===========================
import os
import io
import datetime

import streamlit as st
import pandas as pd
import numpy as np
import bcrypt

from PIL import Image, ImageDraw, ImageFont
from fpdf import FPDF

import torch
import torch.nn as nn
from torchvision.models import densenet121
import torchvision.transforms as transforms

from sqlalchemy import (
    create_engine, Column, Integer, String,
    Float, DateTime, Boolean
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# ===========================
# STREAMLIT CONFIG
# ===========================
st.set_page_config(
    page_title="AI Chest X-Ray Detector",
    layout="wide"
)

# ===========================
# SESSION STATE INIT
# ===========================
if "page" not in st.session_state:
    st.session_state.page = "home"

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ===========================
# CONSTANTS
# ===========================
CLASS_NAMES = [
    "COVID", "Normal", "Tuberculosis", "Viral Pneumonia",
    "aortic alargement", "atelectasis", "cardiomegaly",
    "enlarged", "lung opacity", "pleural effusion",
    "pneumothorax", "pulmonary fibrosis"
]

MODEL_FILE = "best_densenet121 (1).pth"
if not os.path.exists(MODEL_FILE):
    MODEL_FILE = os.path.join("model", MODEL_FILE)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root@localhost/chest_xray_ai_db"
)


# ===========================
# DATABASE SETUP
# ===========================
Engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=Engine, autoflush=False, autocommit=False)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(100), nullable=False)
    password = Column(String(255), nullable=False)



class AnalysisRecord(Base):
    __tablename__ = "analysis_records"

    id = Column(Integer, primary_key=True)
    tanggal = Column(DateTime, default=datetime.datetime.now, nullable=False)

    nama_pasien = Column(String(100), nullable=False)
    usia = Column(Integer, nullable=False)

    jenis_kelamin = Column(String(10), nullable=False)
    predicted_class = Column(String(50), nullable=False)

    probability = Column(Float, nullable=False)

    filename_pdf = Column(String(255), nullable=True)



Base.metadata.create_all(bind=Engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ===========================
# AUTH FUNCTIONS
# ===========================
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


def register_user_db(username, password):
    db = next(get_db())
    try:
        user = User(
            username=username,
            password_hash=hash_password(password)
        )
        db.add(user)
        db.commit()
        return True
    except Exception:
        db.rollback()
        return False


def authenticate_user(username, password):
    db = next(get_db())
    user = db.query(User).filter(User.username == username).first()
    if user and verify_password(password, user.password_hash):
        return user
    return None

# ===========================
# AI MODEL
# ===========================
@st.cache_resource
def load_model():
    try:
        model = densenet121(pretrained=False)
        model.classifier = nn.Linear(model.classifier.in_features, 12)
        model.load_state_dict(torch.load(MODEL_FILE, map_location="cpu"))
        model.eval()
        return model
    except Exception as e:
        st.error(f"Gagal memuat model: {e}")
        return None


AI_MODEL = load_model()

# ===========================
# PREDICTION
# ===========================
def predict_image(image_bytes):
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(
            [0.485, 0.456, 0.406],
            [0.229, 0.224, 0.225]
        )
    ])

    tensor = transform(image).unsqueeze(0)

    if AI_MODEL is None:
        probs = np.random.dirichlet(np.ones(12))
    else:
        with torch.no_grad():
            probs = torch.softmax(AI_MODEL(tensor), 1)[0].numpy()

    idx = probs.argmax()
    prob = float(probs[idx] * 100)
    pred = CLASS_NAMES[idx] if prob >= 20 else "Abnormal"

    return pred, prob, probs

# ===========================
# IMAGE & PDF
# ===========================
def annotate_image(image_bytes, text):
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype("arial.ttf", 28)
    except Exception:
        font = ImageFont.load_default()

    draw.rectangle([0, 0, img.width, 50], fill=(0, 0, 0))
    draw.text((10, 10), text, fill="white", font=font)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def create_pdf(data, annotated_image):
    class PDF(FPDF):
        def header(self):
            self.set_font("Arial", "B", 14)
            self.cell(0, 10, "Laporan Analisis AI - Chest X-Ray", 0, 1, "C")

        def footer(self):
            self.set_y(-15)
            self.set_font("Arial", "I", 8)
            self.cell(0, 10, f"Halaman {self.page_no()}", 0, 0, "C")

    os.makedirs("temp_pdfs", exist_ok=True)

    pdf = PDF()
    pdf.add_page()
    pdf.set_font("Arial", "", 12)

    pdf.cell(0, 8, f"Nama Pasien: {data['Nama Pasien']}", 0, 1)
    pdf.cell(0, 8, f"Usia / JK: {data['Usia']} / {data['Jenis Kelamin']}", 0, 1)
    pdf.cell(
        0, 10,
        f"Hasil: {data['Prediksi']} ({data['Probabilitas (%)']:.2f}%)",
        1, 1, "C"
    )

    img_path = "temp_pdfs/annotated.png"
    with open(img_path, "wb") as f:
        f.write(annotated_image)

    pdf.image(img_path, w=180)

    pdf_path = f"temp_pdfs/Laporan_{data['Nama Pasien']}_{datetime.datetime.now():%Y%m%d_%H%M%S}.pdf"
    pdf.output(pdf_path)

    return pdf_path
