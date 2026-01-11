Chest X-Ray Classification using DenseNet-121

12-Class Medical Image Classification

Deskripsi Proyek

Proyek ini membangun sistem klasifikasi citra X-Ray dada menggunakan deep learning berbasis DenseNet-121. Model dilatih untuk mendeteksi 12 kelas penyakit paru:

COVID
Normal
Tuberculosis
Viral Pneumonia
aortic alargement
atelectasis
cardiomegaly
enlarged
lung opacity
pleural effusion
pneumothorax
pulmonary fibrosis

Model terbaik disimpan sebagai best_model.pth dan digunakan dalam aplikasi web (Streamlit/Flask).

Struktur Dataset
Dataset/
│── train/
│   ├── COVID/
│   ├── Normal/
│   ├── Tuberculosis/
│   ├── Viral Pneumonia/
│   ├── aortic alargement/
│   ├── atelectasis/
│   ├── cardiomegaly/
│   ├── enlarged/
│   ├── lung opacity/
│   ├── pleural effusion/
│   ├── pneumothorax/
│   └── pulmonary fibrosis/
│
└── val/
    ├── COVID/
    ├── Normal/
    ├── Tuberculosis/
    ├── Viral Pneumonia/
    ├── aortic alargement/
    ├── atelectasis/
    ├── cardiomegaly/
    ├── enlarged/
    ├── lung opacity/
    ├── pleural effusion/
    ├── pneumothorax/
    └── pulmonary fibrosis/

Arsitektur Model
Menggunakan Metode C

DenseNet-121 pretrained ImageNet

Focal Loss + Class Weights (handling imbalance)

Optimizer: Adam

Scheduler: CosineAnnealingLR

Early Stopping

Auto-backup checkpoint

Urutan kelas model (HARUS sama di training & deploy):

[
  "COVID",
  "Normal",
  "Tuberculosis",
  "Viral Pneumonia",
  "aortic alargement",
  "atelectasis",
  "cardiomegaly",
  "enlarged",
  "lung opacity",
  "pleural effusion",
  "pneumothorax",
  "pulmonary fibrosis"
]

Training (Google Colab)

Upload dataset ke Google Drive

Mount drive:

from google.colab import drive
drive.mount('/content/drive')


Jalankan file notebook training (train.ipynb)

Model tersimpan otomatis pada:

/content/drive/MyDrive/chest_xray_models/


File penting:

epoch_X.pth (backup per epoch)

best_model.pth (model F1 terbaik)

Deploy Aplikasi Web

Jalankan:

streamlit run app.py


Fitur aplikasi:

Upload gambar X-Ray

Preprocessing otomatis

Prediksi kelas

Menampilkan probabilitas

Output label + confidence

Berkas Penting
File	Deskripsi
train.ipynb	Script training
best_model.pth	Model terbaik
app.py	Aplikasi web untuk prediksi
requirements.txt	Library untuk environment
README.md	Dokumentasi
Hasil Evaluasi Model

Contoh (isi sesuai hasil Anda):

Accuracy:     0.74
Macro F1:     0.69
Weighted F1:  0.72

Catatan Penting

Model ini bukan alat diagnosis medis.
Hanya untuk keperluan edukasi, riset, atau demonstrasi tugas.

## Cara Menjalankan
1. docker compose up --build
2. Buka http://localhost:8501
