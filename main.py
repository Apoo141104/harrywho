"""
HarryWho - Harry Potter Wand Dueling Game
Main entry point and game loop.
"""

import cv2
import time
import sys
from pathlib import Path
from typing import Dict

from src.hand_tracker import HandTracker
from src.wand_renderer import WandRenderer
from src.spell_detector import SpellDetector
from src.hit_detector import HitDetector
from src.game_manager import GameManager
from src.config import *


class HarryWhoGame:
    """Main game class."""

    def __init__(self):
        """Initialize game components."""
        print("Initializing HarryWho...")

        # Initialize camera
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, CAMERA_FPS)

        if not self.cap.isOpened():
            raise RuntimeError("Could not open camera")

        # Get actual frame dimensions
        ret, frame = self.cap.read()
        if not ret:
            raise RuntimeError("Could not read from camera")

        self.frame_height, self.frame_width = frame.shape[:2]
        print(f"Camera initialized: {self.frame_width}x{self.frame_height}")

        # Initialize game components
        spell_data_path = Path(__file__).parent / "assets" / "spells.json"

        self.hand_tracker = HandTracker(
            detection_confidence=HAND_DETECTION_CONFIDENCE,
            tracking_confidence=HAND_TRACKING_CONFIDENCE
        )

        self.renderer = WandRenderer()

        self.game_manager = GameManager(str(spell_data_path))

        self.spell_detector = SpellDetector(self.game_manager.spell_data)

        self.hit_detector = HitDetector(self.frame_width, self.frame_height)

        # Start voice recognition
        print("Starting voice recognition...")
        self.spell_detector.start_voice_recognition()

        print("Game initialized! Press 'Q' to quit, 'R' to restart")
        print("Available spells:")
        for spell_name, spell_data in self.game_manager.spell_data.items():
            print(f"  - {spell_name.upper()}: {spell_data['description']}")

    def run(self):
        """Main game loop."""
        try:
            while True:
                # Capture frame
                ret, frame = self.cap.read()
                if not ret:
                    print("Failed to capture frame")
                    break

                # Flip frame horizontally for mirror view
                frame = cv2.flip(frame, 1)

                current_time = time.time()

                # Update game state (shields, DoT, etc.)
                self.game_manager.update(current_time)

                # Detect hands
                players = self.hand_tracker.process_frame(frame)

                # Update gesture history
                self.spell_detector.update_gesture_history(players)

                # Clear casting state from previous frame
                self.game_manager.clear_casting_state()

                # Check for spell casting (if game not over)
                if not self.game_manager.is_game_over() and len(players) == 2:
                    self._process_spell_casting(players)

                # Render frame
                rendered_frame = self.renderer.render_frame(
                    frame,
                    players,
                    self.game_manager.get_state()
                )

                # Display instructions
                if len(players) < 2:
                    cv2.putText(rendered_frame,
                              "Waiting for 2 players...",
                              (self.frame_width // 2 - 150, self.frame_height // 2),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                              TEXT_COLOR, 2)
                    cv2.putText(rendered_frame,
                              "Stand on opposite sides of the camera",
                              (self.frame_width // 2 - 250, self.frame_height // 2 + 40),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                              TEXT_COLOR, 1)

                # Show frame
                cv2.imshow('HarryWho - Wand Duel', rendered_frame)

                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == ord('Q'):
                    print("Quitting game...")
                    break
                elif key == ord('r') or key == ord('R'):
                    print("Restarting game...")
                    self._restart_game()

        finally:
            self.cleanup()

    def _process_spell_casting(self, players: Dict):
        """Process spell casting for both players."""
        for player_id in [1, 2]:
            if player_id not in players:
                continue

            # Detect spell
            spell_name = self.spell_detector.detect_spell(player_id, players)

            if spell_name:
                print(f"Player {player_id} cast {spell_name.upper()}!")

                target_id = 2 if player_id == 1 else 1

                # Check if it's a shield spell
                if spell_name == 'protego':
                    self.game_manager.cast_spell(
                        player_id, spell_name, target_id,
                        hit_detected=False, damage=None
                    )
                    continue

                # Check for hit (attack spell)
                hit_detected, damage = self.hit_detector.check_hit(
                    player_id, target_id,
                    players, spell_name,
                    self.game_manager.spell_data
                )

                if hit_detected:
                    print(f"  HIT! {damage} damage to Player {target_id}")
                    self.renderer.trigger_hit_flash(target_id)
                    self.renderer.add_spell_particles(
                        players[player_id]['wand_tip'],
                        players[player_id]['wand_vector'],
                        PLAYER1_COLOR if player_id == 1 else PLAYER2_COLOR
                    )
                else:
                    # Spell missed - show dodge notification
                    print(f"  MISSED! Player {target_id} dodged (+10 points)")
                    self.renderer.trigger_dodge_notification(target_id)

                # Cast spell and apply effects
                self.game_manager.cast_spell(
                    player_id, spell_name, target_id,
                    hit_detected, damage
                )

    def _restart_game(self):
        """Restart the game."""
        self.game_manager.reset_game()
        self.spell_detector.clear_history()
        self.renderer.clear_effects()
        print("Game restarted!")

    def cleanup(self):
        """Clean up resources."""
        print("Cleaning up...")
        self.spell_detector.stop_voice_recognition()
        self.hand_tracker.cleanup()
        self.cap.release()
        cv2.destroyAllWindows()


def main():
    """Main entry point."""
    try:
        game = HarryWhoGame()
        game.run()
    except KeyboardInterrupt:
        print("\nGame interrupted by user")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
