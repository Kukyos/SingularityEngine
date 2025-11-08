# SingularityEngine - Quick Start Guide

## Running the Simulation

```powershell
# Basic run (MEDIUM preset, 50k particles)
python main.py

# Low-end hardware (10k particles)
python main.py --preset LOW

# High-end hardware (100k particles)
python main.py --preset HIGH

# Custom particle count
python main.py --particles 25000
```

---

## Keyboard Controls

### Simulation Control
| Key | Action |
|-----|--------|
| **Space** | Pause/Resume simulation |
| **A** | Slow down time (×0.67) |
| **D** | Speed up time (×1.5) |
| **0** | Reset time to 1.0x |
| **P** | Toggle physics diagnostics (energy, momentum) |
| **L** | Toggle gravitational lensing visual effect |
| **ESC** | Quit application |

### Black Hole Control
| Key | Action |
|-----|--------|
| **+** | Increase black hole mass (+1000) |
| **-** | Decrease black hole mass (-1000) |

### Camera Control
| Input | Action |
|-------|--------|
| **Right Click + Drag** | Orbit camera around black hole |
| **Mouse Scroll** | Zoom in/out |
| **Q** | Move camera up |
| **E** | Move camera down |

### Recording
| Key | Action |
|-----|--------|
| **R** | Start/Stop frame recording |
| **U** | Toggle UI overlay |

### Spawning
| Input | Action |
|-------|--------|
| **Left Click** | Spawn 500-particle cluster at cursor (world space) |

---

## Performance Presets

| Preset | Particles | N² Gravity | Target Hardware |
|--------|-----------|------------|-----------------|
| **LOW** | 10,000 | ✅ Enabled | GTX 1060, RTX 3050 |
| **MEDIUM** | 50,000 | ❌ Disabled | RTX 3060, RTX 4060 |
| **HIGH** | 100,000 | ❌ Disabled | RTX 4070+, A5000+ |

**Note:** N² gravity (particle-particle interactions) auto-disables above 20k particles for performance.

---

## Physics Diagnostics (Press P)

When enabled, displays:
- **Energy (E)**: Total mechanical energy (kinetic + potential)
- **Energy Drift (ΔE)**: Percentage change from initial energy
  - **Good:** < 1% drift over 5000 frames
  - **Acceptable:** < 5% drift
  - **Poor:** > 10% drift (indicates integration problems)
- **Angular Momentum (|L|)**: Magnitude of total angular momentum
  - Should decrease slowly as BH accretes matter
  - Sudden jumps indicate momentum conservation issues

Console output every 1000 frames:
```
[Diagnostics] Energy: 1.23e+06, Drift: -0.0042%, |L|: 4.56e+05
```

---

## Understanding the Physics

### What You're Seeing
- **Stars (colored dots):** Individual particles with mass and velocity
- **Black Hole (center):** Massive attractor with accretion radius
- **Lensing Effect:** Gravitational light bending (visual only, toggle with L)

### Physics Model
- **Gravity:** Newtonian point masses with softening (F = GMm/r²)
- **Integration:** Symplectic leapfrog (velocity Verlet) - **energy conserving**
- **Timestep:** dt = 0.008 seconds × time_scale
- **Conservation Laws:**
  - ✅ Momentum conserved (BH recoils when eating particles)
  - ✅ Energy conserved (< 1% drift with leapfrog)
  - ✅ Angular momentum conserved (decreases only when BH accretes)

### Orbital Mechanics
Particles spawn with **circular orbit velocity:**
```
v = √(GM/r) × 0.8 × (1 ± 15% randomness)
```
- 0.8 scale factor: Creates slightly sub-orbital speeds
- 15% randomness: Generates elliptical orbits
- Particles slowly spiral inward due to sub-circular speeds

---

## Troubleshooting

### Low FPS
1. Use `--preset LOW` for 10k particles
2. Disable lensing with **L** key (saves ~5-10% GPU time)
3. Close other GPU-heavy applications
4. Check Windows power plan is on "High Performance"

### Particles Not Moving
1. Check if paused (press **Space**)
2. Check time scale (press **0** to reset)
3. Try slowing down time with **A** to see motion better

### Energy Drift Too High (> 5%)
This shouldn't happen with the leapfrog integrator. Possible causes:
1. Timestep too large (should be dt=0.008)
2. Time scale set too high (try **0** to reset)
3. Softening too small (should be eps=0.05)

Check `config.json` if you've modified physics parameters.

### Spawning Not Working
1. Check console for "Particle limit reached" warning
2. Max particles is 10x initial count (e.g., 100k for LOW preset)
3. If pool full, restart with higher preset

### Black Hole Not Recoiling
1. Enable diagnostics with **P**
2. Watch BH position in viewport
3. Recoil is subtle - BH is 5000× more massive than particles
4. After eating 100 particles, BH should have moved ~0.1 units

---

## Advanced: Modifying Physics

Edit `config.json`:

```json
{
  "physics": {
    "G": 15.0,              // Gravitational constant (↑ = stronger gravity)
    "dt": 0.008,            // Timestep (↓ = more accurate, slower)
    "softening": 0.05,      // Collision softening (↓ = sharper gravity)
    "time_scale": 1.0,      // Initial time multiplier
    "n2_threshold": 20000   // Particle count to disable N² gravity
  },
  "blackhole": {
    "initial_mass": 5000.0,    // BH mass (↑ = stronger pull)
    "horizon_radius": 0.8,     // Accretion radius (↑ = eats more)
    "photon_radius": 2.0       // Visual lensing radius
  },
  "particles": {
    "initial_cluster_radius": 12.0,    // Spawn distance from BH
    "initial_velocity_scale": 0.8,     // Orbit speed (1.0 = perfectly circular)
    "orbital_randomness": 0.15         // Velocity variation (eccentricity)
  }
}
```

**After editing, restart the simulation.**

---

## File Output

### Frame Recording
Press **R** to start recording. Frames save to:
```
output/frames/frame_0000.png
output/frames/frame_0001.png
...
```

### Video Encoding (Optional)
Install FFmpeg, then:
```powershell
ffmpeg -framerate 60 -i output/frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p output/videos/simulation.mp4
```

---

## System Requirements

### Minimum
- **GPU:** CUDA-capable (NVIDIA GTX 1050+) or Vulkan-capable (AMD RX 560+)
- **VRAM:** 2 GB
- **RAM:** 4 GB
- **Python:** 3.8+
- **OS:** Windows 10, Linux, macOS

### Recommended
- **GPU:** RTX 3060 / RTX 4060 or better
- **VRAM:** 6 GB
- **RAM:** 8 GB
- **CPU:** Any modern quad-core

### Dependencies
```
taichi >= 1.7.0
numpy >= 1.21.0
Pillow >= 9.0.0
```

Install with:
```powershell
pip install -r requirements.txt
```

---

## Tips for Best Experience

1. **Start with LOW preset** to ensure everything works
2. **Enable diagnostics (P)** to see energy conservation in action
3. **Spawn clusters near edges** (click far from center) for longest orbits
4. **Time control is your friend:** Use A/D to see motion clearly
5. **Try different BH masses** (+/- keys) to see gravitational scaling
6. **Record a short clip** (R key) and watch in slow motion

---

## What Makes This Special?

Unlike most "physics sims" that use approximations:
- ✅ **Real symplectic integration** (energy-conserving)
- ✅ **Momentum conservation** (black hole recoils)
- ✅ **Physics-accurate orbital mechanics** (v = √(GM/r))
- ✅ **No magic forces or drag** (pure Newtonian gravity)
- ✅ **Diagnostics to prove it** (track energy and momentum)

**This is a proper N-body simulation, not just a visual effect.**

---

## Getting Help

If something doesn't work:
1. Check console output for error messages
2. Try `python check_setup.py` to verify installation
3. Review `PHYSICS_FIXES.md` for physics details
4. Check `STRUCTURE.md` for code architecture

---

*Enjoy watching gravity in action!* 🌌
