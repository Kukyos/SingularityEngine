# QUICKSTART GUIDE

Get SingularityEngine running in 5 minutes!

## Step 1: Install Python

Download and install **Python 3.10 or newer** from [python.org](https://www.python.org/downloads/)

Verify installation:
```bash
python --version
```

## Step 2: Install Taichi

Open a terminal/command prompt and run:

```bash
python -m pip install -U taichi
```

This will install Taichi and its dependencies (numpy, etc.).

## Step 3: Install Optional Dependencies

For better image export:
```bash
python -m pip install pillow
```

For video encoding (optional):
- **Windows**: Download ffmpeg from https://ffmpeg.org/download.html
- **Linux**: `sudo apt install ffmpeg`
- **macOS**: `brew install ffmpeg`

## Step 4: Run the Simulation

Navigate to the SingularityEngine directory and run:

```bash
python main.py
```

Or use the quick start script:

**Windows PowerShell**:
```powershell
.\run.ps1
```

**Linux/Mac**:
```bash
chmod +x run.sh
./run.sh
```

## Step 5: Experiment!

Once the window opens:

1. **Watch** stars orbit and get consumed by the black hole
2. **Left-click** anywhere to spawn more stars
3. **Right-drag** to orbit the camera
4. Press **Space** to pause
5. Press **L** to toggle the gravitational lensing effect
6. Press **R** to start recording a video

## Troubleshooting

### "Import taichi could not be resolved"
```bash
python -m pip install --upgrade taichi
```

### Black screen or crashes
Try the LOW preset:
```bash
python main.py --preset LOW
```

### Too slow / low FPS
Reduce particle count:
```bash
python main.py --particles 5000
```

### GPU not detected
Taichi will automatically fall back to CPU mode. Check:
```bash
python -c "import taichi as ti; ti.init(arch=ti.cuda); print('CUDA available')"
```

## Next Steps

- Read `README.md` for full documentation
- Edit `config.json` to customize physics and rendering
- Try `--mode disk` for particle interactions
- Record a video and share your cosmic destruction!

**Have fun destroying the universe! 🌌**
