import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import math
from collections import deque
import statistics

class GestureTracker:
    def __init__(self):
        base_options = python.BaseOptions(model_asset_path='gesture_recognizer.task')
        options = vision.GestureRecognizerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_hands=1,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.recognizer = vision.GestureRecognizer.create_from_options(options)
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        self.smoothed_center = [0.0, 0.0]
        self.smoothed_index = [0.0, 0.0]
        self.alpha = 0.3
        self.last_center = None
        self.last_pinch = None
        
        # 5-Frame Temporal Stabilization Buffer
        self.gesture_buffer = deque(maxlen=5)
        
    def _is_finger_open(self, landmarks, tip_idx, mcp_idx, wrist_idx=0):
        tip = landmarks[tip_idx]
        mcp = landmarks[mcp_idx]
        wrist = landmarks[wrist_idx]
        
        dist_tip = math.hypot(tip.x - wrist.x, tip.y - wrist.y)
        dist_mcp = math.hypot(mcp.x - wrist.x, mcp.y - wrist.y)
        
        return dist_tip > (dist_mcp * 1.15)
        
    def update(self):
        success, img = self.cap.read()
        if not success:
            return None, "None", None, None, None
            
        img = cv2.flip(img, 1)
        h, w, c = img.shape
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        recognition_result = self.recognizer.recognize(mp_image)
        
        raw_center = None
        raw_index = None
        raw_pinch_dist = None
        gesture_name = "None"
        
        if recognition_result.hand_landmarks:
            landmarks = recognition_result.hand_landmarks[0]
            
            raw_center = (int(landmarks[0].x * w), int(landmarks[0].y * h))
            raw_index = (int(landmarks[8].x * w), int(landmarks[8].y * h))
            
            tx = landmarks[4].x * w
            ty = landmarks[4].y * h
            ix = landmarks[8].x * w
            iy = landmarks[8].y * h
            raw_pinch_dist = ((ix - tx)**2 + (iy - ty)**2) ** 0.5
            
            # Primary Neural Network Inference (Native Google.task)
            if recognition_result.gestures:
                primary_guess = recognition_result.gestures[0][0].category_name
                if primary_guess in ["Closed_Fist", "Open_Palm", "Pointing_Up", "Victory", "Thumb_Down"]:
                     gesture_name = primary_guess
                     
            # Secondary Hybrid Math Fallback Layer (Absolute Guarantee Tracking)
            if gesture_name == "None":
                index_open = self._is_finger_open(landmarks, 8, 5)
                middle_open = self._is_finger_open(landmarks, 12, 9)
                ring_open = self._is_finger_open(landmarks, 16, 13)
                pinky_open = self._is_finger_open(landmarks, 20, 17)
                
                fingers_up = [index_open, middle_open, ring_open, pinky_open]
                count = sum(fingers_up)
                
                if count == 0:
                    gesture_name = "Closed_Fist"
                elif count == 4:
                    gesture_name = "Open_Palm"
                elif fingers_up == [True, False, False, False]:
                    gesture_name = "Pointing_Up"
                elif fingers_up == [True, True, False, False]:
                    gesture_name = "Victory"

            # Temporal Filtering -> Store specific frame reading in Queue
            self.gesture_buffer.append(gesture_name)
            # Find the most common frame reading across buffer span (Mode math)
            smoothed_gesture = statistics.mode(self.gesture_buffer) if len(self.gesture_buffer) > 0 else "None"
            
            cv2.circle(img, raw_center, 15, (0, 255, 0), 2)
            cv2.putText(img, smoothed_gesture, (raw_center[0] - 30, raw_center[1] - 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 255), 2)
            
            if smoothed_gesture == "Pointing_Up":
                cv2.circle(img, raw_index, 10, (0, 0, 255), cv2.FILLED)
                
            for lm in landmarks:
                cv2.circle(img, (int(lm.x*w), int(lm.y*h)), 2, (200, 200, 200), cv2.FILLED)

            if self.smoothed_center == [0.0, 0.0]:
                self.smoothed_center = list(raw_center)
            else:
                self.smoothed_center[0] = self.alpha * raw_center[0] + (1 - self.alpha) * self.smoothed_center[0]
                self.smoothed_center[1] = self.alpha * raw_center[1] + (1 - self.alpha) * self.smoothed_center[1]
                
            if self.smoothed_index == [0.0, 0.0]:
                self.smoothed_index = list(raw_index)
            else:
                self.smoothed_index[0] = self.alpha * raw_index[0] + (1 - self.alpha) * self.smoothed_index[0]
                self.smoothed_index[1] = self.alpha * raw_index[1] + (1 - self.alpha) * self.smoothed_index[1]
                
        else:
            self.gesture_buffer.append("None")
            smoothed_gesture = "None"

        ret_center = (self.smoothed_center[0], self.smoothed_center[1]) if raw_center else None
        ret_index = (self.smoothed_index[0], self.smoothed_index[1]) if raw_index else None
        
        return img, smoothed_gesture, raw_pinch_dist, ret_center, ret_index
        
    def release(self):
        self.cap.release()
