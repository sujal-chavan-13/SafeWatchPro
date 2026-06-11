import os
import cv2
import numpy as np
import face_recognition
from pymongo import MongoClient
import pygame
import threading
from datetime import datetime

# ===== CONFIG =====
MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "SafeWatchPro"
COMPLAINTS_COLLECTION = "complaints"


ALERT_SOUND = "alert.mp3"
SAVE_DIR = os.path.join("static", "detectprof")
LAT = 12.9716   # Bangalore latitude
LNG = 77.5946   # Bangalore longitude

# ===== CREATE SAVE FOLDER =====
os.makedirs(SAVE_DIR, exist_ok=True)

# ===== INITIALIZE PYGAME =====
pygame.mixer.init()

print("[INFO] Connecting to MongoDB...")
client = MongoClient(MONGO_URI)
db = client[DB_NAME]
complaints = db[COMPLAINTS_COLLECTION]

print("[INFO] Loading known criminal faces from MongoDB...")
criminals = complaints.find({"status": "active"})
known_face_encodings = []
known_face_names = []

for criminal in criminals:
    name = criminal.get("name")
    photo_path = criminal.get("photo")

    if not photo_path:
        continue

    photo_path = os.path.normpath(photo_path)
    full_path = os.path.join(os.getcwd(), photo_path)

    if os.path.exists(full_path):
        image = face_recognition.load_image_file(full_path)
        encodings = face_recognition.face_encodings(image)
        if encodings:
            known_face_encodings.append(encodings[0])
            known_face_names.append(name)
            print(f"[INFO] Loaded: {name}")
        else:
            print(f"[WARNING] No face found in {full_path}")
    else:
        print(f"[WARNING] Image not found: {full_path}")

if not known_face_encodings:
    print("[ERROR] No criminal images loaded. Exiting.")
    exit()

# ===== ALERT SOUND =====
def play_alert():
    if os.path.exists(ALERT_SOUND):
        def play():
            pygame.mixer.music.load(ALERT_SOUND)
            pygame.mixer.music.play()

        threading.Thread(target=play, daemon=True).start()
    else:
        print(f"[WARNING] Alert sound '{ALERT_SOUND}' not found.")

# ===== SAVE DETECTION TO DB =====
def save_detection(name, frame):
    timestamp = datetime.now()
    filename = f"{name}_{timestamp.strftime('%Y%m%d_%H%M%S')}.jpg"
    file_path = os.path.join(SAVE_DIR, filename)
    cv2.imwrite(file_path, frame)

    # Find the active complaint for this name
    complaint = complaints.find_one({"name": name, "status": "active"})
    if not complaint:
        print(f"[WARNING] No active complaint found for {name}, detection not saved.")
        return
    complaint_id = str(complaint.get("_id"))

    detection_record = {
        "complaint_id": complaint_id,
        "name": name,
        "photo": file_path.replace("\\", "/"),
        "latitude": LAT,
        "longitude": LNG,
        "date": timestamp.strftime("%Y-%m-%d"),
        "time": timestamp.strftime("%H:%M:%S")
    }

    # Prevent duplicate detection for the same complaint and time
    for det in complaint.get("detections", []):
        if det.get("date") == detection_record["date"] and det.get("time") == detection_record["time"]:
            print(f"[INFO] Detection for complaint_id {complaint_id} at this time already exists. Skipping.")
            return

    result = complaints.update_one(
        {"_id": complaint["_id"]},
        {"$push": {"detections": detection_record}}
    )
    if result.modified_count > 0:
        print(f"[DB] Detection appended for complaint_id {complaint_id} ({name}): {detection_record}")
    else:
        print(f"[WARNING] Could not append detection for complaint_id {complaint_id}.")

print("[INFO] Starting webcam for detection...")
video_capture = cv2.VideoCapture(0)

while True:
    ret, frame = video_capture.read()
    if not ret:
        break

    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    face_locations = face_recognition.face_locations(rgb_small_frame)
    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

    for face_encoding, face_location in zip(face_encodings, face_locations):
        matches = face_recognition.compare_faces(known_face_encodings, face_encoding, tolerance=0.5)
        face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)

        name = "Unknown"
        if len(face_distances) > 0:
            best_match_index = np.argmin(face_distances)
            if matches[best_match_index]:
                name = known_face_names[best_match_index]

        top, right, bottom, left = [v * 4 for v in face_location]
        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
        cv2.putText(frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

        if name != "Unknown":
            print(f"[ALERT] Criminal detected: {name}")
            play_alert()
            save_detection(name, frame)

    cv2.imshow("Criminal Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

video_capture.release()
cv2.destroyAllWindows()