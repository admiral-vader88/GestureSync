# GestureSync: touchless input and sign language detection

Type, move the cursor and click by moving one hand in front of a webcam. A second script reads American Sign Language letters from the same camera. GestureSync tracks the hand with MediaPipe, draws a keyboard over the camera view and sends the input to your computer through PyAutoGUI. No gloves, sensors or special hardware.

![Virtual keyboard drawn over the webcam view, with hand landmarks tracked](docs/images/virtual_keyboard.png)

*Screenshot from the project paper. The current window also shows two counters at the top.*

**[Read the paper (PDF)](docs/GestureSync_paper.pdf)**

## What's in the repo

| File | What it does |
|---|---|
| `gesturesync.py` | Virtual keyboard and mouse |
| `sign_language_detection.py` | Shows the predicted sign language letter and its confidence |
| `requirements.txt` | Packages for the keyboard and mouse |
| `requirements-sign.txt` | The same, plus TensorFlow for sign language |
| `docs/` | Project paper and images |

## Keyboard and mouse controls

| Action | Gesture |
|---|---|
| Move the cursor | Move your index fingertip |
| Type a key | Hold your index fingertip over it for 1 second |
| Left click | Thumb only, or little finger only |
| Right click | Thumb and index finger |
| Quit | Press Esc with the camera window selected |

Use your **left hand with the palm facing the camera**. Thumb detection assumes that side, so click gestures misread with the right hand.

## Setup

You need a webcam and Python 3.9 to 3.12. The pinned MediaPipe version matters, because newer releases removed the hand-tracking API this project uses.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python gesturesync.py
```

- **macOS:** allow Camera and Accessibility access for your terminal in System Settings.
- **Linux:** install `python3-tk`, and use an X11 session.

Click into the app you want to type in before you start. Keys go to whichever window is selected.

## Sign language detection

This script needs a trained Keras model named `sign_language_model.h5` in the repo folder. **The model is not included yet.** With it in place:

```bash
pip install -r requirements-sign.txt
python sign_language_detection.py
```

It covers 24 letters. J and Z are left out because signing them involves movement, and the script looks at one frame at a time. The model must take 28 x 28 grayscale images scaled from 0 to 1, and return 24 scores in alphabetical order without J and Z.

Press Esc to quit.

## How it works

**Keyboard and mouse**

1. OpenCV reads a webcam frame and mirrors it.
2. MediaPipe finds 21 landmarks on the hand.
3. The index fingertip sets the cursor position and is checked against each key.
4. The program works out which fingers are raised and matches them to a click gesture.
5. PyAutoGUI sends the key press, cursor move or click.

**Sign language**

1. MediaPipe finds the hand, and the script crops the frame to it.
2. The crop is converted to a 28 x 28 grayscale image.
3. A Keras model predicts the letter, which is drawn above the hand.

## Known limits

- The cursor and keyboard are active together, so the pointer moves while you type.
- Moving the cursor into a screen corner triggers PyAutoGUI's fail-safe and stops the program.
- The on-screen "accuracy" figures are placeholders. They count completed actions against frames, and do not measure recognition accuracy.
- The paper also describes music controls such as volume, play/pause and track switching. They are not part of this version of the code.

## Authors

Diya Goyal and Pranav Jha, with Dr. Hemlata Goyal. Manipal University Jaipur.
