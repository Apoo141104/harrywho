"""Rendering system for wands, effects, and UI."""

import cv2
import numpy as np
import time
from typing import Dict, Tuple, List, Optional
from src.config import *


class WandRenderer:
    """Handles all visual rendering for the game."""

    def __init__(self):
        """Initialize renderer with effect tracking."""
        self.spell_effects = []  # List of active spell effects
        self.hit_flashes = {}    # Player ID -> flash end time
        self.particles = []      # List of particle effects
        self.dodge_notifications = {}  # Player ID -> (message, end_time)

    def render_frame(self, frame: np.ndarray, players: Dict[int, Dict],
                    game_state: Dict) -> np.ndarray:
        """
        Render complete game frame with wands, effects, and UI.

        Args:
            frame: Original camera frame
            players: Player hand data from HandTracker
            game_state: Current game state from GameManager

        Returns:
            Rendered frame
        """
        output = frame.copy()

        # Render wands and effects for each player
        for player_id, hand_data in players.items():
            color = PLAYER1_COLOR if player_id == 1 else PLAYER2_COLOR

            # Check if player has shield active
            has_shield = game_state['players'][player_id].get('shield_active', False)
            if has_shield:
                color = SHIELD_COLOR

            # Check for hit flash
            if player_id in self.hit_flashes:
                if time.time() < self.hit_flashes[player_id]:
                    color = HIT_FLASH_COLOR
                else:
                    del self.hit_flashes[player_id]

            # Draw wand
            self._draw_wand(output, hand_data, color)

            # Draw spell glow if casting
            if game_state['players'][player_id].get('casting', False):
                self._draw_spell_glow(output, hand_data['wand_tip'], color)

        # Render particles
        self._render_particles(output)

        # Render UI
        self._render_ui(output, game_state)

        # Render game status messages
        self._render_status(output, game_state)

        return output

    def _draw_wand(self, frame: np.ndarray, hand_data: Dict, color: Tuple[int, int, int]):
        """Draw wand from wrist to fingertips."""
        wrist = hand_data['wrist']
        wand_tip = hand_data['wand_tip']
        wand_vector = hand_data['wand_vector']

        # Extend wand slightly beyond fingertips
        extended_tip = (
            int(wand_tip[0] + wand_vector[0] * 30),
            int(wand_tip[1] + wand_vector[1] * 30)
        )

        # Draw main wand line
        cv2.line(frame, wrist, extended_tip, color, WAND_THICKNESS)

        # Draw wand tip circle
        cv2.circle(frame, extended_tip, 5, color, -1)

        # Draw wrist anchor
        cv2.circle(frame, wrist, 3, color, -1)

    def _draw_spell_glow(self, frame: np.ndarray, position: Tuple[int, int],
                        color: Tuple[int, int, int]):
        """Draw glowing effect around wand tip when casting."""
        # Draw multiple circles with decreasing opacity
        for i in range(3):
            radius = SPELL_GLOW_RADIUS - i * 5
            alpha = 0.3 - i * 0.1
            overlay = frame.copy()
            cv2.circle(overlay, position, radius, color, -1)
            cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

    def _render_particles(self, frame: np.ndarray):
        """Render and update particle effects."""
        current_time = time.time()
        particles_to_remove = []

        for i, particle in enumerate(self.particles):
            # Check if particle expired
            if current_time > particle['end_time']:
                particles_to_remove.append(i)
                continue

            # Update particle position
            particle['position'] = (
                particle['position'][0] + int(particle['velocity'][0]),
                particle['position'][1] + int(particle['velocity'][1])
            )

            # Draw particle
            cv2.circle(frame, particle['position'], particle['radius'],
                      particle['color'], -1)

        # Remove expired particles (reverse order to maintain indices)
        for i in reversed(particles_to_remove):
            self.particles.pop(i)

    def _render_ui(self, frame: np.ndarray, game_state: Dict):
        """Render health bars and player info."""
        frame_height, frame_width = frame.shape[:2]

        # Player 1 (left side)
        p1_x = 50
        self._draw_health_bar(
            frame,
            x=p1_x,
            y=HEALTH_BAR_Y_OFFSET,
            width=HEALTH_BAR_WIDTH,
            height=HEALTH_BAR_HEIGHT,
            hp=game_state['players'][1]['hp'],
            max_hp=STARTING_HP,
            color=PLAYER1_COLOR,
            label="Player 1"
        )

        # Player 1 score and stats
        self._draw_player_stats(
            frame,
            x=p1_x,
            y=HEALTH_BAR_Y_OFFSET + HEALTH_BAR_HEIGHT + 10,
            player_state=game_state['players'][1],
            color=PLAYER1_COLOR
        )

        # Player 2 (right side)
        p2_x = frame_width - HEALTH_BAR_WIDTH - 50
        self._draw_health_bar(
            frame,
            x=p2_x,
            y=HEALTH_BAR_Y_OFFSET,
            width=HEALTH_BAR_WIDTH,
            height=HEALTH_BAR_HEIGHT,
            hp=game_state['players'][2]['hp'],
            max_hp=STARTING_HP,
            color=PLAYER2_COLOR,
            label="Player 2"
        )

        # Player 2 score and stats
        self._draw_player_stats(
            frame,
            x=p2_x,
            y=HEALTH_BAR_Y_OFFSET + HEALTH_BAR_HEIGHT + 10,
            player_state=game_state['players'][2],
            color=PLAYER2_COLOR
        )

    def _draw_health_bar(self, frame: np.ndarray, x: int, y: int, width: int,
                        height: int, hp: int, max_hp: int,
                        color: Tuple[int, int, int], label: str):
        """Draw a health bar with label."""
        # Background (gray)
        cv2.rectangle(frame, (x, y), (x + width, y + height), (128, 128, 128), -1)

        # Health fill
        hp_width = int((hp / max_hp) * width)
        if hp_width > 0:
            cv2.rectangle(frame, (x, y), (x + hp_width, y + height), color, -1)

        # Border
        cv2.rectangle(frame, (x, y), (x + width, y + height), (255, 255, 255), 2)

        # HP Text
        hp_text = f"{hp}/{max_hp}"
        text_size = cv2.getTextSize(hp_text, cv2.FONT_HERSHEY_SIMPLEX,
                                    TEXT_SCALE * 0.5, TEXT_THICKNESS)[0]
        text_x = x + (width - text_size[0]) // 2
        text_y = y + (height + text_size[1]) // 2
        cv2.putText(frame, hp_text, (text_x, text_y),
                   cv2.FONT_HERSHEY_SIMPLEX, TEXT_SCALE * 0.5,
                   TEXT_COLOR, TEXT_THICKNESS)

        # Label above bar
        cv2.putText(frame, label, (x, y - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, TEXT_SCALE * 0.6,
                   TEXT_COLOR, TEXT_THICKNESS)

    def _draw_player_stats(self, frame: np.ndarray, x: int, y: int,
                          player_state: Dict, color: Tuple[int, int, int]):
        """Draw player statistics (score, dodges, hits)."""
        stats = [
            f"Score: {player_state['score']}",
            f"Hits: {player_state['hits_landed']}",
            f"Dodges: {player_state['dodges']}"
        ]

        line_height = 25
        for i, stat in enumerate(stats):
            cv2.putText(frame, stat, (x, y + i * line_height),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                       color, 1)

    def _render_status(self, frame: np.ndarray, game_state: Dict):
        """Render status messages and game state."""
        frame_height, frame_width = frame.shape[:2]
        current_time = time.time()

        # Render active spells/effects
        y_offset = frame_height - 100

        for player_id in [1, 2]:
            player_state = game_state['players'][player_id]
            x_pos = 50 if player_id == 1 else frame_width - 300

            # Show shield status
            if player_state.get('shield_active', False):
                cv2.putText(frame, "PROTEGO ACTIVE!", (x_pos, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                           SHIELD_COLOR, 2)

            # Show last spell cast
            if player_state.get('last_spell'):
                spell_text = player_state['last_spell'].upper()
                cv2.putText(frame, spell_text, (x_pos, y_offset + 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                           PLAYER1_COLOR if player_id == 1 else PLAYER2_COLOR, 2)

        # Render dodge notifications
        for player_id in list(self.dodge_notifications.keys()):
            message, end_time = self.dodge_notifications[player_id]
            if current_time < end_time:
                # Position notification near player's side
                x_pos = frame_width // 4 if player_id == 1 else 3 * frame_width // 4
                y_pos = frame_height // 2 - 100

                # Draw with fade effect based on remaining time
                alpha = (end_time - current_time) / 1.0  # 1 second duration
                color = (int(0 * alpha + 255 * (1-alpha)),
                        int(255 * alpha),
                        int(0 * alpha))

                cv2.putText(frame, message, (x_pos - 100, y_pos),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.2,
                           color, 3)
            else:
                del self.dodge_notifications[player_id]

        # Game over message
        if game_state.get('game_over', False):
            winner = game_state.get('winner', 0)
            message = f"PLAYER {winner} WINS!"
            text_size = cv2.getTextSize(message, cv2.FONT_HERSHEY_SIMPLEX,
                                       2.0, 3)[0]
            text_x = (frame_width - text_size[0]) // 2
            text_y = frame_height // 2

            # Draw background rectangle
            padding = 20
            cv2.rectangle(frame,
                         (text_x - padding, text_y - text_size[1] - padding),
                         (text_x + text_size[0] + padding, text_y + padding),
                         (0, 0, 0), -1)

            # Draw text
            cv2.putText(frame, message, (text_x, text_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 2.0,
                       PLAYER1_COLOR if winner == 1 else PLAYER2_COLOR, 3)

            # Restart instruction
            restart_msg = "Press 'R' to restart"
            restart_size = cv2.getTextSize(restart_msg, cv2.FONT_HERSHEY_SIMPLEX,
                                          0.8, 2)[0]
            restart_x = (frame_width - restart_size[0]) // 2
            cv2.putText(frame, restart_msg, (restart_x, text_y + 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, TEXT_COLOR, 2)

    def trigger_hit_flash(self, player_id: int):
        """Trigger hit flash effect for a player."""
        self.hit_flashes[player_id] = time.time() + HIT_FLASH_DURATION

    def trigger_dodge_notification(self, player_id: int):
        """Trigger dodge notification for a player."""
        self.dodge_notifications[player_id] = ("DODGED! +10", time.time() + 1.0)

    def add_spell_particles(self, start_pos: Tuple[int, int], direction: np.ndarray,
                          color: Tuple[int, int, int], count: int = 10):
        """Add particle effects for spell casting."""
        current_time = time.time()

        for _ in range(count):
            # Random velocity with some spread
            angle_offset = np.random.uniform(-0.3, 0.3)
            speed = np.random.uniform(5, 15)
            velocity = (
                direction[0] * speed + np.random.uniform(-2, 2),
                direction[1] * speed + np.random.uniform(-2, 2)
            )

            particle = {
                'position': start_pos,
                'velocity': velocity,
                'color': color,
                'radius': np.random.randint(2, 5),
                'end_time': current_time + PARTICLE_LIFETIME
            }
            self.particles.append(particle)

    def clear_effects(self):
        """Clear all active effects."""
        self.spell_effects.clear()
        self.hit_flashes.clear()
        self.particles.clear()
        self.dodge_notifications.clear()
