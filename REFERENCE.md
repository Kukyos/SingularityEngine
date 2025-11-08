# 🌌 SingularityEngine - Quick Reference Card

## Instant Start (3 Steps)

```bash
# 1. Install Taichi
python -m pip install taichi

# 2. Run simulation  
python main.py

# 3. Have fun!
```

## Essential Controls

| Key/Mouse | Action |
|-----------|--------|
| **Space** | Pause/Resume |
| **Left Click** | Spawn stars at cursor |
| **Right Drag** | Rotate camera |
| **L** | Toggle lensing |
| **R** | Record video |
| **+/-** | Change BH mass |
| **ESC** | Quit |

## Quick Commands

```bash
# Low-end PC (fast)
python main.py --preset LOW --particles 5000

# Default (balanced)
python main.py

# High-end GPU (beautiful)
python main.py --preset HIGH --particles 100000

# Disk mode (particles interact)
python main.py --mode disk --particles 15000

# Check system
python check_setup.py
```

## Make a Video

1. Press **R** to start recording
2. Wait 10-30 seconds
3. Press **R** to stop
4. Run: 
```bash
ffmpeg -framerate 60 -i output/frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 output/video.mp4
```

## Documentation

- **README.md** - Full documentation
- **QUICKSTART.md** - Installation guide
- **EXAMPLES.md** - Usage examples
- **DEVELOPER.md** - Extend the project
- **PROJECT_SUMMARY.md** - Project overview

## Troubleshooting

**Low FPS?** → Use `--preset LOW` or reduce `--particles`  
**No GPU?** → Works on CPU (slower)  
**Missing Taichi?** → `pip install taichi`  
**Black screen?** → Check console for errors  

## What You're Seeing

- **Blue particles** = Fast moving (blueshifted)
- **Red particles** = Slow moving (redshifted)
- **Bright ring** = Photon sphere (light orbit)
- **Black center** = Event horizon (no escape!)
- **Warped space** = Gravitational lensing

## Physics Settings (config.json)

```json
"physics": {
  "G": 100.0,        // Gravity strength
  "dt": 0.001,       // Time step (smaller = more stable)
  "softening": 0.1   // Prevents singularities
}
```

## Performance Targets (RTX 4060)

- **10k particles**: 60+ FPS
- **50k particles**: 30-60 FPS  
- **100k particles**: 20-40 FPS
- **200k particles**: 10-20 FPS

---

**Enjoy destroying the universe!** 🕳️✨

*For full documentation, see README.md*
