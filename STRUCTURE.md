# SingularityEngine - Project Structure

```
SingularityEngine/
│
├── 📄 main.py                      # ⭐ START HERE - Main application entry
├── 📄 check_setup.py               # Verify system requirements
├── 📄 config.json                  # ⚙️ Configuration and presets
├── 📄 requirements.txt             # Python dependencies
│
├── 📁 simulation/                  # Physics simulation
│   ├── __init__.py
│   ├── blackhole.py               # Black hole object and accretion
│   └── nbody.py                   # GPU N-body gravity kernels
│
├── 📁 render/                      # Rendering pipeline
│   ├── __init__.py
│   ├── particles.py               # Particle splatting and colors
│   ├── lensing.py                 # Gravitational lensing effect
│   └── volumetric.py              # Volumetric rendering (stub)
│
├── 📁 ui/                          # User interface
│   ├── __init__.py
│   └── camera.py                  # Camera controls
│
├── 📁 utils/                       # Utilities
│   ├── __init__.py
│   └── io.py                      # Frame export and video encoding
│
├── 📁 output/                      # Export directory
│   ├── frames/                    # PNG frame sequences
│   │   └── .gitkeep
│   ├── videos/                    # Encoded videos
│   │   └── .gitkeep
│   └── README.md
│
├── 📁 Documentation/               # All documentation
│   ├── 📖 README.md               # 📚 Main documentation (read first!)
│   ├── 📖 QUICKSTART.md           # 🚀 5-minute setup guide
│   ├── 📖 REFERENCE.md            # 📋 Quick reference card
│   ├── 📖 EXAMPLES.md             # 💡 10 usage examples
│   ├── 📖 DEVELOPER.md            # 🔧 Extension guide
│   └── 📖 PROJECT_SUMMARY.md      # 📊 Complete project overview
│
├── 🚀 Quick Start Scripts/
│   ├── run.ps1                    # Windows PowerShell launcher
│   └── run.sh                     # Linux/Mac bash launcher
│
├── 📄 LICENSE                      # MIT license
├── 📄 .gitignore                   # Git exclusions
└── 📄 __init__.py                  # Package initialization

```

## File Descriptions

### Core Application
- **main.py** (300 lines)
  - Application entry point
  - Event loop and user input handling
  - Simulation orchestration
  - Taichi GUI integration

### Simulation Layer
- **simulation/blackhole.py** (110 lines)
  - Black hole dataclass and state management
  - Event horizon and accretion logic
  - Mass growth and radius scaling
  - Statistics tracking

- **simulation/nbody.py** (340 lines)
  - GPU-accelerated N-body gravity
  - RK2 integration (Runge-Kutta 2nd order)
  - Particle spawning and management
  - Flare particle system

### Rendering Layer
- **render/particles.py** (230 lines)
  - Gaussian particle splatting
  - Velocity-based color temperature
  - Emission boost near black hole
  - Projection and screen mapping

- **render/lensing.py** (180 lines)
  - Screen-space radial warping
  - Bilinear texture sampling
  - Photon ring visualization
  - Smooth distortion field

- **render/volumetric.py** (60 lines)
  - Stub for future SPH volume rendering
  - Architecture for ray-marching
  - TODO markers for extension

### UI Layer
- **ui/camera.py** (280 lines)
  - Orbital camera system
  - Mouse and keyboard controls
  - View and projection matrices
  - Ray-casting for mouse picking

### Utilities
- **utils/io.py** (180 lines)
  - PNG frame export
  - ffmpeg video encoding
  - Directory management
  - Recording state tracking

### Configuration
- **config.json** (100 lines)
  - Physics parameters (G, dt, softening)
  - Black hole properties
  - Render settings
  - Quality presets (LOW/MEDIUM/HIGH)
  - Output configuration

### Documentation
- **README.md** (300+ lines) - Complete user guide
- **QUICKSTART.md** (100 lines) - Fast setup
- **REFERENCE.md** (100 lines) - Quick reference
- **EXAMPLES.md** (300 lines) - Usage examples
- **DEVELOPER.md** (500 lines) - Extension guide
- **PROJECT_SUMMARY.md** (300 lines) - Project overview

### Scripts
- **check_setup.py** (130 lines) - System verification
- **run.ps1** (30 lines) - Windows launcher
- **run.sh** (30 lines) - Linux/Mac launcher

## Code Statistics

| Category | Files | Lines | Purpose |
|----------|-------|-------|---------|
| Simulation | 2 | ~450 | Physics and N-body |
| Rendering | 3 | ~470 | Visual effects |
| UI/Utils | 2 | ~460 | Interface and I/O |
| Main | 1 | ~300 | Orchestration |
| Config | 1 | ~100 | Settings |
| **Total Code** | **9** | **~1,780** | **Core engine** |
| Documentation | 6 | ~1,500 | Guides and help |
| Scripts | 3 | ~190 | Setup and launch |
| **Grand Total** | **18** | **~3,470** | **Complete project** |

## Dependency Graph

```
main.py
  ├─→ simulation/blackhole.py
  ├─→ simulation/nbody.py
  │     └─→ simulation/blackhole.py
  ├─→ render/particles.py
  ├─→ render/lensing.py
  ├─→ render/volumetric.py
  ├─→ ui/camera.py
  └─→ utils/io.py

All depend on:
  - taichi (GPU computing)
  - numpy (arrays)
  - PIL/imageio (image export)
```

## Execution Flow

```
1. main.py
   ├─ Load config.json
   ├─ Initialize Taichi (CUDA/Vulkan/CPU)
   ├─ Create BlackHoleManager
   ├─ Create NBodySimulation
   ├─ Initialize particles
   └─ Create renderers (particles, lensing)

2. Main Loop
   ├─ Handle events (keyboard, mouse)
   ├─ Simulation step:
   │   ├─ Compute accelerations (gravity)
   │   ├─ Integrate (RK2)
   │   ├─ Check accretion
   │   └─ Spawn flares
   ├─ Render:
   │   ├─ Clear buffer
   │   ├─ Splat particles
   │   ├─ Apply lensing
   │   └─ Tonemap
   ├─ Export frame (if recording)
   └─ Display

3. Exit
   └─ Show recording stats
```

## Where to Start?

### For Users
1. Read **QUICKSTART.md** (5 minutes)
2. Run `python main.py`
3. Experiment with controls
4. Read **README.md** for details
5. Try **EXAMPLES.md** scenarios

### For Developers
1. Read **PROJECT_SUMMARY.md** (overview)
2. Study **main.py** (architecture)
3. Explore **simulation/** (physics)
4. Check **render/** (visuals)
5. Read **DEVELOPER.md** (extensions)

### For Configuration
1. Open **config.json**
2. Adjust parameters
3. Create custom presets
4. Share your configurations!

## Key Concepts

### Taichi Kernels
Functions decorated with `@ti.kernel` run on GPU:
```python
@ti.kernel
def compute_accelerations(self, acc: ti.template()):
    for i in range(self.num_active[None]):
        # This loop runs in parallel on GPU!
        acc[i] = self.compute_force(i)
```

### Field Data
Taichi fields are GPU arrays:
```python
self.particles = Particle.field(shape=(100000,))
# Stored in GPU memory, accessed from kernels
```

### Render Pipeline
1. **Simulation** updates particle positions
2. **Particles.py** splats particles to color buffer
3. **Lensing.py** warps the color buffer
4. **Display** shows final image

## Customization Points

- **Physics**: Edit `simulation/nbody.py` - add forces
- **Colors**: Modify `temperature_to_color()` in `render/particles.py`
- **Lensing**: Adjust warp strength in `render/lensing.py`
- **Controls**: Add keybindings in `main.py`
- **Presets**: Create new entries in `config.json`

## Performance Hotspots

1. **compute_accelerations()** - O(N²) gravity (70% of time)
2. **render_particles()** - Particle splatting (20% of time)
3. **apply_lensing()** - Screen-space warp (10% of time)

**Optimization**: Implement Barnes-Hut in `compute_accelerations()` for O(N log N) scaling.

---

**Navigate with confidence!** 🧭
