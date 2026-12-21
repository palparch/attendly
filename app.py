from flask import Flask, render_template, request
from attendance import mark_attendance
import json
import os
import cv2
import numpy as np
import pandas as pd

app = Flask(__name__)

os.makedirs("captured_photos", exist_ok=True)

EMB_FILE = "embeddings.csv"
THRESHOLD = 0.363

detector = cv2.FaceDetectorYN.create("models/face_detection_yunet.onnx", "", (320, 320))
recognizer = cv2.FaceRecognizerSF.create("models/face_recognition_sface.onnx", "")


def get_embedding(image_path):
	img = cv2.imread(image_path)
	if img is None:
		return None

	height, width = img.shape[:2]
	detector.setInputSize((width, height))
	_, faces = detector.detect(img)

	if faces is None or len(faces) != 1:
		return None

	aligned = recognizer.alignCrop(img, faces[0])
	return recognizer.feature(aligned).flatten()


@app.route("/")
def home():
	return render_template("index.html", name="Attendly")


@app.route("/scan")
def scan():
	return render_template("scan.html", name="Attendly")



@app.route("/enroll", methods=["GET", "POST"])
def enroll():
    if request.method == "GET":
        return render_template("enroll.html", name="Attendly")

    name = request.form["name"]

    if os.path.exists(EMB_FILE):
        df = pd.read_csv(EMB_FILE)

        # Check if username already exists
        if name in df["name"].values:
            return "Username already exists. Choose another one.", 400

        # Generate next student ID
        if len(df) > 0:
            student_id = int(df["student_id"].max()) + 1
        else:
            student_id = 1

    else:
        df = pd.DataFrame(columns=["student_id", "name", "embedding"])
        student_id = 1

    save_path = f"captured_photos/{student_id}.png"
    request.files["photo"].save(save_path)

    emb = get_embedding(save_path)

    if emb is None:
        return "No clear face found.", 400

    new_row = {
        "student_id": student_id,
        "name": name,
        "embedding": json.dumps(emb.tolist()),
    }

    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(EMB_FILE, index=False)

    return f"Enrolled {name}! Student ID: {student_id}"




@app.route("/save-photo", methods=["POST"])
def save_photo():
	save_path = "captured_photos/photo.png"
	request.files["photo"].save(save_path)

	live_emb = get_embedding(save_path)
	if live_emb is None:
		print("Could not detect a single face.")
		return "No face detected"

	if not os.path.exists(EMB_FILE):
		print("No students enrolled yet.")
		return "Database empty"

	df = pd.read_csv(EMB_FILE)
	if df.empty:
		print("Embeddings file is empty.")
		return "Database empty"

	live_vec = live_emb.reshape(1, -1)
	best_score = -1.0
	best_name = None
	best_id = None

	for _, row in df.iterrows():
		saved_list = json.loads(row["embedding"])
		saved_vec = np.array(saved_list, dtype=np.float32).reshape(1, -1)
		score = recognizer.match(saved_vec, live_vec, cv2.FaceRecognizerSF_FR_COSINE)

		if score > best_score:
			best_score = score
			best_name = row["name"]
			best_id = row["student_id"]

	if best_score >= THRESHOLD:
		print(f"Match: {best_name} ({best_id}) - score {best_score:.3f}")
	else:
		print(f"No match - best score {best_score:.3f}")
	mark_attendance(best_name)

	return f"Match: {best_name} ({best_id}) - score {best_score:.3f}"


if __name__ == "__main__":
	app.run(debug=True)
