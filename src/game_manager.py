"""Game state management and logic."""

import time
import json
from typing import Dict, Optional
from src.config import *


class GameManager:
    """Manages game state, player stats, and game flow."""

    def __init__(self, spell_data_path: str):
        """
        Initialize game manager.

        Args:
            spell_data_path: Path to spells.json file
        """
        # Load spell data
        with open(spell_data_path, 'r') as f:
            self.spell_data = json.load(f)

        # Initialize game state
        self.reset_game()

    def reset_game(self):
        """Reset game state for new game."""
        self.game_state = {
            'game_over': False,
            'winner': None,
            'start_time': time.time(),
            'players': {
                1: self._create_player_state(),
                2: self._create_player_state()
            }
        }

    def _create_player_state(self) -> Dict:
        """Create initial player state."""
        return {
            'hp': STARTING_HP,
            'shield_active': False,
            'shield_end_time': 0,
            'last_spell': None,
            'spell_cooldowns': {},  # spell_name -> cooldown_end_time
            'casting': False,
            'last_hit_time': 0,
            'burn_effect': None,  # For Incendio DoT
            'stunned': False,
            'stun_end_time': 0,
            'score': 0,  # Points for dodges and hits
            'dodges': 0,  # Number of successful dodges
            'hits_landed': 0  # Number of successful hits
        }

    def update(self, current_time: float):
        """
        Update game state (shields, DoT effects, etc.).

        Args:
            current_time: Current timestamp
        """
        for player_id in [1, 2]:
            player = self.game_state['players'][player_id]

            # Update shield
            if player['shield_active'] and current_time > player['shield_end_time']:
                player['shield_active'] = False

            # Update stun
            if player['stunned'] and current_time > player['stun_end_time']:
                player['stunned'] = False

            # Apply burn damage over time
            if player['burn_effect']:
                if current_time - player['burn_effect']['last_tick'] >= 1.0:
                    self.apply_damage(player_id, 2)  # 2 damage per second
                    player['burn_effect']['last_tick'] = current_time
                    player['burn_effect']['duration'] -= 1

                    if player['burn_effect']['duration'] <= 0:
                        player['burn_effect'] = None

    def cast_spell(self, player_id: int, spell_name: str, target_id: int,
                   hit_detected: bool, damage: Optional[int]) -> bool:
        """
        Handle spell casting and effects.

        Args:
            player_id: Casting player ID
            spell_name: Name of spell
            target_id: Target player ID
            hit_detected: Whether the spell hit
            damage: Damage amount if hit

        Returns:
            True if spell was successfully cast
        """
        current_time = time.time()
        player = self.game_state['players'][player_id]
        target = self.game_state['players'][target_id]

        # Check if player is stunned
        if player['stunned']:
            return False

        # Check cooldown
        if spell_name in player['spell_cooldowns']:
            if current_time < player['spell_cooldowns'][spell_name]:
                return False

        # Get spell data
        spell = self.spell_data[spell_name]

        # Set cooldown
        player['spell_cooldowns'][spell_name] = current_time + spell['cooldown']
        player['last_spell'] = spell_name
        player['casting'] = True

        # Handle spell effects
        effect = spell.get('effect')

        if effect == 'shield':
            # Protego - activate shield
            player['shield_active'] = True
            player['shield_end_time'] = current_time + SHIELD_DURATION
            return True

        # For attack spells, check if hit
        if not hit_detected or damage is None:
            # Spell missed - give dodge points to target
            target['score'] += 10
            target['dodges'] += 1
            return True  # Spell cast but missed

        # Check if target has shield active
        if target['shield_active']:
            target['shield_active'] = False  # Shield blocks one hit
            return True

        # Apply damage and award hit points to attacker
        self.apply_damage(target_id, damage)
        player['score'] += damage  # Points equal to damage dealt
        player['hits_landed'] += 1

        # Apply special effects
        if effect == 'disarm':
            # Expelliarmus - add extra cooldown to target's spells
            for spell_key in target['spell_cooldowns']:
                target['spell_cooldowns'][spell_key] = current_time + 2.0

        elif effect == 'stun':
            # Stupefy - stun target
            target['stunned'] = True
            target['stun_end_time'] = current_time + 2.0

        elif effect == 'burn':
            # Incendio - apply burn DoT
            target['burn_effect'] = {
                'duration': 5,  # 5 seconds
                'last_tick': current_time
            }

        elif effect == 'water':
            # Aguamenti - remove burn effect
            target['burn_effect'] = None

        return True

    def apply_damage(self, player_id: int, damage: int):
        """
        Apply damage to a player.

        Args:
            player_id: Player to damage
            damage: Amount of damage
        """
        player = self.game_state['players'][player_id]
        player['hp'] = max(0, player['hp'] - damage)
        player['last_hit_time'] = time.time()

        # Check for game over
        if player['hp'] <= WIN_HP_THRESHOLD:
            self.game_state['game_over'] = True
            self.game_state['winner'] = 2 if player_id == 1 else 1

    def clear_casting_state(self):
        """Clear casting flags for all players."""
        for player_id in [1, 2]:
            self.game_state['players'][player_id]['casting'] = False

    def get_state(self) -> Dict:
        """Get current game state."""
        return self.game_state

    def is_game_over(self) -> bool:
        """Check if game is over."""
        return self.game_state['game_over']

    def get_winner(self) -> Optional[int]:
        """Get winner player ID."""
        return self.game_state['winner']
