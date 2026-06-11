#
# import cv2
# import pygame
# from model import Model
# from datetime import datetime
# import os
# import pymongo
# import time
# # from geopy.geocoders import Nominatim  # Optional for location detection if needed
#
# # ---------------------------
# # MongoDB Connection
# # ---------------------------
# try:
#     mongo_client = pymongo.MongoClient(
#         "mongodb+srv://pkumarmagadum:prasann123@cluster0.x9wkf.mongodb.net/abc?retryWrites=true&w=majority&appName=Cluster0"
#     )
#     db = mongo_client["abc"]
#     violence_collection = db["violence_detections"]
#     print("Connected to MongoDB successfully.")
# except Exception as e:
#     print(f"MongoDB connection failed: {e}")
#     exit()
#
# # ---------------------------
# # Paths
# # ---------------------------
# VIDEO_SAVE_DIR = "static/violenceprof"
# os.makedirs(VIDEO_SAVE_DIR, exist_ok=True)
#
# # ---------------------------
# # Initialize model and sound
# # ---------------------------
# model = Model()
# pygame.mixer.init()
# alert_sound = pygame.mixer.Sound("alert.mp3")
#
# violence_keywords = ['fight', 'fire', 'violence', 'crash']
#
# # ---------------------------
# # Webcam
# # ---------------------------
# cap = cv2.VideoCapture(0)
#
# # Get FPS and setup pacing
# fps = cap.get(cv2.CAP_PROP_FPS)
# if fps == 0:
#     fps = 30  # Default if FPS not detected
# frame_time = 1 / fps  # seconds per frame
#
# # Video writer setup
# fourcc = cv2.VideoWriter_fourcc(*'mp4v')
# out = None
# recording = False
# record_start_time = None
# record_duration = 5  # seconds to record after detection
#
# last_time = time.time()
#
# while True:
#     ret, frame = cap.read()
#     if not ret:
#         print("No frame captured from camera.")
#         break
#
#     rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#     result = model.predict(image=rgb_frame)
#     label = result['label']
#     print(f"Predicted label: {label}")
#
#     # Check if label matches violence keywords
#     is_violence = None
#     for keyword in violence_keywords:
#         if keyword in label.lower():
#             is_violence = keyword
#             break
#
#     if is_violence:
#         print(f"Violence detected: {is_violence}")
#
#         # Play alert sound if not already playing
#         if not pygame.mixer.get_busy():
#             alert_sound.play()
#
#         # Start recording if not already
#         if not recording:
#             timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#             video_filename = f"{timestamp}_{is_violence}.mp4"
#             video_url = f"/static/violenceprof/{video_filename}"
#             video_path = os.path.join(VIDEO_SAVE_DIR, video_filename)
#
#             out = cv2.VideoWriter(video_path, cv2.VideoWriter_fourcc(*'avc1'), fps, (frame.shape[1], frame.shape[0]))
#             recording = True
#             record_start_time = time.time()
#
#             now = datetime.now()
#             lat, lng = 0.0, 0.0  # TODO: Add GPS if needed
#             try:
#                 result_insert = violence_collection.insert_one({
#                     "video": video_url,  # store browser-accessible URL
#                     "violence_type": is_violence,
#                     "date": now.strftime("%Y-%m-%d"),
#                     "time": now.strftime("%H:%M:%S"),
#                     "location": {"lat": lat, "lng": lng}
#                 })
#                 print(f"Inserted into DB with ID: {result_insert.inserted_id}")
#             except Exception as e:
#                 print(f"Failed to insert into DB: {e}")
#
#         # Draw red alert border and label on frame
#         cv2.putText(frame, f"Prediction: {label}", (10, 30),
#                     cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
#         cv2.rectangle(frame, (0, 0), (frame.shape[1], frame.shape[0]), (0, 0, 255), 8)
#
#     else:
#         print("No violence detected this frame.")
#         # Normal green prediction label
#         cv2.putText(frame, f"Prediction: {label}", (10, 30),
#                     cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
#
#     # Save frames if recording
#     if recording and out is not None:
#         out.write(frame)
#
#         # Stop recording after set duration
#         if time.time() - record_start_time >= record_duration:
#             recording = False
#             out.release()
#             out = None
#             print(f"Recording stopped after {record_duration} seconds.")
#
#     # Show video feed
#     cv2.imshow("Violence Detection", frame)
#
#     # Maintain 1× real-time speed
#     elapsed = time.time() - last_time
#     if elapsed < frame_time:
#         time.sleep(frame_time - elapsed)
#     last_time = time.time()
#
#     # Quit on 'q' key press
#     if cv2.waitKey(1) & 0xFF == ord('q'):
#         break
#
# # Cleanup
# cap.release()
# if out is not None:
#     out.release()
# cv2.destroyAllWindows()
import cv2
import pygame
from model import Model
from datetime import datetime
import os
import pymongo
import time
import requests

# ---------------------------
# Function to Get Live Location
# ---------------------------
def get_location_from_ip():
    try:
        res = requests.get("https://ipinfo.io/json")
        data = res.json()
        lat, lng = map(float, data["loc"].split(","))
        return lat, lng
    except Exception as e:
        print(f"Could not get location: {e}")
        return None, None

# ---------------------------
# MongoDB Connection
# ---------------------------
try:
    mongo_client = pymongo.MongoClient(
        "mongodb://localhost:27017/"
    )
    db = mongo_client["SafeWatchPro"]
    violence_collection = db["violence_detections"]
    print("Connected to MongoDB successfully.")
except Exception as e:
    print(f"MongoDB connection failed: {e}")
    exit()

# ---------------------------
# Paths
# ---------------------------
VIDEO_SAVE_DIR = "static/violenceprof"
os.makedirs(VIDEO_SAVE_DIR, exist_ok=True)

# ---------------------------
# Initialize model and sound
# ---------------------------
model = Model()
pygame.mixer.init()
alert_sound = pygame.mixer.Sound("alert.mp3")

violence_keywords = ['fight', 'fire', 'violence', 'crash']

# ---------------------------
# Webcam
# ---------------------------
cap = cv2.VideoCapture(0)

fps = cap.get(cv2.CAP_PROP_FPS)
if fps == 0:
    fps = 30
frame_time = 1 / fps

fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = None
recording = False
record_start_time = None
record_duration = 5

last_time = time.time()

while True:
    ret, frame = cap.read()
    if not ret:
        print("No frame captured from camera.")
        break

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = model.predict(image=rgb_frame)
    label = result['label']
    print(f"Predicted label: {label}")

    # Check if violence detected
    is_violence = None
    for keyword in violence_keywords:
        if keyword in label.lower():
            is_violence = keyword
            break

    if is_violence:
        print(f"Violence detected: {is_violence}")

        if not pygame.mixer.get_busy():
            alert_sound.play()

        if not recording:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            video_filename = f"{timestamp}_{is_violence}.mp4"
            video_url = f"/static/violenceprof/{video_filename}"
            video_path = os.path.join(VIDEO_SAVE_DIR, video_filename)

            out = cv2.VideoWriter(video_path, cv2.VideoWriter_fourcc(*'avc1'), fps, (frame.shape[1], frame.shape[0]))
            recording = True
            record_start_time = time.time()

            now = datetime.now()

            # Get live location
            lat, lng = get_location_from_ip()
            if lat is None or lng is None:
                lat, lng = 0.0, 0.0  # fallback

            try:
                result_insert = violence_collection.insert_one({
                    "video": video_url,
                    "violence_type": is_violence,
                    "date": now.strftime("%Y-%m-%d"),
                    "time": now.strftime("%H:%M:%S"),
                    "location": {"lat": lat, "lng": lng}
                })
                print(f"Inserted into DB with ID: {result_insert.inserted_id}")
            except Exception as e:
                print(f"Failed to insert into DB: {e}")

        cv2.putText(frame, f"Prediction: {label}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        cv2.rectangle(frame, (0, 0), (frame.shape[1], frame.shape[0]), (0, 0, 255), 8)

    else:
        print("No violence detected this frame.")
        cv2.putText(frame, f"Prediction: {label}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    # Save frames if recording
    if recording and out is not None:
        out.write(frame)
        if time.time() - record_start_time >= record_duration:
            recording = False
            out.release()
            out = None
            print(f"Recording stopped after {record_duration} seconds.")

    cv2.imshow("Violence Detection", frame)

    elapsed = time.time() - last_time
    if elapsed < frame_time:
        time.sleep(frame_time - elapsed)
    last_time = time.time()

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
if out is not None:
    out.release()
cv2.destroyAllWindows()
