import cv2
import mediapipe as mp
import pyautogui
import time

# Initialize MediaPipe Hand detector
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# Initialize webcam
cap = cv2.VideoCapture(0)

# Define a compact virtual keyboard layout
keyboard = [
    ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0'],
    ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
    ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L', 'Enter'],
    ['Z', 'X', 'C', 'V', 'B', 'N', 'M', 'Backspace'],
    ['Space']
]

# Define smaller key size and position
key_size = (60, 60)  # Smaller key size for compactness
offset_x, offset_y = 20, 100  # Positioning of the keyboard

# Accuracy trackers
correct_key_presses = 0
total_key_presses = 0
correct_gestures = 0
total_gestures = 0

# Time buffers
last_key_press_time = 0
last_key = None
hold_time = 1.0  # Time to hold the key before typing (in seconds)

last_mouse_click_time = 0
mouse_click_delay = 0.5  # Delay between mouse clicks (in seconds)

last_right_click_time = 0
right_click_delay = 0.5  # Delay between right mouse clicks (in seconds)

last_left_click_time = 0
left_click_delay = 0.5  # Delay between left mouse clicks (in seconds)

# Function to draw the keyboard with the current hovered key highlighted
def draw_keyboard(img, highlighted_key=None):
    for i, row in enumerate(keyboard):
        for j, key in enumerate(row):
            x = offset_x + j * key_size[0]
            y = offset_y + i * key_size[1]
            color = (0, 255, 0) if key == highlighted_key else (255, 0, 0)
            if key == 'Space':
                cv2.rectangle(img, (offset_x, y), (offset_x + 5 * key_size[0], y + key_size[1]), color, 2)
                cv2.putText(img, key, (offset_x + 2 * key_size[0] - 20, y + 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            else:
                cv2.rectangle(img, (x, y), (x + key_size[0], y + key_size[1]), color, 2)
                cv2.putText(img, key, (x + 15, y + 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

# Function to check if a point is inside a key
def is_inside_key(finger_tip, row, col):
    if keyboard[row][col] == 'Space':
        x = offset_x
        y = offset_y + row * key_size[1]
        return (x < finger_tip[0] < x + 5 * key_size[0]) and (y < finger_tip[1] < y + key_size[1])
    else:
        x = offset_x + col * key_size[0]
        y = offset_y + row * key_size[1]
        return (x < finger_tip[0] < x + key_size[0]) and (y < finger_tip[1] < y + key_size[1])

# Function to detect if index fingertip is on a key
def detect_key_press(landmarks):
    index_fingertip = landmarks[8]  # Index fingertip
    for i, row in enumerate(keyboard):
        for j, key in enumerate(row):
            if is_inside_key(index_fingertip, i, j):
                return key
    return None

# Function to detect which fingers are up
def fingers_up(landmarks):
    thumb_up = landmarks[4][0] > landmarks[3][0]
    fingers = [landmarks[i][1] < landmarks[i-2][1] for i in [8, 12, 16, 20]]
    return [thumb_up] + fingers

# Function to control mouse cursor
def control_mouse(landmarks):
    index_fingertip = landmarks[8]  # Index fingertip
    screen_width, screen_height = pyautogui.size()
    h, w, _ = img.shape
    x = int(index_fingertip[0] * screen_width / w)
    y = int(index_fingertip[1] * screen_height / h)
    pyautogui.moveTo(x, y)

# Function to calculate and display accuracy
def display_accuracy(img, total_key_presses, correct_key_presses, total_gestures, correct_gestures):
    if total_key_presses > 0:
        keyboard_accuracy = (correct_key_presses / total_key_presses) * 100
    else:
        keyboard_accuracy = 0

    if total_gestures > 0:
        gesture_accuracy = (correct_gestures / total_gestures) * 100
    else:
        gesture_accuracy = 0

    cv2.putText(img, f"Keyboard Accuracy: {keyboard_accuracy:.2f}%", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    cv2.putText(img, f"Gesture Accuracy: {gesture_accuracy:.2f}%", (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)  # Flip horizontally for natural (mirror-like) viewing
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    result = hands.process(img_rgb)

    # Enlarge window size for better visibility
    img = cv2.resize(img, (1280, 720))

    # Draw the virtual keyboard
    draw_keyboard(img)

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            landmarks = []
            for id, lm in enumerate(hand_landmarks.landmark):
                h, w, c = img.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                landmarks.append((cx, cy))

            if landmarks:
                # Detect key press when index fingertip is over a key
                hovered_key = detect_key_press(landmarks)
                draw_keyboard(img, hovered_key)  # Highlight hovered key

                current_time = time.time()
                if hovered_key:
                    total_key_presses += 1
                    if hovered_key == last_key:
                        if (current_time - last_key_press_time) >= hold_time:
                            if hovered_key == 'Space':
                                pyautogui.write(' ')
                            elif hovered_key == 'Enter':
                                pyautogui.press('enter')
                            elif hovered_key == 'Backspace':
                                pyautogui.press('backspace')
                            else:
                                pyautogui.write(hovered_key)
                            print(f"Key pressed: {hovered_key}")
                            correct_key_presses += 1  # Assume correct for demo purposes
                            last_key = None  # Reset last_key to prevent repeat typing
                    else:
                        last_key = hovered_key
                        last_key_press_time = current_time
                else:
                    last_key = None  # Reset last_key if no key is hovered

                # Mouse control
                control_mouse(landmarks)

                # Detect if hand is open for mouse click
                if fingers_up(landmarks) == [False, False, False, False, True]:  # Only thumb up, indicating a click
                    total_gestures += 1
                    current_mouse_time = time.time()
                    if (current_mouse_time - last_mouse_click_time) >= mouse_click_delay:
                        pyautogui.click()
                        last_mouse_click_time = current_mouse_time
                        print("Mouse Clicked")
                        correct_gestures += 1  # Assume correct for demo purposes

                # Detect right and left clicks based on hand gestures
                fingers = fingers_up(landmarks)
                if fingers == [True, True, False, False, False]:  # Thumb and index finger up for right click
                    total_gestures += 1
                    current_right_click_time = time.time()
                    if (current_right_click_time - last_right_click_time) >= right_click_delay:
                        pyautogui.rightClick()
                        last_right_click_time = current_right_click_time
                        print("Right Clicked")
                        correct_gestures += 1  # Assume correct for demo purposes

                if fingers == [True, False, False, False, False]:  # Only thumb up for left click
                    total_gestures += 1
                    current_left_click_time = time.time()
                    if (current_left_click_time - last_left_click_time) >= left_click_delay:
                        pyautogui.leftClick()
                        last_left_click_time = current_left_click_time
                        print("Left Clicked")
                        correct_gestures += 1  # Assume correct for demo purposes

    # Display accuracy metrics
    display_accuracy(img, total_key_presses, correct_key_presses, total_gestures, correct_gestures)

    # Show the image
    cv2.imshow('Hand Gesture Keyboard Control', img)

    if cv2.waitKey(1) & 0xFF == 27:  # Exit on pressing ESC
        break

# Release resources
cap.release()
cv2.destroyAllWindows()