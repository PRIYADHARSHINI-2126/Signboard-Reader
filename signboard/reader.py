import cv2
import pytesseract
import pyttsx3
import time
from googletrans import Translator

# Set tesseract path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

engine = pyttsx3.init()
translator = Translator()

cam = cv2.VideoCapture(0)

print("Camera Started… Press Q to quit.")

last_text = ""

while True:
    ret, frame = cam.read()
    if not ret:
        print("Camera Error")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Read Tamil + English signboards
    text = pytesseract.image_to_string(gray, lang="tam+eng").strip()

    if text != "" and text != last_text:
        print("Detected:", text)

        # Translate to English
        try:
            translated = translator.translate(text, dest='en').text
            print("Translated:", translated)
        except:
            translated = text  # fallback

        # Speak the text
        engine.say(translated)
        engine.runAndWait()

        last_text = text
        time.sleep(1)

    cv2.imshow("Signboard Reader", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cam.release()
cv2.destroyAllWindows()
