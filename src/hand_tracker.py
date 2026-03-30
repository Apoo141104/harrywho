"""Hand tracking using MediaPipe for wand detection."""

import cv2
import numpy as np
from typing import Optional, Dict, Tuple, List
from src.mediapipe_compat import MPSolutionsCompat


class HandTracker:
    """Tracks hands and calculates wand positions and directions."""

    def __init__(self, detection_confidence=0.7, tracking_confidence=0.5):
        """Initialize MediaPipe hand tracking."""
        mp_solutions = MPSolutionsCompat()
        self.mp_hands = mp_solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )
        self.mp_draw = mp_solutions.drawing_utils

    def process_frame(self, frame: np.ndarray) -> Dict[int, Dict]:
        """
        Process a frame and detect hands.

        Args:
            frame: BGR image from camera

        Returns:
            Dictionary mapping player_id (1 or 2) to hand data:
            {
                'landmarks': MediaPipe landmarks,
                'wrist': (x, y) in pixels,
                'wand_tip': (x, y) in pixels,
                'wand_vector': normalized (dx, dy),
                'hand_type': 'Left' or 'Right'
            }
        """
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)

        players = {}

        if results.multi_hand_landmarks and results.multi_handedness:
            frame_height, frame_width = frame.shape[:2]

            for hand_landmarks, handedness in zip(results.multi_hand_landmarks,
                                                   results.multi_handedness):
                # Extract key landmarks
                wrist = hand_landmarks.landmark[0]
                index_tip = hand_landmarks.landmark[8]
                middle_tip = hand_landmarks.landmark[12]

                # Convert to pixel coordinates
                wrist_px = self._to_pixel_coords(wrist, frame_width, frame_height)
                index_tip_px = self._to_pixel_coords(index_tip, frame_width, frame_height)
                middle_tip_px = self._to_pixel_coords(middle_tip, frame_width, frame_height)

                # Calculate wand tip (average of index and middle fingertips)
                wand_tip_px = (
                    (index_tip_px[0] + middle_tip_px[0]) // 2,
                    (index_tip_px[1] + middle_tip_px[1]) // 2
                )

                # Calculate wand direction vector
                wand_vector = np.array([
                    wand_tip_px[0] - wrist_px[0],
                    wand_tip_px[1] - wrist_px[1]
                ], dtype=np.float32)

                # Normalize vector
                vector_length = np.linalg.norm(wand_vector)
                if vector_length > 0:
                    wand_vector = wand_vector / vector_length

                # Assign player based on hand position (left half = P1, right half = P2)
                player_id = 1 if wrist_px[0] < frame_width / 2 else 2

                # Get hand type (Left/Right)
                hand_type = handedness.classification[0].label

                players[player_id] = {
                    'landmarks': hand_landmarks,
                    'wrist': wrist_px,
                    'wand_tip': wand_tip_px,
                    'wand_vector': wand_vector,
                    'hand_type': hand_type,
                    'index_tip': index_tip_px,
                    'middle_tip': middle_tip_px
                }

        return players

    def _to_pixel_coords(self, landmark, frame_width: int, frame_height: int) -> Tuple[int, int]:
        """Convert normalized landmark coordinates to pixel coordinates."""
        return (
            int(landmark.x * frame_width),
            int(landmark.y * frame_height)
        )

    def calculate_distance(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> float:
        """Calculate Euclidean distance between two points."""
        return np.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)

    def calculate_angle(self, vector1: np.ndarray, vector2: np.ndarray) -> float:
        """Calculate angle between two vectors in degrees."""
        # Ensure vectors are normalized
        v1 = vector1 / (np.linalg.norm(vector1) + 1e-8)
        v2 = vector2 / (np.linalg.norm(vector2) + 1e-8)

        # Calculate cosine similarity
        cos_angle = np.dot(v1, v2)
        cos_angle = np.clip(cos_angle, -1.0, 1.0)

        # Convert to degrees
        angle = np.arccos(cos_angle) * 180 / np.pi
        return angle

    def is_pointing_at(self, attacker_wrist: Tuple[int, int],
                      attacker_vector: np.ndarray,
                      target_wrist: Tuple[int, int],
                      threshold: float = 0.15) -> bool:
        """
        Check if attacker's wand is pointing at target using ray casting.

        Args:
            attacker_wrist: Attacker's wrist position in pixels
            attacker_vector: Attacker's wand direction (normalized)
            target_wrist: Target's wrist position in pixels
            threshold: Maximum distance from ray to target (normalized)

        Returns:
            True if wand is pointing at target
        """
        # Vector from attacker to target
        to_target = np.array([
            target_wrist[0] - attacker_wrist[0],
            target_wrist[1] - attacker_wrist[1]
        ], dtype=np.float32)

        # Distance to target
        distance_to_target = np.linalg.norm(to_target)
        if distance_to_target < 1e-6:
            return False

        # Normalize
        to_target_normalized = to_target / distance_to_target

        # Calculate dot product (projection)
        projection = np.dot(to_target_normalized, attacker_vector)

        # Check if target is in front of attacker
        if projection < 0.5:  # Target must be somewhat in front
            return False

        # Calculate perpendicular distance from ray to target
        # Using cross product in 2D
        cross = abs(attacker_vector[0] * to_target[1] - attacker_vector[1] * to_target[0])
        perpendicular_distance = cross / (np.linalg.norm(attacker_vector) + 1e-8)

        # Normalize by distance to target
        normalized_distance = perpendicular_distance / (distance_to_target + 1e-8)

        return normalized_distance < threshold

    def cleanup(self):
        """Release MediaPipe resources."""
        self.hands.close()
