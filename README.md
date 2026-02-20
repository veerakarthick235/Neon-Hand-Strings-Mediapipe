# 🌌 Neon Hand Strings — Real-Time MediaPipe Interaction System

A fullscreen, cinematic, real-time hand interaction visualizer built with **MediaPipe Hand Landmarker (Tasks API)**, OpenCV, and physics-driven rendering.

This project transforms hand movements into **neon plasma strings, elastic energy bands, and lightning arcs** with dynamic color intelligence and gesture-based mode switching.

---

## 🎥 Demo Features

- 🖐️ Dual-hand tracking (MediaPipe Tasks API)
- 🌈 Per-finger neon color mapping (HSV spectrum)
- ⚡ Gesture-driven interaction modes:
  - **Plasma Mode** → hands far apart
  - **Elastic Mode** → medium distance
  - **Lightning Mode** → hands close
- 🎯 Physics-based thickness & energy pulse
- 🧠 Fingertip smoothing (temporal averaging)
- 🖥️ True fullscreen cinematic output
- 🌫️ Aspect-ratio preserved camera with blurred background
- ✨ Animated neon startup splash screen
- 📊 Real-time FPS + mode HUD
- 🚀 Optimized VIDEO mode for high FPS

---

## 🧱 Tech Stack

- **Computer Vision:** MediaPipe Hand Landmarker (Tasks API)
- **Rendering:** OpenCV (neon compositing, glow, lightning synthesis)
- **Math/Physics:** NumPy
- **Language:** Python 3.10 / 3.11

---

## 📦 Installation

```bash
pip install mediapipe==0.10.9 protobuf==3.20.3 opencv-python numpy
```

> ⚠️ Do not install TensorFlow — not required.

---

## ▶️ Run

```bash
python neon_hand_strings.py
```

Press **ESC** to exit.

---

## 🧠 How It Works

### 1. Hand Tracking
MediaPipe detects 21 landmarks per hand. Fingertips (IDs 4, 8, 12, 16, 20) are extracted and smoothed using a short temporal buffer.

### 2. Mode Switching
Distance between palm centers determines rendering mode:

| Distance | Mode |
|----------|------|
> 350 px | Plasma beams |
180–350 px | Elastic energy bands |
< 180 px | Lightning arcs |

### 3. Physics Layer
- Thickness ∝ string tension  
- Midpoint glow ∝ motion velocity  
- Lightning jitter when tension is high  

### 4. Cinematic Rendering
- Aspect-ratio preserved camera feed  
- Gaussian-blurred fullscreen background  
- Additive neon glow compositing  

---

## 📊 Performance

| Hardware | FPS |
|----------|-----|
Intel i5 (integrated GPU) | 25–35 FPS |
Intel i7 / Ryzen 7 | 35–60 FPS |

Lower camera resolution to increase FPS.

---

## 🧪 Controls

- Move hands apart → Plasma mode 🌌  
- Medium distance → Elastic mode 🔗  
- Bring hands close → Lightning mode ⚡  
- ESC → Exit  

---

## 🧩 Future Enhancements

- Depth-based glow using landmark.z  
- Audio synthesis from string tension 🎵  
- Gesture classification (pinch, open, rock)  
- OpenGL shader bloom pipeline  
- Recording & cinematic export  

---

## 📁 Project Structure

```
neon-hand-strings-mediapipe/
│── app.py
│── hand_landmarker.task
│── README.md
```

---

## 🏆 Use Cases

- Computer vision portfolio projects  
- Interactive installations  
- Hackathon demos  
- HCI / gesture research prototypes  
- Real-time visual performance tools  

---

## 📜 License

MIT License — free to use and modify.

---

## 🙌 Acknowledgements

- MediaPipe by Google  
- OpenCV Community  

---

⭐ If you found this useful, consider starring the repository.
