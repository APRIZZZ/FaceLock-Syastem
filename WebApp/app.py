from flask import Flask, render_template, Response, jsonify
import cv2
import os
import json
import time
import serial
import numpy as np
from deepface import DeepFace

try:
    arduino = serial.Serial('COM6', 9600, timeout=1)  # change COM port if needed
    time.sleep(2)  # wait for Arduino to reset
    print("[INFO] Arduino connected successfully.")
except Exception as e:
    print("[ERROR] Could not connect to Arduino:", e)
    arduino = None

def send_to_arduino(command):
    if arduino:
        try:
            arduino.write((command + '\n').encode())
            print(f"[ARDUINO] Sent: {command}")
        except Exception as e:
            print("[ERROR] Failed to send to Arduino:", e)

app = Flask(__name__)

# ---------- SETUP ----------
KNOWN_FACES_DIR = "opencv_module/known_faces"
known_faces = []
known_names = []

print("[INFO] Loading known faces...")
for filename in os.listdir(KNOWN_FACES_DIR):
    if filename.lower().endswith((".jpg", ".png", ".jpeg")):
        path = os.path.join(KNOWN_FACES_DIR, filename)
        known_faces.append(path)
        known_names.append(os.path.splitext(filename)[0])
print(f"[INFO] Loaded {len(known_faces)} known faces.")

camera = cv2.VideoCapture(0)
recognized_name = "Unknown"
logs = []
last_recognized = ""

# ---------- HELPER FUNCTIONS ----------
def log_access(name, status):
    entry = {"time": time.strftime("%H:%M:%S"), "user": name, "status": status}
    logs.insert(0, entry)
    if len(logs) > 15:
        logs.pop()

def recognize_face(frame):
    global last_recognized
    try:
        # Analyze and find best match
        result = DeepFace.find(img_path=frame, db_path=KNOWN_FACES_DIR, enforce_detection=False, silent=True)
        if len(result) > 0 and not result[0].empty:
            matched = os.path.basename(result[0]['identity'][0])
            name = os.path.splitext(matched)[0]
            if name != last_recognized:
                log_access(name, "Unlocked")
                last_recognized = name
                send_to_arduino("OPEN")
            return name
        else:
            if last_recognized != "Unknown":
                log_access("Unknown", "Denied")
                last_recognized = "Unknown"
                send_to_arduino("DENY")
            return "Unknown"
    except Exception as e:
        print("Recognition error:", e)
        return "Unknown"

# ---------- FRAME GENERATOR ----------
def generate_frames():
    global recognized_name
    last_check = 0  # timestamp for last recognition

    while True:
        success, frame = camera.read()
        if not success:
            break

        # Only run DeepFace every 1.5 seconds
        if time.time() - last_check > 1.5:
            recognized_name = recognize_face(frame)
            last_check = time.time()

        # Draw the latest recognized name on the video frame
        cv2.putText(frame, recognized_name, (40, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.2,
                    (0, 255, 0) if recognized_name != "Unknown" else (0, 0, 255), 2)

        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
        
# ---------- ROUTES ----------
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/video')
def video():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/recognized_user')
def recognized_user():
    return jsonify({"name": recognized_name})

@app.route('/logs')
def get_logs():
    return jsonify(logs)

# ---------- MAIN ----------
if __name__ == '__main__':
    app.run(debug=True)
