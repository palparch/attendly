
import cv2
import numpy as np
import glob

detector = cv2.FaceDetectorYN.create("models/face_detection_yunet.onnx", "", (320, 320))
recognizer = cv2.FaceRecognizerSF.create("models/face_recognition_sface.onnx", "")

def get_embedding(image):
    h, w = image.shape[:2]
    detector.setInputSize((w, h))
    _, faces = detector.detect(image)

    if faces is None or len(faces) != 1:
        return None

    return recognizer.feature(recognizer.alignCrop(image, faces[0]))


known = []

for path in glob.glob("images/*"):
    embedding = get_embedding(cv2.imread(path))
    if embedding is not None:
        known.append(embedding)

target = cv2.imread("captured_photos/random-person.jpg")
embedding = get_embedding(target)

if embedding is None:
    print("No single face detected!")
    exit()

scores = [recognizer.match(x, embedding, cv2.FaceRecognizerSF_FR_COSINE) for x in known]

print("Best similarity:", max(scores))

