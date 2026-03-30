# Quick Start Guide

Get up and running with HarryWho in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: If you have issues with `pyaudio`, see the platform-specific instructions in README.md.

## Step 2: Verify Setup

```bash
python test_setup.py
```

This will check:
- ✓ All packages installed
- ✓ Camera working
- ✓ Microphone accessible
- ✓ MediaPipe functional

## Step 3: Start the Game

```bash
python main.py
```

## Step 4: Position Players

- **Player 1**: Stand on the LEFT side of camera
- **Player 2**: Stand on the RIGHT side of camera
- Make sure BOTH hands are visible
- Wait for wands to appear (Gold for P1, Green for P2)

## Step 5: Start Dueling!

### Cast a Spell:
1. Say spell name clearly: **"EXPELLIARMUS!"**
2. Make a gesture: **Flick** (forward thrust)
3. Point at your opponent
4. Watch for hit or dodge!

### Dodge Attacks:
- Move LEFT or RIGHT when opponent casts
- Successfully dodging = **+10 points**
- "DODGED! +10" appears on screen

### Use Shield:
- Say: **"PROTEGO!"**
- Make: **Swish** gesture (horizontal arc)
- Blocks next attack
- 5 second cooldown

## Controls

- **Q**: Quit game
- **R**: Restart game

## Available Spells (Quick Reference)

| Spell | Gesture | Damage | Effect |
|-------|---------|--------|--------|
| EXPELLIARMUS | Flick | 30 | Disarm |
| STUPEFY | Jab | 25 | Stun |
| INCENDIO | Flick | 20 | Burn DoT |
| AGUAMENTI | Swish | 15 | Remove burn |
| PROTEGO | Swish | 0 | Shield |

## Scoring

- **Hit landed**: Points = Damage dealt
- **Dodged attack**: +10 points
- **Track**: Score, Hits, Dodges (shown under health bar)

## Tips for First Game

1. **Start simple**: Practice with EXPELLIARMUS (just say it and flick forward)
2. **Aim carefully**: Point directly at opponent's hand
3. **Move around**: Dodging is easier than you think!
4. **Use shield**: PROTEGO blocks powerful attacks
5. **Watch cooldowns**: Can't spam the same spell

## Troubleshooting

### Hands not detected?
- Move to better lighting
- Keep hands in frame
- Move closer to camera

### Spells not working?
- Speak LOUDER and CLEARER
- Make BIGGER gestures
- Check if you're on cooldown

### Voice not recognized?
- Game works with gestures only!
- Just make gestures to cast default spells
- Flick = EXPELLIARMUS
- Jab = STUPEFY
- Swish = PROTEGO

## Ready?

You're all set! May the best wizard win! ⚡🪄

For more details, see **README.md**
For implementation details, see **IMPLEMENTATION.md**
