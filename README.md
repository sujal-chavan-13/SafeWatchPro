# LSS SafeWatchPro 🛡️

**LSS SafeWatchPro** is an advanced AI-powered security and surveillance platform designed to actively monitor camera feeds for potential threats. It combines multiple deep learning models to detect recognized criminals, weapons, and violent activities in real-time. All detections are logged to a centralized MongoDB database and can be reviewed via a Flask-based web dashboard.

## 🚀 Key Features

*   **Criminal Facial Recognition**: Actively scans live camera feeds against a MongoDB database of known profile images using the `face_recognition` library.
*   **Real-time Weapon Detection**: Utilizes custom-trained **YOLOv8** models to instantly identify the presence of guns and knives in the frame.
*   **Zero-Shot Violence & Anomaly Detection**: Employs OpenAI's **CLIP** model (ViT-B/32) to classify live video context. It detects complex scenarios like "fights on a street", "car crashes", or "fires" without needing scenario-specific retraining.
*   **Automated Threat Logging**: When a threat is detected, the system:
    *   Triggers an audible local alarm.
    *   Captures photo evidence or records a 5-second video snippet of the incident.
    *   Fetches the camera's live geolocation (via IP).
    *   Logs all metadata into a centralized MongoDB instance.
*   **Web Dashboard**: A robust Flask web application featuring role-based access (User/Admin) to review threat logs, download recorded evidence, and manage system configurations.

## 🛠️ Technology Stack

*   **Backend & Dashboard**: Python, Flask, Flask-Login, Flask-PyMongo
*   **Database**: MongoDB
*   **Computer Vision**: OpenCV (`cv2`)
*   **Deep Learning Models**:
    *   YOLOv8 (`ultralytics`)
    *   CLIP (`openai/clip`)
    *   Face Recognition (`face_recognition`)

## 📂 Project Structure

*   `app.py`: Main Flask application entry point.
*   `routes/`: Flask blueprints for handling Authentication, Admin, and User views.
*   `detector.py`: Webcam script dedicated to facial recognition against the database.
*   `gun_webcam_test.py`: Webcam script running the YOLOv8 weapon detection pipeline.
*   `violence_detect.py`: Webcam script running the CLIP-based violence classification pipeline.
*   `model.py`: Wrapper for loading and executing the CLIP model.
*   `settings.yaml`: Configuration file containing the custom text prompts used by the CLIP model for zero-shot classification.

## ⚙️ Setup and Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/sujal-chavan-13/SafeWatchPro.git
   cd SafeWatchPro
   ```

2. **Install dependencies:**
   Ensure you have Python installed, then run:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables:**
   Create a `.env` file in the root directory and add your MongoDB URI and Flask Secret Keys:
   ```env
   SECRET_KEY=your_secret_key
   MONGO_URI=mongodb://localhost:27017/SafeWatchPro
   ```

4. **Run the Dashboard:**
   ```bash
   python app.py
   ```
   
5. **Start Detection Pipelines:**
   *(Note: Ensure your webcam is accessible. Running multiple scripts simultaneously may cause webcam resource conflicts depending on your OS).*
   ```bash
   python gun_webcam_test.py
   # OR
   python violence_detect.py
   # OR
   python detector.py
   ```
