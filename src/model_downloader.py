"""
Model downloader for Vosk speech recognition models
Downloads and extracts English and Indonesian models
"""

import os
import sys
import requests
import zipfile
from pathlib import Path
from tqdm import tqdm
from config import VOSK_MODELS, MODELS_DIR


def download_file(url: str, destination: Path) -> bool:
    """
    Download a file with progress bar
    
    Args:
        url: URL to download from
        destination: Path to save the file
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        
        destination.parent.mkdir(parents=True, exist_ok=True)
        
        with open(destination, 'wb') as f:
            with tqdm(total=total_size, unit='iB', unit_scale=True, desc=destination.name) as pbar:
                for chunk in response.iter_content(chunk_size=8192):
                    size = f.write(chunk)
                    pbar.update(size)
        
        return True
    except Exception as e:
        print(f"Error downloading {url}: {e}")
        return False


def extract_zip(zip_path: Path, extract_to: Path) -> bool:
    """
    Extract a zip file
    
    Args:
        zip_path: Path to zip file
        extract_to: Directory to extract to
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        print(f"Extracting {zip_path.name}...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        print(f"✓ Extracted to {extract_to}")
        return True
    except Exception as e:
        print(f"Error extracting {zip_path}: {e}")
        return False


def check_model_exists(model_path: Path) -> bool:
    """
    Check if a model directory exists and contains required files
    
    Args:
        model_path: Path to model directory
        
    Returns:
        bool: True if model exists, False otherwise
    """
    if not model_path.exists():
        return False
    
    # Check for essential Vosk model files
    required_files = ["am/final.mdl", "graph/HCLG.fst"]
    return all((model_path / f).exists() for f in required_files)


def download_model(language: str) -> bool:
    """
    Download a specific language model
    
    Args:
        language: Language code ('en' or 'id')
        
    Returns:
        bool: True if successful, False otherwise
    """
    if language not in VOSK_MODELS:
        print(f"Error: Unsupported language '{language}'")
        return False
    
    model_info = VOSK_MODELS[language]
    model_path = model_info["path"]
    
    # Check if model already exists
    if check_model_exists(model_path):
        print(f"✓ Model for {language.upper()} already exists at {model_path}")
        return True
    
    print(f"\nDownloading {language.upper()} model ({model_info['size_mb']}MB)...")
    print(f"URL: {model_info['url']}")
    
    # Download zip file
    zip_path = MODELS_DIR / f"{model_info['name']}.zip"
    if not download_file(model_info['url'], zip_path):
        return False
    
    # Extract zip file
    if not extract_zip(zip_path, MODELS_DIR):
        return False
    
    # Clean up zip file
    zip_path.unlink()
    print(f"✓ Cleaned up {zip_path.name}")
    
    # Verify extraction
    if check_model_exists(model_path):
        print(f"✓ Model for {language.upper()} ready at {model_path}")
        return True
    else:
        print(f"Error: Model extraction incomplete")
        return False


def download_all_models() -> bool:
    """
    Download all supported language models
    
    Returns:
        bool: True if all downloads successful, False otherwise
    """
    print("=" * 60)
    print("Vosk Model Downloader for Speech-to-Text System")
    print("=" * 60)
    
    success = True
    for lang in VOSK_MODELS.keys():
        if not download_model(lang):
            success = False
    
    print("\n" + "=" * 60)
    if success:
        print("✓ All models downloaded successfully!")
        print(f"Models location: {MODELS_DIR}")
    else:
        print("✗ Some models failed to download")
    print("=" * 60)
    
    return success


if __name__ == "__main__":
    # Install tqdm if not available
    try:
        import tqdm
    except ImportError:
        print("Installing tqdm for progress bars...")
        os.system(f"{sys.executable} -m pip install tqdm")
        import tqdm
    
    download_all_models()
