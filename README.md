# 🔐 FaceLock – AI Face Detection Door Lock System

An AI-powered biometric security system that enables door access using real-time face recognition by integrating computer vision software with hardware locking mechanisms.

---

## 📌 Problem Statement

Traditional locks and key-based systems are vulnerable to theft, duplication, and unauthorized access.  
FaceLock provides a contactless, secure, and intelligent authentication system using facial biometrics.

---

## 🚀 Features

- Real-time face detection and recognition
- Secure biometric authentication
- Automated door lock/unlock control
- Unknown face alert system
- Camera-based live monitoring
- Hardware–software integrated system

---

## 🛠️ Tech Stack

### **Software**
- Python
- OpenCV
- face_recognition
- Flask (Web Interface / API)

### **Hardware**
- Arduino UNO
- Relay Module
- Solenoid Door Lock
- Camera Module

---

## ⚙️ System Workflow

1. Camera captures live video feed.
2. OpenCV detects faces in real time.
3. Encoded facial data matched with database.
4. If match found → Signal sent to Arduino.
5. Relay triggers door unlock mechanism.
6. Unknown face → Access denied.

---

## 🔌 Hardware Integration

- Arduino controls relay switching.
- Relay powers solenoid lock.
- Serial communication between Python & Arduino enables real-time control.

---

## 💻 Installation & Setup

```bash
git clone https://github.com/APRIZZZ/FaceLock-System.git
cd FaceLock-System
pip install -r requirements.txt
python app.py
