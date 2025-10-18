# 🎰 EMOTIONAL JACKPOT - HACKATHON DEPLOYMENT GUIDE

## 🚀 QUICK START (WIN THAT HACKATHON!)

### Backend Setup (Terminal 1)

```powershell
cd c:\College\Hackathons\KJ_Hack\face-2-meme\backend
uvicorn main:app --reload --port 8000
```

**Expected Output:**
```
✓ Loaded MobileNetV2 emotion model from ...emotion_teller.pth
INFO:     Application startup complete.
```

### Frontend Setup (Terminal 2)

```powershell
cd c:\College\Hackathons\KJ_Hack\face-2-meme\frontend
npm run dev
```

**Expected Output:**
```
  VITE ready in XXX ms
  ➜  Local:   http://localhost:5173/
```

## 📡 VERIFIED ENDPOINTS

### Backend API (Port 8000)

✅ **Health Check**
- `GET /` - API status and info

✅ **Emotion Detection**
- `POST /detect-emotion` - Detect emotion from image (JSON response)
- `POST /api/process-image` - **FRONTEND ENDPOINT** - Returns meme image directly with emotion in header

✅ **Complete Pipeline**
- `POST /process` - Full pipeline: detect emotion + get meme (JSON response)

✅ **Meme Management**
- `POST /get-meme?emotion={emotion}` - Get random meme for specific emotion
- `GET /meme/latest` - Get most recent generated meme
- `GET /meme/{filename}` - Get specific meme by filename
- `GET /emotions` - List all available emotions
- `GET /meme-stats` - View meme variety tracking status

✅ **Static Files**
- `GET /outputs/{filename}` - Direct access to generated memes

## 🎯 FRONTEND-BACKEND INTEGRATION

### How It Works:

1. **User allows camera** → Video stream starts
2. **User inserts coin** → Credits increase
3. **User pulls lever** → Game captures frame
4. **Frontend sends image** to `/api/process-image`
5. **Backend processes:**
   - Detects emotion using MobileNetV2 model
   - Selects random meme (with variety tracking)
   - Returns meme image with emotion in header
6. **Frontend displays:**
   - Detected emotion from `X-Detected-Emotion` header
   - Meme image from response body
   - "JACKPOT!" celebration

### Key Features Implemented:

✅ **Camera Capture** - Real-time webcam with frozen frame capture
✅ **Image Upload** - Captured frame sent as PNG blob to backend
✅ **Emotion Detection** - MobileNetV2 CNN model (7 emotions)
✅ **Meme Variety** - Intelligent tracking prevents repeated memes
✅ **Unique Outputs** - Timestamp-based filenames for each generation
✅ **Auto Cleanup** - Keeps only last 10 generated memes
✅ **CORS Enabled** - Full cross-origin support
✅ **Error Handling** - Graceful fallbacks and user feedback

## 🎭 SUPPORTED EMOTIONS

1. **happy** 😊
2. **sad** 😢
3. **angry** 😠
4. **surprise** 😲
5. **fear** 😨
6. **disgust** 🤢
7. **neutral** 😐

## 📊 API RESPONSE FORMATS

### `/api/process-image` (Frontend Endpoint)
**Request:**
```
POST /api/process-image
Content-Type: multipart/form-data
Body: file (image)
```

**Response:**
```
Status: 200 OK
Headers:
  X-Detected-Emotion: happy
  X-Confidence: 0.95
  Content-Type: image/png
  Access-Control-Expose-Headers: X-Detected-Emotion, X-Confidence

Body: [Binary PNG Image Data]
```

### `/process` (JSON Endpoint)
**Response:**
```json
{
  "emotion": "happy",
  "confidence": 0.95,
  "meme_filename": "politician_a.png",
  "output_path": "C:\\...\\meme_happy_20251015_143052_123.png",
  "meme_url": "/meme/meme_happy_20251015_143052_123.png",
  "success": true,
  "message": "Detected happy with 95.00% confidence"
}
```

## 🔧 TROUBLESHOOTING

### Backend Issues:

**Problem:** "Could not import module 'main'"
**Solution:** Make sure you're in the backend directory before running uvicorn

**Problem:** Model loading slow
**Solution:** Normal! MobileNetV2 loads once at startup (5-10 seconds)

**Problem:** Image processing takes 20-30 seconds
**Solution:** Expected on CPU. Model inference is compute-intensive.

### Frontend Issues:

**Problem:** Camera not working
**Solution:** Grant camera permissions, use HTTPS or localhost

**Problem:** "Failed to process image"
**Solution:** Check backend is running on port 8000

**Problem:** Meme not updating
**Solution:** Fixed! Now generates unique filename per request

## 🎨 MEME FOLDER STRUCTURE

```
backend/assets/memes/
├── happy/
│   ├── happy1.png
│   ├── happy2.png
│   └── *.jpg (also supported!)
├── sad/
├── angry/
├── surprise/
├── fear/
├── disgust/
└── neutral/
```

**Supported formats:** PNG, JPG, JPEG, GIF, WEBP

## 💡 DEMO TIPS

1. **Good lighting** - Face should be well-lit
2. **Face the camera** - Model works best with frontal faces
3. **Express emotion** - Exaggerate facial expressions for best results
4. **Wait for processing** - 20-30 sec on CPU is normal
5. **Show variety** - Try different emotions to demonstrate meme variety

## 🏆 WINNING FEATURES TO HIGHLIGHT

1. **Real AI Model** - Actual MobileNetV2 emotion detection (not mock!)
2. **Smart Meme Selection** - Variety tracking prevents repetition
3. **Retro Arcade UI** - Full pixel-art casino theme with animations
4. **Live Camera Integration** - Real-time face capture
5. **Complete Pipeline** - End-to-end from face to meme in one click
6. **Production Ready** - CORS, error handling, cleanup, scalable

## 📝 PRESENTATION POINTS

### Technical Stack:
- **Frontend:** React + TypeScript + Vite + Motion + TailwindCSS
- **Backend:** FastAPI + PyTorch + OpenCV + DeepFace
- **AI Model:** MobileNetV2 pre-trained on emotion dataset
- **Architecture:** RESTful API with image processing pipeline

### Innovation:
- Combines emotion AI with meme culture
- Gamified interaction (slot machine mechanics)
- Intelligent meme variety system
- Real-time face processing

### Women in Tech Focus:
- Demonstrates technical excellence in AI/ML
- Full-stack development showcase
- Creative problem-solving
- User experience focus

## ⚡ FINAL CHECKLIST

- [ ] Backend running on port 8000
- [ ] Frontend running on port 5173 (or Vite's assigned port)
- [ ] Camera permission granted
- [ ] At least 2-3 memes per emotion folder
- [ ] Test one complete flow: camera → coin → lever → result
- [ ] Prepare 2-3 different facial expressions for demo
- [ ] Have backup screenshots/video of working demo

## 🎯 GO WIN THAT HACKATHON! 🏆

**You've got this!** The system is production-ready, all endpoints verified, and the integration is solid. Show them what Women in Tech can build! 💪✨

---

*Last Updated: October 15, 2025*
*Status: READY FOR DEPLOYMENT* ✅
