"""
Compatibility layer for MediaPipe old API (solutions) to new API (tasks).
This allows old code using mp.solutions.hands to work with MediaPipe 0.10+
"""

import cv2
import numpy as np
import os
from pathlib import Path
from mediapipe.tasks.python import vision, BaseOptions
from mediapipe import Image, ImageFormat
from mediapipe.tasks.python.vision import RunningMode


class HandsCompat:
    """Compatibility wrapper that mimics mp.solutions.hands.Hands"""

    def __init__(self, static_image_mode=False, max_num_hands=2,
                 min_detection_confidence=0.5, min_tracking_confidence=0.5):
        """Initialize hand landmarker with old API parameters."""

        # Find the model file
        model_path = Path(__file__).parent.parent / "models" / "hand_landmarker.task"
        if not model_path.exists():
            raise FileNotFoundError(
                f"Hand landmarker model not found at {model_path}. "
                "Please download it from: https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
            )

        # Create options for the new API
        base_options = BaseOptions(
            model_asset_path=str(model_path)
        )

        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=RunningMode.IMAGE if static_image_mode else RunningMode.VIDEO,
            num_hands=max_num_hands,
            min_hand_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )

        self.landmarker = vision.HandLandmarker.create_from_options(options)
        self.static_mode = static_image_mode
        self.frame_counter = 0

    def process(self, image: np.ndarray):
        """Process image and return results in old API format."""

        # Convert numpy array to MediaPipe Image
        mp_image = Image(image_format=ImageFormat.SRGB, data=image)

        # Detect hands
        if self.static_mode:
            result = self.landmarker.detect(mp_image)
        else:
            self.frame_counter += 1
            result = self.landmarker.detect_for_video(mp_image, self.frame_counter)

        # Convert new API result to old API format
        return self._convert_result(result)

    def _convert_result(self, result: vision.HandLandmarkerResult):
        """Convert new API result to old API compatible format."""

        class OldStyleResult:
            def __init__(self):
                self.multi_hand_landmarks = []
                self.multi_handedness = []

        old_result = OldStyleResult()

        if result.hand_landmarks:
            # Convert landmarks
            for hand_landmarks in result.hand_landmarks:
                class LandmarkList:
                    def __init__(self, landmarks):
                        self.landmark = landmarks

                old_result.multi_hand_landmarks.append(
                    LandmarkList(hand_landmarks)
                )

            # Convert handedness
            for handedness in result.handedness:
                class Handedness:
                    def __init__(self, classification):
                        self.classification = [classification]

                class Classification:
                    def __init__(self, label, score):
                        self.label = label
                        self.score = score

                # Get the top classification
                top_class = handedness[0]
                classification = Classification(
                    label=top_class.category_name,
                    score=top_class.score
                )

                old_result.multi_handedness.append(
                    Handedness(classification)
                )

        return old_result

    def close(self):
        """Close the landmarker."""
        self.landmarker.close()


class HandsSolutionCompat:
    """Mimics mp.solutions.hands"""

    def __init__(self):
        self.Hands = HandsCompat


class DrawingUtilsCompat:
    """Mimics mp.solutions.drawing_utils"""

    @staticmethod
    def draw_landmarks(image, landmark_list, connections=None,
                      landmark_drawing_spec=None, connection_drawing_spec=None):
        """Draw landmarks on image (simplified version)."""
        if landmark_list is None:
            return

        # Get image dimensions
        h, w = image.shape[:2]

        # Draw landmarks as circles
        for landmark in landmark_list.landmark:
            x = int(landmark.x * w)
            y = int(landmark.y * h)
            cv2.circle(image, (x, y), 3, (0, 255, 0), -1)


class MPSolutionsCompat:
    """Mimics mp.solutions"""

    def __init__(self):
        self.hands = HandsSolutionCompat()
        self.drawing_utils = DrawingUtilsCompat()
