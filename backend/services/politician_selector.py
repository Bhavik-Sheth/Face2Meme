"""
Stage 2: Politician/Meme Selector
Takes emotion from stage 1 and r        # Get all image files in the emotion subfolder
        image_extensions = [".png"]urns a matching politician meme path.
Supports outputting/displaying the selected meme image.
"""
import os
import random
import shutil
from pathlib import Path
from PIL import Image
from datetime import datetime


class PoliticianSelector:
    """Selects a politician meme based on detected emotion."""
    
    def __init__(self, memes_base_path: str = None):
        """Initialize the selector with the base path to memes folder."""
        if memes_base_path is None:
            # Default to backend/assets/memes
            current_dir = Path(__file__).parent.parent
            self.memes_base_path = current_dir / "assets" / "memes"
        else:
            self.memes_base_path = Path(memes_base_path)
        
        # Supported emotions (matching folder names)
        self.supported_emotions = [
            "happy", "sad", "angry", "neutral", 
            "surprise", "fear", "disgust"
        ]
        
        # Track recently used memes for each emotion to ensure variety
        self.recent_memes = {emotion: [] for emotion in self.supported_emotions}
    
    def select_meme(self, emotion: str) -> dict:
        """
        Select a random politician meme for the given emotion.
        
        Args:
            emotion (str): Detected emotion from stage 1 (e.g., "happy", "angry")
        
        Returns:
            dict: {
                "emotion": str,
                "meme_path": str (absolute path to meme image),
                "meme_filename": str,
                "success": bool,
                "message": str
            }
        """
        # Normalize emotion to lowercase
        emotion = emotion.lower().strip()
        
        # Validate emotion
        if emotion not in self.supported_emotions:
            return {
                "emotion": emotion,
                "meme_path": None,
                "meme_filename": None,
                "success": False,
                "message": f"Unsupported emotion: {emotion}. Supported: {self.supported_emotions}"
            }
        
        # Build path to emotion subfolder
        emotion_folder = self.memes_base_path / emotion
        
        # Check if folder exists
        if not emotion_folder.exists():
            return {
                "emotion": emotion,
                "meme_path": None,
                "meme_filename": None,
                "success": False,
                "message": f"Emotion folder not found: {emotion_folder}"
            }
        
        # Get all image files in the emotion folder
        image_extensions = [".png", ".jpg", ".jpeg", ".gif", ".webp"]
        meme_files = [
            f for f in os.listdir(emotion_folder)
            if os.path.isfile(emotion_folder / f) 
            and any(f.lower().endswith(ext) for ext in image_extensions)
        ]
        
        # Check if there are any memes available
        if not meme_files:
            return {
                "emotion": emotion,
                "meme_path": None,
                "meme_filename": None,
                "success": False,
                "message": f"No meme images found in {emotion_folder}"
            }
        
        # Select a meme with variety (avoid recently used ones)
        selected_meme = self._select_varied_meme(emotion, meme_files)
        meme_path = emotion_folder / selected_meme
        
        # Update recent memes tracking
        self._update_recent_memes(emotion, selected_meme)
        
        return {
            "emotion": emotion,
            "meme_path": str(meme_path),
            "meme_filename": selected_meme,
            "success": True,
            "message": "Meme selected successfully"
        }
    
    def get_available_emotions(self) -> list:
        """Return list of emotions that have memes available."""
        available = []
        for emotion in self.supported_emotions:
            emotion_folder = self.memes_base_path / emotion
            if emotion_folder.exists():
                # Check if folder has any image files
                image_extensions = [".png", ".jpg", ".jpeg", ".gif", ".webp"]
                meme_files = [
                    f for f in os.listdir(emotion_folder)
                    if os.path.isfile(emotion_folder / f) 
                    and any(f.lower().endswith(ext) for ext in image_extensions)
                ]
                if meme_files:
                    available.append(emotion)
        return available
    
    def _select_varied_meme(self, emotion: str, available_memes: list) -> str:
        """
        Select a meme with variety, avoiding recently used ones when possible.
        
        Args:
            emotion (str): The emotion category
            available_memes (list): List of available meme filenames
        
        Returns:
            str: Selected meme filename
        """
        recent_for_emotion = self.recent_memes.get(emotion, [])
        
        # If we have multiple memes available, try to avoid recent ones
        if len(available_memes) > 1:
            # Filter out recently used memes
            unused_memes = [meme for meme in available_memes if meme not in recent_for_emotion]
            
            # If we have unused memes, pick from them
            if unused_memes:
                return random.choice(unused_memes)
            
            # If all memes were recently used, clear the history and pick any
            self.recent_memes[emotion] = []
            return random.choice(available_memes)
        
        # If only one meme available, return it
        return available_memes[0]
    
    def _update_recent_memes(self, emotion: str, selected_meme: str, max_recent: int = 3):
        """
        Update the recent memes tracking for an emotion.
        
        Args:
            emotion (str): The emotion category
            selected_meme (str): The meme that was just selected
            max_recent (int): Maximum number of recent memes to remember
        """
        if emotion not in self.recent_memes:
            self.recent_memes[emotion] = []
        
        # Add the selected meme to recent list
        if selected_meme not in self.recent_memes[emotion]:
            self.recent_memes[emotion].append(selected_meme)
        
        # Keep only the most recent memes (FIFO)
        if len(self.recent_memes[emotion]) > max_recent:
            self.recent_memes[emotion] = self.recent_memes[emotion][-max_recent:]
    
    def _cleanup_old_memes(self, outputs_dir: Path, keep_count: int = 10):
        """
        Clean up old meme files, keeping only the most recent ones.
        
        Args:
            outputs_dir (Path): Directory containing output memes
            keep_count (int): Number of most recent files to keep
        """
        try:
            # Get all meme files in the outputs directory
            meme_files = [
                f for f in outputs_dir.glob("meme_*.*")
                if f.is_file()
            ]
            
            # Sort by modification time (newest first)
            meme_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            # Remove old files beyond keep_count
            for old_file in meme_files[keep_count:]:
                try:
                    old_file.unlink()
                except Exception:
                    pass  # Ignore errors when deleting individual files
                    
        except Exception:
            pass  # Ignore errors in cleanup - it's not critical
    
    def output_meme(self, meme_result: dict, output_path: str = None) -> dict:
        """
        Copy selected meme to output folder for display/serving.
        
        Args:
            meme_result (dict): Result from select_meme()
            output_path (str): Optional custom output path. 
                             If None, uses backend/outputs/final_meme.png
        
        Returns:
            dict: {
                "success": bool,
                "output_path": str,
                "original_path": str,
                "message": str
            }
        """
        if not meme_result.get('success', False):
            return {
                "success": False,
                "output_path": None,
                "original_path": None,
                "message": "Cannot output meme - selection failed"
            }
        
        source_path = Path(meme_result['meme_path'])
        
        # Determine output path
        if output_path is None:
            outputs_dir = Path(__file__).parent.parent / "outputs"
            outputs_dir.mkdir(exist_ok=True)
            
            # Generate unique filename with timestamp and emotion
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]  # Include milliseconds
            emotion = meme_result.get('emotion', 'unknown')
            extension = source_path.suffix
            output_path = outputs_dir / f"meme_{emotion}_{timestamp}{extension}"
            
            # Clean up old meme files (keep only the latest 10)
            self._cleanup_old_memes(outputs_dir)
        else:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            # Copy meme to output location
            shutil.copy2(source_path, output_path)
            
            return {
                "success": True,
                "output_path": str(output_path),
                "original_path": str(source_path),
                "message": f"Meme output to {output_path}"
            }
        except Exception as e:
            return {
                "success": False,
                "output_path": None,
                "original_path": str(source_path),
                "message": f"Failed to output meme: {str(e)}"
            }
    
    def display_meme(self, meme_result: dict) -> dict:
        """
        Display the selected meme image using PIL.
        
        Args:
            meme_result (dict): Result from select_meme()
        
        Returns:
            dict: {
                "success": bool,
                "message": str,
                "image_size": tuple (width, height)
            }
        """
        if not meme_result.get('success', False):
            return {
                "success": False,
                "message": "Cannot display meme - selection failed",
                "image_size": None
            }
        
        try:
            meme_path = Path(meme_result['meme_path'])
            img = Image.open(meme_path)
            
            # Display the image (opens in default image viewer)
            img.show()
            
            return {
                "success": True,
                "message": f"Displaying meme: {meme_result['meme_filename']}",
                "image_size": img.size
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Failed to display meme: {str(e)}",
                "image_size": None
            }


# Convenience functions for quick usage
def select_politician_meme(emotion: str) -> dict:
    """
    Quick function to select a meme for a given emotion.
    
    Args:
        emotion (str): Detected emotion from stage 1
    
    Returns:
        dict: Meme selection result
    """
    selector = PoliticianSelector()
    return selector.select_meme(emotion)


def select_and_output_meme(emotion: str, output_path: str = None) -> dict:
    """
    Select a meme and copy it to output folder in one step.
    
    Args:
        emotion (str): Detected emotion from stage 1
        output_path (str): Optional custom output path
    
    Returns:
        dict: Combined result with selection and output info
    """
    selector = PoliticianSelector()
    
    # Select meme
    selection_result = selector.select_meme(emotion)
    
    if not selection_result['success']:
        return selection_result
    
    # Output meme
    output_result = selector.output_meme(selection_result, output_path)
    
    # Combine results
    return {
        **selection_result,
        "output_path": output_result.get('output_path'),
        "output_success": output_result['success'],
        "output_message": output_result['message']
    }


def select_and_display_meme(emotion: str) -> dict:
    """
    Select a meme and display it in one step.
    
    Args:
        emotion (str): Detected emotion from stage 1
    
    Returns:
        dict: Combined result with selection and display info
    """
    selector = PoliticianSelector()
    
    # Select meme
    selection_result = selector.select_meme(emotion)
    
    if not selection_result['success']:
        return selection_result
    
    # Display meme
    display_result = selector.display_meme(selection_result)
    
    # Combine results
    return {
        **selection_result,
        "display_success": display_result['success'],
        "display_message": display_result['message'],
        "image_size": display_result.get('image_size')
    }
