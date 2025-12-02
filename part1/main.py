from time import sleep

import cv2
from gpiozero import Button, LED, Servo
from picamera2 import Picamera2

# Radius in pixels within which the center of a face will be kept
CENTER_GAP = 10
IMAGE_WIDTH = 640
IMAGE_HEIGHT = 480

# Configure face detector from cv2
face_detector = cv2.CascadeClassifier(
    "/usr/share/opencv4/haarcascades/haarcascade_frontalface_default.xml"
)

# Configure devices from gpiozero
button = Button(4)
led = LED(17)
servo = Servo(18)

# Configure camera from picamera2
cam = Picamera2()
cam.configure(
    cam.create_preview_configuration(main={"format": "XRGB8888", "size": (IMAGE_WIDTH, IMAGE_HEIGHT)})
)
cam.start()

servo_delta = 0

while True:
    sleep(0.1)

    # Turn servo
    if button.is_active:
        # If button is pressed return to mid positon
        servo.value = 0
    else:
        # Otherwise turn to face a face (clamp to range when necessary)
        if servo.value is not None:
            servo.value = max(-1, min(servo.value + servo_delta, 1))

    im = cam.capture_array()

    grey = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    faces = face_detector.detectMultiScale(grey, 1.1, 5)

    servo_delta = 0

    # Turn off the LED and continue if no faces found
    if len(faces) == 0:
        led.off()
        continue
    led.on()

    # Grab the first found face
    x, y, w, h = faces[0]
    mid_x = x + w / 2

    if mid_x > IMAGE_WIDTH / 2 + CENTER_GAP:
        servo_delta = +0.1
    elif mid_x < IMAGE_WIDTH / 2 - CENTER_GAP:
        servo_delta = -0.1
    else:
        servo_delta = 0
