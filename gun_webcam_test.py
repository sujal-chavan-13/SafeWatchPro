
# from ultralytics import YOLO
# import cv2
# import threading
# import pygame

# # Load models
# model_gun = YOLO("best3.pt")          # Custom gun model
# model_knife = YOLO("yolov8m.pt")      # Pre-trained knife detector

# # Init pygame sound
# pygame.mixer.init()
# alert_sound = "alert.mp3"
# playing_alert = False

# def play_alert():
#     global playing_alert
#     playing_alert = True
#     try:
#         pygame.mixer.music.load(alert_sound)
#         pygame.mixer.music.play()
#         while pygame.mixer.music.get_busy():
#             continue
#     except Exception as e:
#         print("Sound error:", e)
#     playing_alert = False

# # Start webcam
# cap = cv2.VideoCapture(0)
# print("🚨 Press 'q' to quit")

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     detected_gun = False
#     detected_knife = False

#     # ---- GUN Detection ----
#     results_gun = model_gun.predict(source=frame, conf=0.4, verbose=False)[0]
#     for box in results_gun.boxes:
#         cls = int(box.cls[0])
#         class_name = results_gun.names[cls]
#         if "gun" in class_name.lower():
#             detected_gun = True
#             x1, y1, x2, y2 = map(int, box.xyxy[0])
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#             cv2.putText(frame, "🔫 Gun Detected", (x1, y1 - 10),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
#             print("[Gun Model] Gun detected")

#     # ---- KNIFE Detection ----
#     results_knife = model_knife.predict(source=frame, conf=0.5, verbose=False)[0]
#     for box in results_knife.boxes:
#         cls = int(box.cls[0])
#         class_name = results_knife.names[cls].lower()
#         if class_name == "knife":
#             detected_knife = True
#             x1, y1, x2, y2 = map(int, box.xyxy[0])
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#             cv2.putText(frame, "🗡️ Knife Detected", (x1, y1 - 10),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
#             print("[Knife Model] Knife detected")

#     # Alert Sound
#     if (detected_gun or detected_knife) and not playing_alert:
#         threading.Thread(target=play_alert).start()

#     # Display
#     cv2.imshow("Gun & Knife Detection", frame)

#     if cv2.waitKey(1) & 0xFF == ord('q'):
#         break

# cap.release()
# # cv2.destroyAllWindows()
# from ultralytics import YOLO
# import cv2
# import threading
# import pygame
# import os
# import datetime
# from pymongo import MongoClient

# # ============================
# # MongoDB Connection
# # ============================
# client = MongoClient("mongodb+srv://pkumarmagadum:prasann123@cluster0.x9wkf.mongodb.net/abc?retryWrites=true&w=majority&appName=Cluster0")
# db = client["abc"]
# weapon_collection = db["weapon_detection"]

# # ============================
# # Load YOLO Models
# # ============================
# model_gun = YOLO("best3.pt")          # Custom gun model
# model_knife = YOLO("yolov8m.pt")      # Pre-trained knife detector

# # ============================
# # Setup Save Folder
# # ============================
# save_folder = "static/weaponprof"
# os.makedirs(save_folder, exist_ok=True)

# # ============================
# # Sound Alert Setup
# # ============================
# pygame.mixer.init()
# alert_sound = "alert.mp3"
# playing_alert = False

# def play_alert():
#     global playing_alert
#     playing_alert = True
#     try:
#         pygame.mixer.music.load(alert_sound)
#         pygame.mixer.music.play()
#         while pygame.mixer.music.get_busy():
#             continue
#     except Exception as e:
#         print("Sound error:", e)
#     playing_alert = False

# # ============================
# # Start Webcam
# # ============================
# cap = cv2.VideoCapture(0)
# print("🚨 Press 'q' to quit")

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     detected_gun = False
#     detected_knife = False
#     weapon_type = None

#     # ---- GUN Detection ----
#     results_gun = model_gun.predict(source=frame, conf=0.4, verbose=False)[0]
#     for box in results_gun.boxes:
#         cls = int(box.cls[0])
#         class_name = results_gun.names[cls]
#         if "gun" in class_name.lower():
#             detected_gun = True
#             weapon_type = "Gun"
#             x1, y1, x2, y2 = map(int, box.xyxy[0])
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#             cv2.putText(frame, "🔫 Gun Detected", (x1, y1 - 10),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
#             print("[Gun Model] Gun detected")

#     # ---- KNIFE Detection ----
#     results_knife = model_knife.predict(source=frame, conf=0.5, verbose=False)[0]
#     for box in results_knife.boxes:
#         cls = int(box.cls[0])
#         class_name = results_knife.names[cls].lower()
#         if class_name == "knife":
#             detected_knife = True
#             weapon_type = "Knife"
#             x1, y1, x2, y2 = map(int, box.xyxy[0])
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#             cv2.putText(frame, "🗡️ Knife Detected", (x1, y1 - 10),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
#             print("[Knife Model] Knife detected")

#     # ============================
#     # Save & Insert to MongoDB
#     # ============================
#     if (detected_gun or detected_knife):
#         # Save image
#         timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
#         filename = f"{weapon_type}_{timestamp}.jpg"
#         file_path = os.path.join(save_folder, filename)
#         cv2.imwrite(file_path, frame)

#         # Insert into MongoDB
#         weapon_collection.insert_one({
#             "datetime": datetime.datetime.now(),
#             "weapon_type": weapon_type,
#             "image_path": f"static/weaponprof/{filename}"
#         })


#     # ============================
#     # Alert Sound
#     # ============================
#     if (detected_gun or detected_knife) and not playing_alert:
#         threading.Thread(target=play_alert).start()

#     # ============================
#     # Display Video
#     # ============================
#     cv2.imshow("Gun & Knife Detection", frame)

#     if cv2.waitKey(1) & 0xFF == ord('q'):
#         break

# cap.release()
# # cv2.destroyAllWindows()
# from ultralytics import YOLO
# import cv2
# import threading
# import pygame
# import os
# import datetime
# from pymongo import MongoClient
# import geocoder  # For getting current location

# # ============================
# # MongoDB Connection
# # ============================
# client = MongoClient("mongodb+srv://pkumarmagadum:prasann123@cluster0.x9wkf.mongodb.net/abc?retryWrites=true&w=majority&appName=Cluster0")
# db = client["abc"]
# weapon_collection = db["weapon_detection"]

# # ============================
# # Load YOLO Models
# # ============================
# model_gun = YOLO("best3.pt")          # Custom gun model
# model_knife = YOLO("yolov8m.pt")      # Pre-trained knife detector

# # ============================
# # Setup Save Folder
# # ============================
# save_folder = os.path.join("static", "weaponprof")
# os.makedirs(save_folder, exist_ok=True)

# # ============================
# # Sound Alert Setup
# # ============================
# pygame.mixer.init()
# alert_sound = "alert.mp3"
# playing_alert = False

# def play_alert():
#     global playing_alert
#     playing_alert = True
#     try:
#         pygame.mixer.music.load(alert_sound)
#         pygame.mixer.music.play()
#         while pygame.mixer.music.get_busy():
#             continue
#     except Exception as e:
#         print("Sound error:", e)
#     playing_alert = False

# # ============================
# # Function to get location
# # ============================
# def get_location():
#     try:
#         g = geocoder.ip('me')
#         if g.ok:
#             return g.latlng  # Returns [lat, lon]
#     except Exception as e:
#         print("Location fetch error:", e)
#     return [None, None]  # Fallback

# # ============================
# # Start Webcam
# # ============================
# cap = cv2.VideoCapture(0)
# print("🚨 Press 'q' to quit")

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     detected_gun = False
#     detected_knife = False
#     weapon_type = None

#     # ---- GUN Detection ----
#     results_gun = model_gun.predict(source=frame, conf=0.4, verbose=False)[0]
#     for box in results_gun.boxes:
#         cls = int(box.cls[0])
#         class_name = results_gun.names[cls]
#         if "gun" in class_name.lower():
#             detected_gun = True
#             weapon_type = "Gun"
#             x1, y1, x2, y2 = map(int, box.xyxy[0])
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#             cv2.putText(frame, "🔫 Gun Detected", (x1, y1 - 10),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
#             print("[Gun Model] Gun detected")

#     # ---- KNIFE Detection ----
#     results_knife = model_knife.predict(source=frame, conf=0.5, verbose=False)[0]
#     for box in results_knife.boxes:
#         cls = int(box.cls[0])
#         class_name = results_knife.names[cls].lower()
#         if class_name == "knife":
#             detected_knife = True
#             weapon_type = "Knife"
#             x1, y1, x2, y2 = map(int, box.xyxy[0])
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#             cv2.putText(frame, "🗡️ Knife Detected", (x1, y1 - 10),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
#             print("[Knife Model] Knife detected")

#     # ============================
#     # Save & Insert to MongoDB
#     # ============================
#     if (detected_gun or detected_knife):
#         timestamp = datetime.datetime.now()
#         date_str = timestamp.strftime("%Y-%m-%d")
#         time_str = timestamp.strftime("%H:%M:%S")

#         filename = f"{weapon_type}_{timestamp.strftime('%Y%m%d_%H%M%S')}.jpg"
#         file_path = os.path.join(save_folder, filename)
#         cv2.imwrite(file_path, frame)

#         # Get location
#         lat, lon = get_location()

#         # Insert into MongoDB
#         weapon_collection.insert_one({
#             "profile_image": f"static/weaponprof/{filename}",  # Relative path only
#             "weapon_type": weapon_type,
#             "location": {
#                 "latitude": lat,
#                 "longitude": lon
#             },
#             "time": time_str,
#             "date": date_str
#         })

#     # ============================
#     # Alert Sound
#     # ============================
#     if (detected_gun or detected_knife) and not playing_alert:
#         threading.Thread(target=play_alert).start()

#     # ============================
#     # Display Video
#     # ============================
#     cv2.imshow("Gun & Knife Detection", frame)

#     if cv2.waitKey(1) & 0xFF == ord('q'):
#         break

# cap.release()
# cv2.destroyAllWindows()
from ultralytics import YOLO
import cv2
import threading
import pygame
import os
import datetime
from pymongo import MongoClient
import geocoder  # For getting current location

# ============================
# MongoDB Connection
# ============================
client = MongoClient("mongodb://localhost:27017/")
db = client["SafeWatchPro"]
weapon_collection = db["weapon_detection"]

# ============================
# Load YOLO Models
# ============================
model_gun = YOLO("best3.pt")          # Custom gun model
model_knife = YOLO("yolov8m.pt")      # Pre-trained knife detector

# ============================
# Setup Save Folder
# ============================
save_folder = os.path.join("static", "weaponprof")
os.makedirs(save_folder, exist_ok=True)

# ============================
# Sound Alert Setup
# ============================
pygame.mixer.init()
alert_sound = "alert.mp3"
playing_alert = False

def play_alert():
    global playing_alert
    playing_alert = True
    try:
        pygame.mixer.music.load(alert_sound)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            continue
    except Exception as e:
        print("Sound error:", e)
    playing_alert = False

# ============================
# Function to get location
# ============================
def get_location():
    try:
        g = geocoder.ip('me')
        if g.ok:
            return g.latlng  # Returns [lat, lon]
    except Exception as e:
        print("Location fetch error:", e)
    return [None, None]  # Fallback

# ============================
# Start Webcam
# ============================
cap = cv2.VideoCapture(0)
print("[INFO] Press 'q' to quit weapon detection")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    detected_gun = False
    detected_knife = False
    weapon_type = None

    # ---- GUN Detection ----
    results_gun = model_gun.predict(source=frame, conf=0.8, verbose=False)[0]
    for box in results_gun.boxes:
        cls = int(box.cls[0])
        class_name = results_gun.names[cls]
        if "gun" in class_name.lower():
            detected_gun = True
            weapon_type = "Gun"
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
            cv2.putText(frame, "Gun Detected", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            print("[Gun Model] Gun detected")

    # ---- KNIFE Detection ----
    results_knife = model_knife.predict(source=frame, conf=0.7, verbose=False)[0]
    for box in results_knife.boxes:
        cls = int(box.cls[0])
        class_name = results_knife.names[cls].lower()
        if class_name == "knife":
            detected_knife = True
            weapon_type = "Knife"
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
            cv2.putText(frame, "Knife Detected", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            print("[Knife Model] Knife detected")

    # ============================
    # Save & Insert to MongoDB
    # ============================
    if (detected_gun or detected_knife):
        timestamp = datetime.datetime.now()
        date_str = timestamp.strftime("%Y-%m-%d")
        time_str = timestamp.strftime("%H:%M:%S")

        filename = f"{weapon_type}_{timestamp.strftime('%Y%m%d_%H%M%S')}.jpg"
        file_path = os.path.join(save_folder, filename)
        cv2.imwrite(file_path, frame)

        # Get location
        lat, lon = get_location()

        # Insert into MongoDB
        weapon_collection.insert_one({
            "profile_image": f"static/weaponprof/{filename}",  # Relative path only
            "weapon_type": weapon_type,
            "location": {
                "latitude": lat,
                "longitude": lon
            },
            "time": time_str,
            "date": date_str
        })

    # ============================
    # Alert Sound
    # ============================
    if (detected_gun or detected_knife) and not playing_alert:
        threading.Thread(target=play_alert).start()

    # ============================
    # Display Video
    # ============================
    cv2.imshow("Gun & Knife Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
