"""
FastAPI app entry point for emotion-to-politician-meme pipeline.
Provides REST API endpoints for emotion detection and meme generation.
"""
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
import shutil
import tempfile
from typing import Optional

from services.emotion_detector import EmotionDetector, detect_emotion_from_image
from services.politician_selector import select_and_output_meme, PoliticianSelector

# Initialize FastAPI app
app = FastAPI(
    title="Face-to-Meme API",
    description="Emotion detection and politician meme generation API",
    version="1.0.0"
)

# Add CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for serving output memes
outputs_dir = Path(__file__).parent / "outputs"
outputs_dir.mkdir(exist_ok=True)
app.mount("/outputs", StaticFiles(directory=str(outputs_dir)), name="outputs")

# Initialize emotion detector (loaded once at startup)
emotion_detector = EmotionDetector()

# Initialize politician selector (single instance to maintain meme variety tracking)
politician_selector = PoliticianSelector()


# Helper function using global selector to maintain variety tracking
def select_and_output_meme_with_variety(emotion: str, output_path: str = None) -> dict:
    """
    Select a meme with variety tracking and copy it to output folder.
    
    Args:
        emotion (str): Detected emotion from stage 1
        output_path (str): Optional custom output path
    
    Returns:
        dict: Combined result with selection and output info
    """
    # Select meme using global selector (maintains variety)
    selection_result = politician_selector.select_meme(emotion)
    
    if not selection_result['success']:
        return selection_result
    
    # Output meme
    output_result = politician_selector.output_meme(selection_result, output_path)
    
    # Combine results
    return {
        **selection_result,
        "output_path": output_result.get('output_path'),
        "output_success": output_result['success'],
        "output_message": output_result['message']
    }


# Response models
class EmotionResponse(BaseModel):
    emotion: str
    confidence: float
    success: bool
    message: str
    model_used: str


class MemeResponse(BaseModel):
    emotion: str
    meme_filename: str
    meme_path: str
    output_path: str
    meme_url: str
    success: bool
    message: str


class PipelineResponse(BaseModel):
    emotion: str
    confidence: float
    meme_filename: str
    output_path: str
    meme_url: str
    success: bool
    message: str


@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "message": "Face-to-Meme API",
        "version": "1.0.0",
        "endpoints": {
            "POST /detect-emotion": "Upload image to detect emotion",
            "POST /get-meme": "Get meme for specific emotion",
            "POST /process": "Complete pipeline - upload image and get meme",
            "GET /emotions": "Get list of available emotions",
            "GET /meme": "Get the final generated meme image"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": emotion_detector.model_loaded,
        "device": str(emotion_detector.device)
    }


@app.get("/emotions")
async def list_emotions():
    """Get list of available emotions with memes"""
    emotions = politician_selector.get_available_emotions()
    return {
        "emotions": emotions,
        "count": len(emotions)
    }


@app.get("/meme-stats")
async def get_meme_stats():
    """Get current meme variety tracking statistics"""
    return {
        "recent_memes_tracking": politician_selector.recent_memes,
        "supported_emotions": politician_selector.supported_emotions,
        "message": "Shows recently used memes for each emotion to ensure variety"
    }


@app.post("/detect-emotion", response_model=EmotionResponse)
async def detect_emotion(file: UploadFile = File(...)):
    """
    Detect emotion from uploaded image.
    
    Args:
        file: Image file (PNG, JPG, etc.)
    
    Returns:
        EmotionResponse with detected emotion and confidence
    """
    # Validate file type
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Save uploaded file temporarily
    temp_file = None
    try:
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as temp_file:
            # Copy uploaded file content to temp file
            shutil.copyfileobj(file.file, temp_file)
            temp_path = temp_file.name
        
        # Detect emotion
        result = emotion_detector.detect_emotion(temp_path)
        
        return EmotionResponse(**result)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")
    
    finally:
        # Clean up temp file
        if temp_file:
            try:
                Path(temp_path).unlink()
            except:
                pass


@app.post("/get-meme")
async def get_meme(emotion: str):
    """
    Get politician meme for specific emotion.
    
    Args:
        emotion: Emotion string (happy, sad, angry, etc.)
    
    Returns:
        MemeResponse with meme information
    """
    try:
        result = select_and_output_meme_with_variety(emotion)
        
        if not result['success']:
            raise HTTPException(status_code=404, detail=result['message'])
        
        # Extract filename for URL
        output_filename = Path(result['output_path']).name
        
        return MemeResponse(
            emotion=emotion,
            meme_filename=result['meme_filename'],
            meme_path=result['meme_path'],
            output_path=result['output_path'],
            meme_url=f"/meme/{output_filename}",
            success=result['success'],
            message=result.get('output_message', result['message'])
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error selecting meme: {str(e)}")


@app.post("/api/process-image")
async def process_image_for_frontend(file: UploadFile = File(...)):
    """
    Process image and return meme directly (for frontend).
    Returns the meme image with emotion in X-Detected-Emotion header.
    
    Args:
        file: Image file with face
    
    Returns:
        FileResponse: Meme image with emotion header
    """
    # Validate file type (be lenient with content-type from fetch blob)
    if file.content_type and not file.content_type.startswith('image/') and file.content_type != 'application/octet-stream':
        raise HTTPException(status_code=400, detail=f"Invalid content type: {file.content_type}. File must be an image.")
    
    temp_file = None
    try:
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as temp_file:
            shutil.copyfileobj(file.file, temp_file)
            temp_path = temp_file.name
        
        # Stage 1: Detect emotion
        emotion_result = emotion_detector.detect_emotion(temp_path)
        
        if not emotion_result['success']:
            raise HTTPException(status_code=400, detail=emotion_result['message'])
        
        emotion = emotion_result['emotion']
        confidence = emotion_result['confidence']
        
        # Stage 2: Get matching meme
        meme_result = select_and_output_meme_with_variety(emotion)
        
        if not meme_result['success']:
            raise HTTPException(status_code=404, detail=meme_result['message'])
        
        # Return the meme image with emotion in header
        meme_path = Path(meme_result['output_path'])
        
        return FileResponse(
            path=str(meme_path),
            media_type="image/png",
            headers={
                "X-Detected-Emotion": emotion,
                "X-Confidence": str(confidence),
                "Access-Control-Expose-Headers": "X-Detected-Emotion, X-Confidence"
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline error: {str(e)}")
    
    finally:
        # Clean up temp file
        if temp_file:
            try:
                Path(temp_path).unlink()
            except:
                pass


@app.post("/process", response_model=PipelineResponse)
async def process_pipeline(file: UploadFile = File(...)):
    """
    Complete pipeline: Upload image → Detect emotion → Get matching meme.
    Returns JSON response with all details.
    
    Args:
        file: Image file with face
    
    Returns:
        PipelineResponse with emotion, meme info, and output path
    """
    # Validate file type
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    temp_file = None
    try:
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as temp_file:
            shutil.copyfileobj(file.file, temp_file)
            temp_path = temp_file.name
        
        # Stage 1: Detect emotion
        emotion_result = emotion_detector.detect_emotion(temp_path)
        
        if not emotion_result['success']:
            raise HTTPException(status_code=400, detail=emotion_result['message'])
        
        emotion = emotion_result['emotion']
        confidence = emotion_result['confidence']
        
        # Stage 2: Get matching meme
        meme_result = select_and_output_meme_with_variety(emotion)
        
        if not meme_result['success']:
            raise HTTPException(status_code=404, detail=meme_result['message'])
        
        # Extract filename for URL
        output_filename = Path(meme_result['output_path']).name
        
        return PipelineResponse(
            emotion=emotion,
            confidence=confidence,
            meme_filename=meme_result['meme_filename'],
            output_path=meme_result['output_path'],
            meme_url=f"/meme/{output_filename}",
            success=True,
            message=f"Detected {emotion} with {confidence:.2%} confidence"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline error: {str(e)}")
    
    finally:
        # Clean up temp file
        if temp_file:
            try:
                Path(temp_path).unlink()
            except:
                pass


@app.get("/meme/latest")
async def get_latest_meme():
    """
    Get the most recently generated meme image.
    
    Returns:
        Image file (latest generated meme)
    """
    outputs_dir = Path(__file__).parent / "outputs"
    
    # Find the most recent meme file
    meme_files = list(outputs_dir.glob("meme_*.*"))
    
    if not meme_files:
        raise HTTPException(status_code=404, detail="No meme generated yet. Process an image first.")
    
    # Get the most recent file
    latest_meme = max(meme_files, key=lambda x: x.stat().st_mtime)
    
    return FileResponse(
        path=latest_meme,
        media_type="image/png",
        filename=latest_meme.name
    )


@app.get("/meme/{filename}")
async def get_meme_by_filename(filename: str):
    """
    Get a specific meme by filename.
    
    Args:
        filename: The meme filename to retrieve
    
    Returns:
        Image file
    """
    outputs_dir = Path(__file__).parent / "outputs"
    meme_path = outputs_dir / filename
    
    if not meme_path.exists():
        raise HTTPException(status_code=404, detail=f"Meme file '{filename}' not found.")
    
    return FileResponse(
        path=meme_path,
        media_type="image/png",
        filename=filename
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
