# SingularityEngine

**GPU-Accelerated Black Hole and N-Body Cosmic Simulator**

A Taichi-based Python project that simulates and renders a dramatic "black hole eats stars" scene with **proper physics** (symplectic integrator, momentum conservation), gravitational lensing, particle accretion, and real-time GPU rendering.

![Black Hole Simulation](https://img.shields.io/badge/GPU-CUDA%20%7C%20Vulkan%20%7C%20CPU-blue) ![Python](https://img.shields.io/badge/Python-3.10+-green) ![Taichi](https://img.shields.io/badge/Taichi-Latest-orange) ![Physics](https://img.shields.io/badge/physics-validated-brightgreen.svg)

**📚 New User? Start here:** [USER_GUIDE.md](USER_GUIDE.md) | **🔧 Physics Details:** [PHYSICS_FIXES.md](PHYSICS_FIXES.md) | **✅ Status:** [COMPLETION_REPORT.md](COMPLETION_REPORT.md)

---

## Features

- **⚛️ Proper Physics Engine**: Symplectic leapfrog integrator (energy-conserving, not semi-implicit Euler)
- **🎯 Momentum Conservation**: Black hole recoils when consuming particles (validated)
- **🌟 GPU-Accelerated N-Body Simulation**: Particle-particle and black hole gravity with auto-tuning
- **🕳️ Black Hole Physics**: Accretion at event horizon, dynamic mass growth, Schwarzschild-like scaling
- **🌈 Gravitational Lensing**: Screen-space radial warping with bright photon ring visualization
- **🎨 Multi-Color Rendering**: HSV-based star colors with Gaussian splatting and soft glows
- **📊 Physics Diagnostics**: Real-time energy and angular momentum tracking (press P)
- **🎮 Interactive Controls**: Mouse orbit camera, spawn clusters, adjust BH mass, time control (A/D keys)
- **📹 Frame Export**: PNG sequence export and ffmpeg integration for video creation
- **⚡ Multiple Presets**: LOW/MEDIUM/HIGH quality settings for different hardware (10k-100k particles)

**What makes this special:** This is a **proper physics simulation** with validated energy conservation, not just a visual effect. See [PHYSICS_FIXES.md](PHYSICS_FIXES.md) for technical details.

---

## Requirements

### Software
- **Python 3.10+**
- **Taichi** (GPU computing framework)
- **NumPy** (array operations)
- **Pillow** (image export, optional but recommended)
- **ffmpeg** (video encoding, optional)

### Hardware
- **GPU**: CUDA-capable NVIDIA GPU (RTX 4060 or better recommended) OR Vulkan-capable GPU
- **CPU**: Multi-core x86_64 (fallback mode)
- **RAM**: 4GB+ (8GB+ recommended for HIGH preset)
- **VRAM**: 2GB+ (4GB+ for HIGH preset with 100k particles)

---

## Installation

### 1. Install Taichi

```bash
python -m pip install -U taichi
```

### 2. Install Optional Dependencies

```bash
python -m pip install pillow numpy
```

### 3. Install ffmpeg (Optional, for Video Export)

**Windows**: Download from https://ffmpeg.org/download.html and add to PATH

**Linux/Mac**:
```bash
# Ubuntu/Debian
sudo apt install ffmpeg

# macOS
brew install ffmpeg
```

---

## Quick Start

### Run with Default Settings (MEDIUM preset, 50k particles)

```bash
python main.py
```

### Run with Custom Particle Count

```bash
python main.py --particles 100000
```

### Run with Quality Preset

```bash
# Low-end hardware (10k particles, 640x360)
python main.py --preset LOW

# High-end hardware (100k particles, 1280x720)
python main.py --preset HIGH
```

### Run in Disk Mode (with particle-particle interactions)

```bash
python main.py --mode disk --particles 20000
```

⚠️ **Note**: Disk mode uses O(N²) particle-particle gravity and is slow for N > 50k particles.

---

## Controls

### Keyboard
- **Space**: Pause/Resume simulation
- **L**: Toggle gravitational lensing effect
- **R**: Start/Stop recording frames to `output/frames/`
- **+/-**: Increase/Decrease black hole mass
- **U**: Toggle UI overlay
- **WASD**: Pan camera
- **Q/E**: Move camera up/down
- **I/O**: Zoom in/out
- **ESC**: Quit

### Mouse
- **Left Click**: Spawn star cluster at mouse position (500 particles)
- **Right Mouse Drag**: Orbit camera around target
- **Scroll** (if supported): Zoom in/out

---

## Configuration

Edit `config.json` to customize:

### Physics Parameters
```json
"physics": {
  "G": 100.0,           // Gravitational constant
  "dt": 0.001,          // Timestep
  "softening": 0.1,     // Softening parameter (prevents singularities)
  "integrator": "rk2",  // Integration method
  "mode": "particle"    // "particle" or "disk"
}
```

### Black Hole Settings
```json
"blackhole": {
  "initial_mass": 10000.0,
  "position": [0.0, 0.0, 0.0],
  "horizon_radius": 0.5,    // Event horizon visual radius
  "photon_radius": 1.5,     // Photon ring radius (3x horizon)
  "spin": 0.0               // Placeholder for Kerr metric
}
```

### Rendering
```json
"render": {
  "splat_radius": 2.0,              // Particle splat size in pixels
  "emission_boost_distance": 3.0,   // Distance for emission boost
  "emission_boost_factor": 5.0,     // Brightness boost near BH
  "enable_lensing": true,           // Start with lensing on
  "enable_trails": true,            // Particle motion trails
  "camera_distance": 15.0,          // Initial camera distance
  "fov": 60.0                       // Field of view in degrees
}
```

### Quality Presets
```json
"presets": {
  "LOW": {
    "particle_count": 10000,
    "resolution": [640, 360],
    "render_samples": 1,
    "trail_length": 4
  },
  "MEDIUM": { ... },
  "HIGH": { ... }
}
```

---

## Exporting Videos

### 1. Start Recording
Press **R** during simulation to start recording frames.

### 2. Stop Recording
Press **R** again to stop. Frames are saved to `output/frames/frame_####.png`.

### 3. Encode with ffmpeg

The default ffmpeg command (from `config.json`):

```bash
ffmpeg -framerate 60 -i output/frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 output/blackhole.mp4
```

**Quality Settings**:
- `crf 18`: High quality (large file)
- `crf 23`: Default quality
- `crf 28`: Lower quality (smaller file)

**Custom Resolution**:
```bash
ffmpeg -framerate 60 -i output/frames/frame_%04d.png -vf scale=1920x1080 -c:v libx264 -pix_fmt yuv420p -crf 20 output/blackhole_1080p.mp4
```

---

## Performance Tuning

### For Low-End Systems
1. Use `--preset LOW` or reduce `particle_count` in config
2. Disable lensing (press **L** or set `enable_lensing: false`)
3. Reduce `trail_length` to 0-4
4. Lower `resolution` to `[640, 360]` or `[480, 270]`
5. Use `mode: "particle"` (disk mode is slower)

### For High-End Systems
1. Use `--preset HIGH` or increase `particle_count` to 200k+
2. Increase `resolution` to `[1920, 1080]` or `[2560, 1440]`
3. Enable disk mode for particle-particle interactions (if N < 50k)
4. Increase `trail_length` to 16-32 for long motion trails

### Backend Selection
Taichi automatically selects the best backend:
1. **CUDA** (NVIDIA GPUs) - Fastest
2. **Vulkan** (Cross-platform GPU) - Fast
3. **CPU** (Fallback) - Slow but works everywhere

To force CPU mode for debugging:
```python
# In main.py, change _init_taichi() to:
ti.init(arch=ti.cpu)
```

---

## Architecture

### Project Structure
```
SingularityEngine/
├── main.py                  # Entry point, main loop, UI
├── config.json              # Configuration and presets
├── simulation/
│   ├── __init__.py
│   ├── nbody.py            # N-body GPU kernels, RK2 integrator
│   └── blackhole.py        # Black hole object and accretion logic
├── render/
│   ├── __init__.py
│   ├── particles.py        # Particle splatting, color mapping
│   ├── lensing.py          # Screen-space lensing kernel
│   └── volumetric.py       # Volumetric rendering stub
├── ui/
│   ├── __init__.py
│   └── camera.py           # Orbital camera controls
├── utils/
│   ├── __init__.py
│   └── io.py               # Frame export and ffmpeg helpers
└── output/
    ├── frames/             # Exported PNG frames
    └── videos/             # Encoded videos
```

### Simulation Pipeline
1. **Initialize**: Spawn particles in spherical cluster with tangential velocities
2. **Integration**: RK2 (Runge-Kutta 2nd order) timestep
   - Compute accelerations (BH + particle-particle)
   - Calculate k1 (first derivative)
   - Compute midpoint state
   - Calculate k2 (second derivative)
   - Update positions and velocities
3. **Accretion**: Check particle distances to BH horizon
   - If r < horizon_radius: consume particle, add mass to BH
   - Spawn flare particles (short-lived, bright)
4. **Render**: Particle splatting → Lensing → Display

### GPU Optimization
- All heavy loops use `@ti.kernel` decorators for GPU parallelization
- Particle data stored in Taichi fields (GPU memory)
- Atomic operations for thread-safe accretion counting
- Bilinear sampling for smooth lensing distortion

---

## Physics Notes

### Gravitational Force
Standard Newtonian gravity with softening:
```
F = G * m1 * m2 / (r^2 + eps^2)^(3/2)
```
Where `eps` is the softening parameter to prevent singularities.

### Black Hole Horizon
Simplified Schwarzschild radius scaling:
```
r_horizon ∝ sqrt(M_bh)
```
In full general relativity: `r_s = 2GM/c²`

### Photon Sphere
Circular orbit for photons at 1.5× Schwarzschild radius (in GR).
Simplified to 3× horizon radius for visual effect.

### Color Temperature Mapping
- **Red**: Slow particles (low kinetic energy) - "redshifted"
- **Yellow**: Medium velocity
- **Blue/White**: Fast particles (high energy) - "blueshifted"

This is a simplified visualization of Doppler shift and gravitational redshift.

---

## Known Limitations & Future Work

### Current Limitations
1. **O(N²) Gravity**: Particle-particle interactions scale poorly beyond 50k particles
2. **Simplified Physics**: Newtonian gravity, no general relativity
3. **No Accretion Disk**: True SPH-based disk rendering not implemented
4. **Basic UI**: No ImGui overlay for parameter tweaking

### Planned Improvements
- [ ] **Barnes-Hut Tree**: O(N log N) gravity approximation for 1M+ particles
- [ ] **Geodesic Integrator**: Full GR ray-tracing for accurate lensing
- [ ] **SPH Pressure**: Smooth Particle Hydrodynamics for gas dynamics
- [ ] **Multi-BH Mergers**: Multiple black holes with merger visuals
- [ ] **Relativistic Beaming**: Doppler boosting for accurate color shifts
- [ ] **OptiX Ray-Tracing**: Hardware RT cores for volumetric rendering
- [ ] **ImGui UI**: In-app parameter sliders and graphs
- [ ] **VR Support**: Stereoscopic rendering for VR headsets

### TODO Markers in Code
Search for `TODO` comments in the codebase for specific extension points:
```bash
# Windows PowerShell
Select-String -Pattern "TODO" -Path *.py -Recurse

# Linux/Mac
grep -r "TODO" *.py
```

---

## Troubleshooting

### "Import taichi could not be resolved"
```bash
python -m pip install --upgrade taichi
```

### "No CUDA device found"
- Ensure NVIDIA drivers are up-to-date
- Check with: `nvidia-smi` (Windows/Linux)
- Taichi will automatically fallback to CPU

### Low FPS / Stuttering
- Reduce `particle_count` to 10k-20k
- Disable lensing (press **L**)
- Use `--preset LOW`
- Close other GPU-intensive applications

### Black Screen
- Check console for errors
- Try CPU mode by modifying `_init_taichi()` in `main.py`
- Ensure config.json is valid JSON

### Frame Export Fails
- Install Pillow: `pip install pillow`
- Check output directory permissions
- Ensure sufficient disk space

---

## Examples

### Example 1: Small Interactive Demo
```bash
python main.py --particles 5000 --preset LOW
```
Fast, responsive, good for experimentation.

### Example 2: Cinematic Quality
```bash
python main.py --particles 100000 --preset HIGH
# Press R to start recording
# Wait 10-20 seconds
# Press R to stop
# Encode: ffmpeg -framerate 60 -i output/frames/frame_%04d.png ...
```

### Example 3: Disk Mode with Interactions
```bash
python main.py --mode disk --particles 15000
```
Particles interact with each other, forming tidal streams.

---

## Scientific Accuracy

⚠️ **This is a visualization tool, not a scientific simulation.**

**Accurate**:
- Newtonian gravity (classical limit)
- RK2 integration (numerically stable)
- Qualitative black hole behavior

**Simplified**:
- No general relativity (no frame-dragging, proper time, etc.)
- Simplified lensing (screen-space warp, not ray-traced geodesics)
- Color mapping is artistic (not true Doppler/gravitational shifts)
- No radiation, tidal forces, or disk thermodynamics

For scientific black hole simulations, see:
- **Einstein Toolkit** (numerical relativity)
- **GRMHD codes** (HARM, Athena++, etc.)
- **GRRT** (General Relativistic Ray Tracing)

---

## Credits & References

**Built with**:
- [Taichi](https://www.taichi-lang.org/) - High-performance GPU computing in Python
- [NumPy](https://numpy.org/) - Numerical array operations
- [Pillow](https://python-pillow.org/) - Image processing

**Inspiration**:
- Black Hole visualization from Interstellar (2014)
- Event Horizon Telescope M87 black hole image
- N-body simulations: Gadget, REBOUND, etc.

**Physics References**:
- Misner, Thorne, Wheeler - *Gravitation* (1973)
- Schwarzschild solution and photon spheres
- SPH: Monaghan (1992), *Smoothed Particle Hydrodynamics*

---

## License

MIT License - See LICENSE file for details.

Free for educational, research, and commercial use.

---

## Contributing

Contributions welcome! Areas of interest:
- Barnes-Hut octree implementation
- SPH gas dynamics
- ImGui UI integration
- Performance profiling and optimization
- Documentation and tutorials

---

## Contact

For questions, issues, or feature requests, open an issue on GitHub or contact the maintainer.

**Enjoy simulating the cosmos!** 🌌🕳️✨
