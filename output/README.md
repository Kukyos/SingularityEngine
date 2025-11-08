# SingularityEngine Output Directory

This directory contains exported frames and videos from the simulation.

## Structure

- `frames/` - Exported PNG frame sequences
- `videos/` - Encoded MP4 videos (create this manually or via ffmpeg)

## Usage

1. Press **R** during simulation to start recording frames
2. Press **R** again to stop recording
3. Frames are saved as `frames/frame_0000.png`, `frame_0001.png`, etc.
4. Use ffmpeg to encode:

```bash
ffmpeg -framerate 60 -i frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 blackhole.mp4
```

## Notes

- PNG files can be large (1-5 MB each at 1080p)
- A 10-second clip at 60fps = 600 frames ≈ 600-3000 MB
- Ensure sufficient disk space before long recordings
- Use `utils/io.py` to clear frames between recordings
