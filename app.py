import cv2
import numpy as np
import os
import time
import urllib.request
import colorsys
import ctypes

import mediapipe as mp
from mediapipe.tasks.python.vision import HandLandmarker, HandLandmarkerOptions, RunningMode
from mediapipe.tasks.python.core.base_options import BaseOptions

# ================= SCREEN SIZE =================
user32 = ctypes.windll.user32
SCREEN_W = user32.GetSystemMetrics(0)
SCREEN_H = user32.GetSystemMetrics(1)

WINDOW_NAME = "Interactive Neon Hand Strings"

cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
cv2.setWindowProperty(WINDOW_NAME, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

# ================= SPLASH SCREEN =================
def show_splash():
    start = time.time()
    duration = 2.5

    while True:
        elapsed = time.time() - start
        if elapsed > duration:
            break

        frame = np.zeros((SCREEN_H, SCREEN_W, 3), dtype=np.uint8)

        # Neon title pulse
        pulse = int(100 + 155 * np.sin(elapsed * 3))
        color = (pulse, 50, 255)

        cv2.putText(frame, "NEON HAND STRINGS", (SCREEN_W//2 - 350, SCREEN_H//2 - 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, color, 4, cv2.LINE_AA)

        # Loading bar
        progress = int((elapsed / duration) * (SCREEN_W - 400))
        cv2.rectangle(frame, (200, SCREEN_H//2 + 50),
                      (200 + progress, SCREEN_H//2 + 90), (255, 255, 255), -1)

        cv2.rectangle(frame, (200, SCREEN_H//2 + 50),
                      (SCREEN_W - 200, SCREEN_H//2 + 90), (100, 100, 100), 2)

        cv2.imshow(WINDOW_NAME, frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break

show_splash()

# ================= MODEL DOWNLOAD =================
MODEL_PATH = "hand_landmarker.task"
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"

if not os.path.exists(MODEL_PATH):
    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)

# ================= COLOR UTILS =================
def hsv_to_bgr(h, s=1, v=1):
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return int(b*255), int(g*255), int(r*255)

finger_colors = [hsv_to_bgr(i/5) for i in range(5)]

# ================= SMOOTHING =================
tip_history = []

def smooth_tips(left_hand, right_hand):
    global tip_history
    tip_indices = [4, 8, 12, 16, 20]

    left = [(left_hand[i].x, left_hand[i].y) for i in tip_indices]
    right = [(right_hand[i].x, right_hand[i].y) for i in tip_indices]

    tip_history.append((left, right))
    if len(tip_history) > 4:
        tip_history.pop(0)

    avg_left, avg_right = [], []

    for i in range(5):
        avg_left.append((
            sum(t[0][i][0] for t in tip_history)/len(tip_history),
            sum(t[0][i][1] for t in tip_history)/len(tip_history)
        ))
        avg_right.append((
            sum(t[1][i][0] for t in tip_history)/len(tip_history),
            sum(t[1][i][1] for t in tip_history)/len(tip_history)
        ))

    class LM: pass
    left_s, right_s = list(left_hand), list(right_hand)

    for idx, (lx, ly) in zip([4,8,12,16,20], avg_left):
        lm = LM(); lm.x, lm.y, lm.z = lx, ly, 0
        left_s[idx] = lm

    for idx, (rx, ry) in zip([4,8,12,16,20], avg_right):
        lm = LM(); lm.x, lm.y, lm.z = rx, ry, 0
        right_s[idx] = lm

    return left_s, right_s

# ================= DRAW FUNCTIONS =================
def draw_string(frame, p1, p2, color, thickness):
    overlay = frame.copy()
    cv2.line(overlay, p1, p2, color, thickness, cv2.LINE_AA)
    cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)

def draw_lightning(frame, p1, p2, color):
    segments = 6
    points = [p1]
    for i in range(1, segments):
        t = i/segments
        x = int(p1[0]*(1-t) + p2[0]*t + np.random.randint(-10,10))
        y = int(p1[1]*(1-t) + p2[1]*t + np.random.randint(-10,10))
        points.append((x,y))
    points.append(p2)
    for i in range(len(points)-1):
        cv2.line(frame, points[i], points[i+1], color, 2, cv2.LINE_AA)

def draw_mid_glow(frame, p1, p2, color, pulse):
    mx, my = (p1[0]+p2[0])//2, (p1[1]+p2[1])//2
    radius = int(8 + pulse*12)
    overlay = frame.copy()
    cv2.circle(overlay, (mx,my), radius+8, color, -1)
    cv2.addWeighted(overlay, 0.15, frame, 0.85, 0, frame)
    cv2.circle(frame, (mx,my), radius, (255,255,255), 1)

def draw_interactive_strings(frame, left, right, mode, velocity):
    h, w, _ = frame.shape
    tips = [4,8,12,16,20]

    for i, idx in enumerate(tips):
        p1 = (int(left[idx].x*w), int(left[idx].y*h))
        p2 = (int(right[idx].x*w), int(right[idx].y*h))
        dist = np.hypot(p2[0]-p1[0], p2[1]-p1[1])
        thickness = int(max(2, min(10, dist/40)))
        color = finger_colors[i]

        if mode == "PLASMA":
            draw_string(frame, p1, p2, color, 2)
        elif mode == "ELASTIC":
            draw_string(frame, p1, p2, color, thickness)
        elif mode == "LIGHTNING":
            draw_lightning(frame, p1, p2, color)

        pulse = min(1.0, velocity/40)
        draw_mid_glow(frame, p1, p2, color, pulse)

# ================= HAND LANDMARKER =================
options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=RunningMode.VIDEO,
    num_hands=2,
    min_hand_detection_confidence=0.7,
    min_tracking_confidence=0.7,
    min_hand_presence_confidence=0.7,
)

landmarker = HandLandmarker.create_from_options(options)

# ================= CAMERA =================
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

prev_time = time.time()
prev_dist = 0

# ================= MAIN LOOP =================
while cap.isOpened():
    ret, cam_frame = cap.read()
    if not ret:
        break

    cam_frame = cv2.flip(cam_frame, 1)
    rgb = cv2.cvtColor(cam_frame, cv2.COLOR_BGR2RGB)
    mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

    timestamp = int(time.time()*1000)
    result = landmarker.detect_for_video(mp_img, timestamp)

    mode = "SEARCHING"

    if result.hand_landmarks and len(result.hand_landmarks) == 2:
        hand0, hand1 = result.hand_landmarks

        h, w, _ = cam_frame.shape
        x0, x1 = hand0[0].x*w, hand1[0].x*w
        left, right = (hand0, hand1) if x0 < x1 else (hand1, hand0)
        left, right = smooth_tips(left, right)

        p1 = (int(left[0].x*w), int(left[0].y*h))
        p2 = (int(right[0].x*w), int(right[0].y*h))
        dist = np.hypot(p2[0]-p1[0], p2[1]-p1[1])

        velocity = abs(dist - prev_dist)
        prev_dist = dist

        if dist > 350:
            mode = "PLASMA"
        elif dist > 180:
            mode = "ELASTIC"
        else:
            mode = "LIGHTNING"

        draw_interactive_strings(cam_frame, left, right, mode, velocity)

    # ================= ASPECT RATIO PRESERVE =================
    cam_h, cam_w = cam_frame.shape[:2]
    scale = min(SCREEN_W/cam_w, SCREEN_H/cam_h)
    new_w, new_h = int(cam_w*scale), int(cam_h*scale)
    resized = cv2.resize(cam_frame, (new_w, new_h))

    # ================= BLURRED BACKGROUND =================
    bg = cv2.resize(cam_frame, (SCREEN_W, SCREEN_H))
    bg = cv2.GaussianBlur(bg, (51,51), 0)

    x_offset = (SCREEN_W - new_w)//2
    y_offset = (SCREEN_H - new_h)//2
    bg[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized

    frame = bg

    # ================= HUD =================
    current = time.time()
    fps = 1/(current-prev_time)
    prev_time = current

    cv2.putText(frame, f"FPS: {int(fps)}", (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

    cv2.putText(frame, f"MODE: {mode}", (30, 100),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255,0,255), 2)

    cv2.imshow(WINDOW_NAME, frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()