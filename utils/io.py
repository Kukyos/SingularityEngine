"""
I/O utilities for frame export and video encoding.
PNG sequence export and ffmpeg integration.
"""
import os
import subprocess
import numpy as np
from pathlib import Path


class FrameExporter:
    """
    Export frames as PNG sequence and provide ffmpeg encoding helpers.
    """
    
    def __init__(self, config):
        """
        Initialize frame exporter.
        
        Args:
            config: Output configuration dict
        """
        self.config = config
        self.frames_dir = config.get('frames_dir', 'output/frames')
        self.frame_format = config.get('frame_format', 'png')
        self.frame_count = 0
        self.recording = False
        
        # Create output directory if it doesn't exist
        Path(self.frames_dir).mkdir(parents=True, exist_ok=True)
    
    def start_recording(self):
        """Start recording frames."""
        self.recording = True
        self.frame_count = 0
        print(f"Started recording to {self.frames_dir}")
    
    def stop_recording(self):
        """Stop recording frames."""
        self.recording = False
        print(f"Stopped recording. Saved {self.frame_count} frames.")
        print(f"\nTo encode video, run:")
        print(f"  {self.config.get('ffmpeg_command', 'ffmpeg ...')}")
    
    def is_recording(self):
        """Check if currently recording."""
        return self.recording
    
    def save_frame(self, image_array):
        """
        Save a single frame to disk.
        
        Args:
            image_array: Numpy array [height, width, 3] in range [0, 1]
        """
        if not self.recording:
            return
        
        # Convert to 8-bit
        img_8bit = (np.clip(image_array, 0, 1) * 255).astype(np.uint8)
        
        # Save using PIL or imageio
        filename = os.path.join(self.frames_dir, f"frame_{self.frame_count:04d}.{self.frame_format}")
        
        try:
            # Try using PIL (faster)
            from PIL import Image
            img = Image.fromarray(img_8bit)
            img.save(filename)
        except ImportError:
            # Fallback to imageio
            try:
                import imageio
                imageio.imwrite(filename, img_8bit)
            except ImportError:
                # Fallback to matplotlib
                import matplotlib.pyplot as plt
                plt.imsave(filename, img_8bit)
        
        self.frame_count += 1
    
    def clear_frames(self):
        """Delete all existing frames in output directory."""
        import glob
        pattern = os.path.join(self.frames_dir, f"frame_*.{self.frame_format}")
        for file in glob.glob(pattern):
            try:
                os.remove(file)
            except Exception as e:
                print(f"Warning: Could not delete {file}: {e}")
        print(f"Cleared frames from {self.frames_dir}")
    
    def encode_video(self, output_path="output/blackhole.mp4", framerate=60, crf=18):
        """
        Encode frames to video using ffmpeg.
        
        Args:
            output_path: Output video file path
            framerate: Video framerate
            crf: Constant rate factor (18=high quality, 23=default, 28=low quality)
        
        Returns:
            True if successful, False otherwise
        """
        if self.frame_count == 0:
            print("No frames to encode!")
            return False
        
        # Construct ffmpeg command
        input_pattern = os.path.join(self.frames_dir, f"frame_%04d.{self.frame_format}")
        cmd = [
            "ffmpeg",
            "-y",  # Overwrite output
            "-framerate", str(framerate),
            "-i", input_pattern,
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-crf", str(crf),
            output_path
        ]
        
        print(f"Encoding video with command:")
        print(f"  {' '.join(cmd)}")
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"Video saved to {output_path}")
                return True
            else:
                print(f"ffmpeg error: {result.stderr}")
                return False
        except FileNotFoundError:
            print("Error: ffmpeg not found. Please install ffmpeg and add it to PATH.")
            print("Download from: https://ffmpeg.org/download.html")
            return False
        except Exception as e:
            print(f"Error encoding video: {e}")
            return False
    
    def get_stats(self):
        """Get recording statistics."""
        return {
            'recording': self.recording,
            'frame_count': self.frame_count,
            'output_dir': self.frames_dir
        }


def ensure_output_directories():
    """Create output directories if they don't exist."""
    dirs = [
        'output',
        'output/frames',
        'output/videos'
    ]
    for d in dirs:
        Path(d).mkdir(parents=True, exist_ok=True)


def save_screenshot(image_array, filename="screenshot.png"):
    """
    Save a single screenshot.
    
    Args:
        image_array: Numpy array [height, width, 3] in range [0, 1]
        filename: Output filename
    """
    img_8bit = (np.clip(image_array, 0, 1) * 255).astype(np.uint8)
    
    try:
        from PIL import Image
        img = Image.fromarray(img_8bit)
        img.save(filename)
        print(f"Screenshot saved to {filename}")
    except ImportError:
        try:
            import imageio
            imageio.imwrite(filename, img_8bit)
            print(f"Screenshot saved to {filename}")
        except ImportError:
            print("Error: No image library available (PIL or imageio)")
