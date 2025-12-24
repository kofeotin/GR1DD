import os
import subprocess
from PIL import Image
import imageio_ffmpeg

def compress_image(file_stream, output_path, max_width=1920, quality=85):
    """
    Compresses and resizes an image.
    :param file_stream: Input file stream (e.g. from request.files['file'])
    :param output_path: Path to save the compressed image
    :param max_width: Maximum width of the image
    :param quality: JPEG quality (1-100)
    """
    try:
        img = Image.open(file_stream)
        
        # Convert to RGB if necessary (e.g. for PNGs with transparency if saving as JPEG)
        # However, to preserve transparency for PNGs, we should check format.
        # For simplicity in this 'clone', let's convert to RGB and save as optimized JPEG/PNG
        # or stick to original format but optimized.
        
        # Let's standardize on keeping the format but optimizing.
        # Actually, for "compression", converting to JPEG is usually best for photos.
        # Let's try to preserve format if possible, but force JPEG for non-transparent images to save space.
        
        if img.mode in ('RGBA', 'P') and 'transparency' in img.info:
            # Has transparency, keep as PNG or similar
            format = 'PNG'
        else:
            img = img.convert('RGB')
            format = 'JPEG'
            
        # Resize if too big
        if img.width > max_width:
            ratio = max_width / img.width
            new_height = int(img.height * ratio)
            img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
            
        img.save(output_path, format=format, optimize=True, quality=quality)
        return True
    except Exception as e:
        print(f"Error compressing image: {e}")
        return False

def compress_video(input_path, output_path):
    """
    Compresses a video using FFMPEG via imageio-ffmpeg.
    Note: input_path must be a file path on disk, not a stream, for ffmpeg to read easily.
    We might need to save the temp file first.
    """
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    
    # Simple compression command: H.264, CRF 28 (good compression), preset fast
    # We remove audio for 'Pinterest' style sometimes, but users usually want audio. Let's keep it.
    # AAC audio.
    
    cmd = [
        ffmpeg_exe,
        '-y', # Overwrite output
        '-i', input_path,
        '-vcodec', 'libx264',
        '-crf', '28',
        '-preset', 'fast',
        '-acodec', 'aac',
        '-b:a', '128k',
        '-movflags', '+faststart', # Good for web streaming
        output_path
    ]
    
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error compressing video: {e.stderr.decode()}")
        return False
