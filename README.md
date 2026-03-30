# HarryWho - Harry Potter Wand Dueling Game

A real-time augmented reality game where two players duel using virtual wands tracked by computer vision. Cast spells using voice commands and wand gestures to defeat your opponent!

## Features

- **Hand Tracking**: Uses MediaPipe to track both players' hands in real-time
- **Voice Recognition**: Cast spells by saying their names out loud
- **Gesture Detection**: Perform wand gestures (flicks, swishes, jabs) to cast spells
- **Hit Detection**: Advanced ray-casting algorithm determines if spells hit their target
- **Health System**: Players have 100 HP, first to 0 loses
- **Spell Effects**: Multiple spells with unique effects (damage, shields, stuns, DoT)
- **Visual Effects**: Wands, spell glows, hit flashes, and particle effects
- **Dodge Mechanic**: Move side-to-side to avoid incoming spells and earn points
- **Scoring System**: Earn points for landing hits and dodging attacks

## Requirements

- Python 3.9 or higher
- Webcam
- Microphone (for voice commands)

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

**Note**: Installing `pyaudio` may require additional system dependencies:

- **macOS**:
  ```bash
  brew install portaudio
  pip install pyaudio
  ```

- **Ubuntu/Debian**:
  ```bash
  sudo apt-get install python3-pyaudio portaudio19-dev
  pip install pyaudio
  ```

- **Windows**:
  ```bash
  pip install pipwin
  pipwin install pyaudio
  ```

## How to Play

1. **Start the game**:
   ```bash
   python main.py
   ```

2. **Position players**:
   - Two players stand in front of the camera
   - Player 1 on the LEFT side of the frame
   - Player 2 on the RIGHT side of the frame
   - Make sure your hands are visible

3. **Cast spells**:
   - Say the spell name clearly (see spell list below)
   - Perform the matching wand gesture
   - Point your wand (hand) at your opponent
   - Both voice and gesture increase accuracy!

4. **Dodge attacks**:
   - Move side-to-side to avoid incoming spells
   - Successfully dodging earns you **+10 points** and increases your dodge count
   - The opponent must aim directly at you for hits to register

5. **Win condition**:
   - Reduce opponent's HP to 0 to win
   - Higher score and more hits/dodges show your skill
   - Use strategy: shields, distance, timing, and movement matter

## Controls

- **Q**: Quit game
- **R**: Restart game

## Available Spells

### Offensive Spells

- **EXPELLIARMUS** (Flick gesture)
  - High damage (30 HP)
  - Disarms opponent (adds cooldown to their spells)
  - Medium range

- **STUPEFY** (Jab gesture)
  - Medium damage (25 HP)
  - Stuns opponent for 2 seconds
  - Medium range

- **INCENDIO** (Flick gesture)
  - Initial damage (20 HP)
  - Burn effect: 2 HP/second for 5 seconds
  - Short range

### Defensive Spells

- **PROTEGO** (Swish gesture)
  - No damage
  - Creates shield that blocks next attack
  - 5 second cooldown

- **AGUAMENTI** (Swish gesture)
  - Small damage (15 HP)
  - Removes burn effects
  - Counter to Incendio

## Gestures

- **Flick**: Quick forward thrust of the hand
- **Jab**: Sharp downward movement
- **Swish**: Horizontal arc motion

## Gameplay Tips

1. **Aim carefully**: Point your wand directly at your opponent for hits to register
2. **Watch your distance**: Spells have maximum ranges and deal more damage up close
3. **Use shields wisely**: Protego has a long cooldown, use it strategically
4. **Combo attacks**: Chain different spells for maximum effectiveness
5. **Stay mobile**: Moving side-to-side makes you harder to hit and earns dodge points
6. **Master dodging**: Each successful dodge gives +10 points - use movement as offense and defense
7. **Track your score**: Monitor hits landed, dodges, and total score in real-time
8. **Listen for cues**: The game announces when spells are cast

## Troubleshooting

### "Could not open camera"
- Make sure your webcam is connected and not in use by another application
- Try unplugging and reconnecting the camera

### "Could not start voice recognition"
- Check microphone permissions
- Ensure microphone is not muted
- Game will continue without voice (gesture-only mode)

### "Hands not detected"
- Ensure good lighting
- Keep hands in frame and visible
- Try moving closer to camera
- Avoid cluttered backgrounds

### "Spells not registering"
- Speak clearly and loudly
- Perform exaggerated gestures
- Check that both players are on opposite sides of frame
- Ensure you're pointing at opponent when casting

### Poor performance/lag
- Close other applications
- Reduce lighting complexity in room
- Ensure good CPU performance

## Technical Details

### Architecture

The game consists of several key modules:

- **Hand Tracker** (`src/hand_tracker.py`): MediaPipe-based hand detection and tracking
- **Wand Renderer** (`src/wand_renderer.py`): Visual effects and UI rendering
- **Spell Detector** (`src/spell_detector.py`): Voice and gesture recognition
- **Hit Detector** (`src/hit_detector.py`): Ray-casting collision detection
- **Game Manager** (`src/game_manager.py`): Game state and rules

### Hit Detection Algorithm

The game uses a sophisticated hit detection system:

1. **Distance Check**: Target must be within spell range
2. **Direction Check**: Ray-casting from wand to target
3. **Accuracy Check**: Wand must be aimed with high precision (cosine similarity > 0.85)
4. **Shield Check**: Protego blocks incoming attacks

Damage is modified by distance (closer = more damage).

### Player Assignment

Players are automatically assigned based on screen position:
- Left half of screen = Player 1 (Gold wand)
- Right half of screen = Player 2 (Green wand)

## Configuration

Game settings can be modified in `src/config.py`:

- Camera resolution and FPS
- Starting HP and damage values
- Detection thresholds
- Spell cooldowns
- Visual effect settings
- Colors and UI settings

Spell properties can be modified in `assets/spells.json`.

## Known Limitations

- Requires good lighting for hand tracking
- Voice recognition requires clear speech
- Two players must stay on opposite sides of frame
- Microphone must support system audio input

## Future Enhancements

Potential improvements:
- Sound effects for spells
- More spell variety and combos
- Tournament mode (best of 5)
- Difficulty levels
- Replay system
- Score tracking across games
- Support for more than 2 players

## Credits

Built with:
- [OpenCV](https://opencv.org/) - Computer vision
- [MediaPipe](https://mediapipe.dev/) - Hand tracking
- [SpeechRecognition](https://pypi.org/project/SpeechRecognition/) - Voice input
- Python and NumPy

## License

This project is for educational and entertainment purposes.

---

**Have fun dueling! May the best wizard win! ⚡🪄**
