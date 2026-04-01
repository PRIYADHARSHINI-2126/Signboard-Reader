import ssl
import urllib.request
ssl._create_default_https_context = ssl._create_unverified_context
import cv2
import easyocr
import time
import threading
import win32com.client
import copy

print("Program started")

speaker = win32com.client.Dispatch("SAPI.SpVoice")
speaker.Rate = 0
def speak(text):
    try:
        speaker.Speak(text, 1)
    except Exception as e:
        print(f"Voice Error: {e}")

print("Loading OCR reader...")
reader = easyocr.Reader(['en'])

latest_frame = None
latest_results = []
frame_lock = threading.Lock()
def ocr_worker():
    global latest_frame, latest_results
    while True:
        frame_to_process = None
        with frame_lock:
            if latest_frame is not None:
                frame_to_process = latest_frame.copy()
                latest_frame = None 

        if frame_to_process is not None:
            small_frame = cv2.resize(frame_to_process, (480, 360))
            results = reader.readtext(small_frame)
            with frame_lock:
                latest_results = results
        else:
            time.sleep(0.02)

threading.Thread(target=ocr_worker, daemon=True).start()
cap = cv2.VideoCapture(0)

speak("Signboard reader started. Point the camera towards any text.")
print("Camera started. Press Q to quit.")

last_text = ""
last_time = time.time()

while True:
    ret, frame = cap.read()
    if not ret:
        print("Camera not found or disconnected.")
        break

    frame = cv2.resize(frame, (640, 480))

    with frame_lock:
        if latest_frame is None: 
            latest_frame = frame.copy()
        current_results = latest_results
        
    detected_text = ""

    for (bbox, text, prob) in current_results:
        if prob > 0.4:
            detected_text += text + " "
            scale_x = 640 / 480
            scale_y = 480 / 360
            top_left = (int(bbox[0][0] * scale_x), int(bbox[0][1] * scale_y))
            bottom_right = (int(bbox[2][0] * scale_x), int(bbox[2][1] * scale_y))
            
            cv2.rectangle(frame, top_left, bottom_right, (0, 255, 0), 2)
            cv2.putText(frame, text, top_left, cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    current_time = time.time()

    if detected_text.strip() != "" and detected_text.strip() != last_text.strip() and (current_time - last_time) > 3:
        print("Detected:", detected_text)
        speak(detected_text)
        last_text = detected_text
        last_time = current_time

    cv2.imshow("Signboard Reader For Visually Impaired", frame)

    if cv2.waitKey(1) & 0xFF in [ord('q'), ord('Q')]:
        break

cap.release()
cv2.destroyAllWindows()
speak("Signboard reader stopped.")
