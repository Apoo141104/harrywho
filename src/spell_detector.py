"""Spell detection using voice commands and gesture recognition."""

import speech_recognition as sr
import numpy as np
import time
import threading
import queue
from typing import Optional, Dict, List, Tuple
from collections import deque
from src.config import *


class SpellDetector:
    """Detects spells through voice commands and wand gestures."""

    def __init__(self, spell_data: Dict):
        """
        Initialize spell detector.

        Args:
            spell_data: Dictionary of spell definitions from spells.json
        """
        self.spell_data = spell_data
        self.spell_names = list(spell_data.keys())

        # Voice recognition
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.voice_queue = queue.Queue()
        self.listening_thread = None
        self.is_listening = False

        # Gesture history for each player
        self.gesture_history = {
            1: deque(maxlen=GESTURE_HISTORY_FRAMES),
            2: deque(maxlen=GESTURE_HISTORY_FRAMES)
        }

        # Last detected spells (to prevent duplicate triggers)
        self.last_spell_time = {1: 0, 2: 0}
        self.spell_debounce = 1.0  # seconds

    def start_voice_recognition(self):
        """Start background voice recognition thread."""
        try:
            self.microphone = sr.Microphone()
            self.is_listening = True
            self.listening_thread = threading.Thread(
                target=self._voice_recognition_loop,
                daemon=True
            )
            self.listening_thread.start()
            print("Voice recognition started")
        except Exception as e:
            print(f"Could not start voice recognition: {e}")
            print("Continuing without voice commands...")

    def stop_voice_recognition(self):
        """Stop voice recognition thread."""
        self.is_listening = False
        if self.listening_thread:
            self.listening_thread.join(timeout=1.0)

    def _voice_recognition_loop(self):
        """Background thread for continuous voice recognition."""
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)

        while self.is_listening:
            try:
                with self.microphone as source:
                    audio = self.recognizer.listen(source, timeout=1.0, phrase_time_limit=2.0)

                try:
                    # Recognize speech
                    text = self.recognizer.recognize_google(audio).lower()
                    print(f"Heard: {text}")

                    # Check if any spell name is in the recognized text
                    for spell_name in self.spell_names:
                        if spell_name in text:
                            self.voice_queue.put({
                                'spell': spell_name,
                                'time': time.time()
                            })
                            break

                except sr.UnknownValueError:
                    pass  # Could not understand audio
                except sr.RequestError as e:
                    print(f"Speech recognition error: {e}")

            except sr.WaitTimeoutError:
                pass  # No speech detected, continue
            except Exception as e:
                print(f"Voice recognition error: {e}")
                time.sleep(0.1)

    def update_gesture_history(self, players: Dict[int, Dict]):
        """Update gesture history with current hand positions."""
        for player_id, hand_data in players.items():
            if player_id in self.gesture_history:
                self.gesture_history[player_id].append({
                    'wrist': hand_data['wrist'],
                    'wand_tip': hand_data['wand_tip'],
                    'wand_vector': hand_data['wand_vector'].copy(),
                    'time': time.time()
                })

    def detect_spell(self, player_id: int, players: Dict[int, Dict]) -> Optional[str]:
        """
        Detect if a player is casting a spell.

        Args:
            player_id: Player ID (1 or 2)
            players: Current player hand data

        Returns:
            Spell name if detected, None otherwise
        """
        current_time = time.time()

        # Check debounce
        if current_time - self.last_spell_time[player_id] < self.spell_debounce:
            return None

        # Check if player hand is detected
        if player_id not in players:
            return None

        # Check voice queue for recent commands
        voice_spell = self._check_voice_queue(current_time)

        # Detect gesture
        gesture = self._detect_gesture(player_id)

        # If we have a voice command, verify with gesture
        if voice_spell:
            expected_gesture = self.spell_data[voice_spell].get('gesture')
            if gesture == expected_gesture or gesture is not None:
                self.last_spell_time[player_id] = current_time
                return voice_spell

        # Gesture-only detection (if voice recognition fails)
        if gesture:
            # Map gesture to default spell
            gesture_spell_map = {
                'flick': 'expelliarmus',
                'jab': 'stupefy',
                'swish': 'protego'
            }
            if gesture in gesture_spell_map:
                self.last_spell_time[player_id] = current_time
                return gesture_spell_map[gesture]

        return None

    def _check_voice_queue(self, current_time: float) -> Optional[str]:
        """Check voice queue for recent commands."""
        recent_threshold = 2.0  # seconds

        try:
            while not self.voice_queue.empty():
                voice_data = self.voice_queue.get_nowait()
                if current_time - voice_data['time'] < recent_threshold:
                    return voice_data['spell']
        except queue.Empty:
            pass

        return None

    def _detect_gesture(self, player_id: int) -> Optional[str]:
        """
        Detect gesture pattern from history.

        Returns:
            'flick', 'jab', 'swish', or None
        """
        history = self.gesture_history[player_id]

        if len(history) < 5:
            return None

        # Get recent positions
        recent = list(history)[-10:]

        # Detect flick (forward thrust)
        if self._is_flick(recent):
            return 'flick'

        # Detect jab (downward movement)
        if self._is_jab(recent):
            return 'jab'

        # Detect swish (horizontal arc)
        if self._is_swish(recent):
            return 'swish'

        return None

    def _is_flick(self, history: List[Dict]) -> bool:
        """Detect quick forward thrust."""
        if len(history) < 5:
            return False

        # Calculate forward movement speed
        start_pos = np.array(history[0]['wand_tip'])
        end_pos = np.array(history[-1]['wand_tip'])

        # Use wand vector direction
        wand_direction = history[-1]['wand_vector']

        # Calculate movement in wand direction
        movement = end_pos - start_pos
        forward_movement = np.dot(movement, wand_direction)

        # Check if significant forward movement
        return forward_movement > FLICK_SPEED_THRESHOLD * 1000

    def _is_jab(self, history: List[Dict]) -> bool:
        """Detect sharp downward movement."""
        if len(history) < 5:
            return False

        # Calculate vertical movement
        start_y = history[0]['wand_tip'][1]
        end_y = history[-1]['wand_tip'][1]

        vertical_movement = end_y - start_y

        # Check for downward movement (y increases downward in screen coords)
        return vertical_movement > JAB_VERTICAL_THRESHOLD * 1000

    def _is_swish(self, history: List[Dict]) -> bool:
        """Detect horizontal arc movement."""
        if len(history) < 8:
            return False

        # Track horizontal movement
        positions = [np.array(h['wand_tip']) for h in history]

        # Calculate horizontal displacement
        start_x = positions[0][0]
        end_x = positions[-1][0]
        horizontal_movement = abs(end_x - start_x)

        # Check for significant horizontal movement
        if horizontal_movement < 50:
            return False

        # Check for arc pattern (middle positions should vary in y)
        y_positions = [p[1] for p in positions]
        y_variance = np.var(y_positions)

        return y_variance > 100  # Some vertical variation indicates arc

    def clear_history(self):
        """Clear gesture history for all players."""
        for player_id in self.gesture_history:
            self.gesture_history[player_id].clear()
            self.last_spell_time[player_id] = 0
