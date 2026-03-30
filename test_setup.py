"""
Quick test script to verify setup and dependencies.
Run this before playing to ensure everything is working.
"""

import sys
import importlib


def test_imports():
    """Test if all required packages are installed."""
    print("Testing dependencies...\n")

    packages = {
        'cv2': 'opencv-python',
        'mediapipe': 'mediapipe',
        'speech_recognition': 'SpeechRecognition',
        'pyaudio': 'pyaudio',
        'numpy': 'numpy'
    }

    all_good = True

    for module_name, package_name in packages.items():
        try:
            importlib.import_module(module_name)
            print(f"✓ {package_name} is installed")
        except ImportError:
            print(f"✗ {package_name} is NOT installed")
            print(f"  Install with: pip install {package_name}")
            all_good = False

    print()
    return all_good


def test_camera():
    """Test if camera is accessible."""
    print("Testing camera...\n")

    try:
        import cv2
        cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            print("✗ Could not open camera")
            print("  Make sure your webcam is connected and not in use")
            return False

        ret, frame = cap.read()
        if not ret:
            print("✗ Could not read from camera")
            cap.release()
            return False

        height, width = frame.shape[:2]
        print(f"✓ Camera is working ({width}x{height})")

        cap.release()
        return True

    except Exception as e:
        print(f"✗ Camera test failed: {e}")
        return False


def test_microphone():
    """Test if microphone is accessible."""
    print("\nTesting microphone...\n")

    try:
        import speech_recognition as sr

        recognizer = sr.Recognizer()

        # List available microphones
        mic_list = sr.Microphone.list_microphone_names()
        print(f"Found {len(mic_list)} microphone(s):")
        for i, name in enumerate(mic_list[:5]):  # Show first 5
            print(f"  {i}: {name}")

        if len(mic_list) > 5:
            print(f"  ... and {len(mic_list) - 5} more")

        # Try to initialize default microphone
        try:
            mic = sr.Microphone()
            print("\n✓ Microphone is accessible")
            return True
        except Exception as e:
            print(f"\n✗ Could not initialize microphone: {e}")
            return False

    except Exception as e:
        print(f"✗ Microphone test failed: {e}")
        return False


def test_mediapipe():
    """Test MediaPipe hand tracking."""
    print("\nTesting MediaPipe...\n")

    try:
        import mediapipe as mp
        import cv2
        import numpy as np

        mp_hands = mp.solutions.hands
        hands = mp_hands.Hands(
            static_image_mode=True,
            max_num_hands=2,
            min_detection_confidence=0.5
        )

        # Create a dummy image
        test_image = np.zeros((480, 640, 3), dtype=np.uint8)

        # Try to process (will find nothing, but tests if it works)
        results = hands.process(test_image)

        hands.close()

        print("✓ MediaPipe is working")
        return True

    except Exception as e:
        print(f"✗ MediaPipe test failed: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 50)
    print("HarryWho - Setup Verification")
    print("=" * 50)
    print()

    results = []

    # Test imports
    results.append(("Dependencies", test_imports()))

    # Test hardware
    results.append(("Camera", test_camera()))
    results.append(("Microphone", test_microphone()))

    # Test MediaPipe
    results.append(("MediaPipe", test_mediapipe()))

    # Summary
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)

    all_passed = True
    for name, passed in results:
        status = "PASS" if passed else "FAIL"
        symbol = "✓" if passed else "✗"
        print(f"{symbol} {name}: {status}")
        if not passed:
            all_passed = False

    print()

    if all_passed:
        print("🎉 All tests passed! You're ready to play HarryWho!")
        print("\nRun the game with: python main.py")
        return 0
    else:
        print("⚠️  Some tests failed. Please fix the issues above.")
        print("\nFor installation help, see README.md")
        return 1


if __name__ == "__main__":
    sys.exit(main())
