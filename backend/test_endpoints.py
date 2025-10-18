"""
Test script to verify all backend endpoints are working correctly.
Run this after starting the FastAPI server.
"""
import requests
import time
from pathlib import Path

BASE_URL = "http://localhost:8000"

def print_result(test_name, success, message=""):
    status = "✓" if success else "✗"
    print(f"{status} {test_name}")
    if message:
        print(f"  {message}")

def test_health_check():
    """Test root endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/")
        success = response.status_code == 200
        print_result("Health Check (/)", success, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_result("Health Check (/)", False, str(e))
        return False

def test_emotions_list():
    """Test emotions endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/emotions")
        success = response.status_code == 200
        if success:
            data = response.json()
            emotions = data.get('emotions', [])
            print_result("List Emotions (/emotions)", success, f"Found {len(emotions)} emotions: {emotions}")
        else:
            print_result("List Emotions (/emotions)", success)
        return success
    except Exception as e:
        print_result("List Emotions (/emotions)", False, str(e))
        return False

def test_meme_stats():
    """Test meme stats endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/meme-stats")
        success = response.status_code == 200
        if success:
            data = response.json()
            print_result("Meme Stats (/meme-stats)", success, "Variety tracking active")
        else:
            print_result("Meme Stats (/meme-stats)", success)
        return success
    except Exception as e:
        print_result("Meme Stats (/meme-stats)", False, str(e))
        return False

def test_detect_emotion(image_path):
    """Test emotion detection endpoint"""
    try:
        if not Path(image_path).exists():
            print_result("Detect Emotion (/detect-emotion)", False, f"Image not found: {image_path}")
            return False
        
        with open(image_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(f"{BASE_URL}/detect-emotion", files=files)
        
        success = response.status_code == 200
        if success:
            data = response.json()
            emotion = data.get('emotion', 'unknown')
            confidence = data.get('confidence', 0)
            print_result("Detect Emotion (/detect-emotion)", success, 
                        f"Detected: {emotion} ({confidence:.2%} confidence)")
        else:
            print_result("Detect Emotion (/detect-emotion)", success, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_result("Detect Emotion (/detect-emotion)", False, str(e))
        return False

def test_process_pipeline(image_path):
    """Test complete pipeline endpoint"""
    try:
        if not Path(image_path).exists():
            print_result("Process Pipeline (/process)", False, f"Image not found: {image_path}")
            return False
        
        with open(image_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(f"{BASE_URL}/process", files=files)
        
        success = response.status_code == 200
        if success:
            data = response.json()
            emotion = data.get('emotion', 'unknown')
            meme_url = data.get('meme_url', '')
            print_result("Process Pipeline (/process)", success, 
                        f"Emotion: {emotion}, Meme URL: {meme_url}")
        else:
            print_result("Process Pipeline (/process)", success, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_result("Process Pipeline (/process)", False, str(e))
        return False

def test_frontend_endpoint(image_path):
    """Test frontend-specific endpoint that returns image"""
    try:
        if not Path(image_path).exists():
            print_result("Frontend Endpoint (/api/process-image)", False, f"Image not found: {image_path}")
            return False
        
        with open(image_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(f"{BASE_URL}/api/process-image", files=files)
        
        success = response.status_code == 200
        if success:
            emotion = response.headers.get('X-Detected-Emotion', 'unknown')
            confidence = response.headers.get('X-Confidence', '0')
            content_type = response.headers.get('Content-Type', '')
            size = len(response.content)
            print_result("Frontend Endpoint (/api/process-image)", success, 
                        f"Emotion: {emotion}, Confidence: {confidence}, Image size: {size} bytes, Type: {content_type}")
        else:
            print_result("Frontend Endpoint (/api/process-image)", success, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_result("Frontend Endpoint (/api/process-image)", False, str(e))
        return False

def main():
    print("=" * 60)
    print("BACKEND ENDPOINT TESTING")
    print("=" * 60)
    print()
    
    # Test 1: Health check
    print("1. Testing Health Check...")
    test_health_check()
    print()
    
    # Test 2: Emotions list
    print("2. Testing Emotions List...")
    test_emotions_list()
    print()
    
    # Test 3: Meme stats
    print("3. Testing Meme Stats...")
    test_meme_stats()
    print()
    
    # Find a test image
    test_images = list(Path("assets/memes/happy").glob("*.png")) + list(Path("assets/memes/happy").glob("*.jpg"))
    if not test_images:
        print("⚠ No test images found in assets/memes/happy")
        print("  Please add some test images to continue")
        return
    
    test_image = str(test_images[0])
    print(f"Using test image: {test_image}")
    print()
    
    # Test 4: Detect emotion
    print("4. Testing Emotion Detection...")
    test_detect_emotion(test_image)
    print()
    
    # Test 5: Process pipeline
    print("5. Testing Process Pipeline...")
    test_process_pipeline(test_image)
    print()
    
    # Test 6: Frontend endpoint (most important!)
    print("6. Testing Frontend Endpoint (CRITICAL FOR FRONTEND)...")
    test_frontend_endpoint(test_image)
    print()
    
    print("=" * 60)
    print("TESTING COMPLETE!")
    print("=" * 60)
    print()
    print("✨ If all tests passed, your backend is ready for the frontend!")
    print("🚀 Start the frontend with: cd frontend && npm run dev")
    print()

if __name__ == "__main__":
    main()
