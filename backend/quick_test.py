"""
Quick test to verify the /api/process-image endpoint works
"""
import requests
from pathlib import Path

# Find a test image
test_images = list(Path("assets/memes/happy").glob("*.png")) + list(Path("assets/memes/happy").glob("*.jpg"))
if not test_images:
    print("❌ No test images found!")
    exit(1)

test_image = test_images[0]
print(f"📸 Testing with image: {test_image}")

# Test the endpoint
try:
    with open(test_image, 'rb') as f:
        files = {'file': (test_image.name, f, 'image/png')}
        response = requests.post('http://localhost:8000/api/process-image', files=files, timeout=60)
    
    print(f"✓ Status: {response.status_code}")
    
    if response.status_code == 200:
        emotion = response.headers.get('X-Detected-Emotion', 'unknown')
        confidence = response.headers.get('X-Confidence', '0')
        print(f"✓ Detected Emotion: {emotion}")
        print(f"✓ Confidence: {confidence}")
        print(f"✓ Response size: {len(response.content)} bytes")
        print(f"✓ Content-Type: {response.headers.get('Content-Type')}")
        print("\n🎉 ENDPOINT WORKING PERFECTLY!")
    else:
        print(f"❌ Error: {response.text}")
        
except Exception as e:
    print(f"❌ Error: {e}")
