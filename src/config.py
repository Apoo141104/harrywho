"""Game configuration and constants."""

# Camera settings
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
CAMERA_FPS = 30

# Game settings
STARTING_HP = 100
WIN_HP_THRESHOLD = 0

# Player colors (BGR format for OpenCV)
PLAYER1_COLOR = (0, 215, 255)  # Gold
PLAYER2_COLOR = (0, 255, 0)    # Green
HIT_FLASH_COLOR = (0, 0, 255)  # Red
SHIELD_COLOR = (255, 255, 0)   # Cyan

# Wand settings
WAND_THICKNESS = 3
WAND_LENGTH_MULTIPLIER = 1.5  # Extended beyond fingertips

# Hit detection thresholds
MAX_SPELL_RANGE = 0.7  # Fraction of screen width
HIT_DISTANCE_THRESHOLD = 0.15  # Distance from ray to target (normalized)
MIN_AIM_ACCURACY = 0.85  # Cosine similarity threshold for aiming

# Spell cooldowns (seconds)
SPELL_COOLDOWN = 2.0
SHIELD_COOLDOWN = 5.0
SHIELD_DURATION = 3.0

# Gesture detection
GESTURE_HISTORY_FRAMES = 15
FLICK_SPEED_THRESHOLD = 0.05  # Normalized speed threshold
SWISH_ANGLE_THRESHOLD = 30    # Degrees
JAB_VERTICAL_THRESHOLD = 0.04  # Normalized vertical movement

# Visual effects
SPELL_GLOW_RADIUS = 20
SPELL_GLOW_DURATION = 0.5  # seconds
HIT_FLASH_DURATION = 0.3   # seconds
PARTICLE_LIFETIME = 1.0    # seconds

# UI settings
HEALTH_BAR_WIDTH = 200
HEALTH_BAR_HEIGHT = 20
HEALTH_BAR_Y_OFFSET = 50
TEXT_COLOR = (255, 255, 255)
TEXT_SCALE = 0.8
TEXT_THICKNESS = 2

# Speech recognition settings
SPEECH_CONFIDENCE_THRESHOLD = 0.7
SPEECH_TIMEOUT = 2.0  # seconds to wait for speech
SPEECH_PHRASE_TIME_LIMIT = 3.0  # max seconds per phrase

# Hand tracking settings
HAND_DETECTION_CONFIDENCE = 0.7
HAND_TRACKING_CONFIDENCE = 0.5
MAX_NUM_HANDS = 2
