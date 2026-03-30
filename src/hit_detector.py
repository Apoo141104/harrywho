"""Hit detection logic for spell attacks."""

import numpy as np
from typing import Dict, Optional, Tuple
from src.config import *


class HitDetector:
    """Determines if spell attacks hit their targets."""

    def __init__(self, frame_width: int, frame_height: int):
        """
        Initialize hit detector.

        Args:
            frame_width: Width of video frame
            frame_height: Height of video frame
        """
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.max_range_pixels = frame_width * MAX_SPELL_RANGE

    def check_hit(self, attacker_id: int, target_id: int,
                 players: Dict[int, Dict], spell_name: str,
                 spell_data: Dict) -> Tuple[bool, Optional[int]]:
        """
        Check if an attack hits the target.

        Args:
            attacker_id: Attacking player ID
            target_id: Target player ID
            players: Current player hand data
            spell_name: Name of spell being cast
            spell_data: Spell properties from spells.json

        Returns:
            (hit_detected: bool, damage: int or None)
        """
        # Check if both players are detected
        if attacker_id not in players or target_id not in players:
            return False, None

        attacker = players[attacker_id]
        target = players[target_id]

        # Get spell properties
        spell = spell_data[spell_name]
        spell_range = spell['range'] * self.frame_width
        base_damage = spell['damage']

        # 1. Distance check
        distance = self._calculate_distance(
            attacker['wrist'],
            target['wrist']
        )

        if distance > spell_range:
            return False, None

        # 2. Direction check (is wand pointing at target?)
        is_aimed = self._is_aimed_at_target(
            attacker['wrist'],
            attacker['wand_vector'],
            target['wrist']
        )

        if not is_aimed:
            return False, None

        # 3. Calculate damage with distance multiplier
        distance_factor = 1.0 - (distance / spell_range)
        distance_factor = max(0.5, distance_factor)  # Minimum 50% damage
        damage = int(base_damage * distance_factor)

        return True, damage

    def _calculate_distance(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> float:
        """Calculate Euclidean distance between two points."""
        return np.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)

    def _is_aimed_at_target(self, attacker_wrist: Tuple[int, int],
                           attacker_vector: np.ndarray,
                           target_wrist: Tuple[int, int]) -> bool:
        """
        Check if attacker's wand is aimed at target using ray casting.

        Args:
            attacker_wrist: Attacker's wrist position
            attacker_vector: Attacker's wand direction (normalized)
            target_wrist: Target's wrist position

        Returns:
            True if wand is aimed at target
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

        # Calculate cosine similarity (how aligned the wand is with target direction)
        dot_product = np.dot(attacker_vector, to_target_normalized)

        # Target must be in front and well-aligned
        if dot_product < MIN_AIM_ACCURACY:
            return False

        # Calculate perpendicular distance from ray to target
        # Project to_target onto attacker_vector
        projection_length = np.dot(to_target, attacker_vector)

        # Check if target is in front
        if projection_length < 0:
            return False

        # Calculate perpendicular distance
        projection_point = attacker_vector * projection_length
        perpendicular = to_target - projection_point
        perpendicular_distance = np.linalg.norm(perpendicular)

        # Normalize by distance
        normalized_distance = perpendicular_distance / (distance_to_target + 1e-8)

        return normalized_distance < HIT_DISTANCE_THRESHOLD

    def calculate_spell_range(self, spell_name: str, spell_data: Dict) -> float:
        """Calculate spell range in pixels."""
        return spell_data[spell_name]['range'] * self.frame_width
