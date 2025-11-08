# EXAMPLES - Advanced Usage

## Example 1: Lightweight Interactive Demo

Perfect for laptops or integrated GPUs:

```bash
python main.py --particles 3000 --preset LOW
```

- 3000 particles
- 640x360 resolution
- 30-60 FPS on most hardware

**Use Case**: Quick experimentation, testing controls


## Example 2: Standard Quality Simulation

Balanced performance and visuals:

```bash
python main.py --particles 50000 --preset MEDIUM
```

- 50,000 particles
- 960x540 resolution
- 30-60 FPS on RTX 2060+

**Use Case**: Default experience, good for screenshots


## Example 3: Cinematic Quality

For high-end GPUs (RTX 3060 Ti / 4060+):

```bash
python main.py --particles 100000 --preset HIGH
```

- 100,000 particles
- 1280x720 resolution
- 20-40 FPS on RTX 4060

**Use Case**: High-quality video recording


## Example 4: Ultra Quality (GPU Stress Test)

For RTX 4070+ or professional GPUs:

```bash
python main.py --particles 200000 --preset HIGH
```

- 200,000 particles
- 1280x720 resolution
- 10-20 FPS on high-end hardware

**Use Case**: Benchmarking, extreme detail


## Example 5: Disk Mode with Interactions

Particles interact with each other (slower):

```bash
python main.py --mode disk --particles 15000 --preset MEDIUM
```

- Particle-particle gravity enabled
- Forms tidal streams and disk structures
- Best with < 20,000 particles (O(N²) complexity)

**Use Case**: Studying accretion disk formation


## Example 6: Custom Configuration

Create `custom_config.json`:

```json
{
  "physics": {
    "G": 200.0,
    "dt": 0.0005,
    "softening": 0.05
  },
  "blackhole": {
    "initial_mass": 50000.0,
    "horizon_radius": 0.8
  },
  "particles": {
    "initial_cluster_radius": 10.0,
    "initial_velocity_scale": 3.0
  }
}
```

Run with:
```bash
python main.py --config custom_config.json --particles 80000
```


## Example 7: Time-lapse Video Recording

Record a 30-second clip at 60 FPS:

```bash
python main.py --particles 50000
```

1. Let simulation stabilize (5-10 seconds)
2. Press **R** to start recording
3. Wait 30 seconds (watch the FPS counter)
4. Press **R** to stop
5. Encode video:

```bash
ffmpeg -framerate 60 -i output/frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 output/timelapse.mp4
```

Result: 30-second, 60 FPS video (1800 frames)


## Example 8: Multi-Spawn Interactive Session

Create complex structures interactively:

```bash
python main.py --particles 10000 --preset MEDIUM
```

Then:
1. **Left-click** in multiple locations to spawn clusters
2. Adjust black hole mass with **+/-** keys
3. Observe tidal interactions and orbital dynamics
4. Press **R** to capture interesting moments


## Example 9: Lensing Showcase

Focus on gravitational lensing effects:

```bash
python main.py --particles 30000 --preset MEDIUM
```

1. Zoom camera close to black hole (scroll or **I** key)
2. Orbit camera around black hole (right-drag)
3. Observe photon ring and radial distortion
4. Toggle lensing **L** to compare with/without


## Example 10: Performance Comparison

Test different backends:

**CUDA (if available)**:
```bash
python main.py --particles 50000
# Check console: "Using CUDA backend (GPU)"
```

**Force CPU mode** (edit `main.py`):
```python
# In _init_taichi():
ti.init(arch=ti.cpu)
```

Compare FPS and behavior.


## Recording Tips

### High-Quality Exports

1. Use `--preset HIGH` or custom high resolution
2. Let simulation reach steady state first
3. Record at 60 FPS for smooth playback
4. Use CRF 18 for near-lossless quality:

```bash
ffmpeg -framerate 60 -i output/frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 output/hq_output.mp4
```

### 4K Upscaling

Render at 1280x720, upscale with ffmpeg:

```bash
ffmpeg -framerate 60 -i output/frames/frame_%04d.png -vf scale=3840x2160:flags=lanczos -c:v libx264 -pix_fmt yuv420p -crf 20 output/4k_output.mp4
```

### Slow-Motion

Render at 60 FPS, playback at 24 FPS:

```bash
ffmpeg -framerate 24 -i output/frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 output/slowmo.mp4
```


## Advanced Physics Tweaks

### Stable Orbits

Edit `config.json`:
```json
{
  "physics": {
    "G": 100.0,
    "dt": 0.0005
  },
  "particles": {
    "initial_velocity_scale": 2.5
  }
}
```

Smaller timestep + higher velocity = stable circular orbits.

### Chaotic Dynamics

```json
{
  "physics": {
    "G": 500.0,
    "dt": 0.002
  },
  "blackhole": {
    "initial_mass": 5000.0
  }
}
```

High G + large timestep = rapid chaotic evolution.

### Dense Accretion

```json
{
  "particles": {
    "initial_cluster_radius": 2.0,
    "initial_velocity_scale": 1.0
  },
  "blackhole": {
    "horizon_radius": 0.8
  }
}
```

Small initial radius + low velocity = rapid accretion.


## Benchmark Results (Reference)

Tested on RTX 4060 (8GB VRAM, CUDA 12.1):

| Particles | Preset | Resolution | FPS  | Notes              |
|-----------|--------|------------|------|--------------------|
| 10,000    | LOW    | 640x360    | 120+ | Very smooth        |
| 50,000    | MEDIUM | 960x540    | 60   | Default, balanced  |
| 100,000   | HIGH   | 1280x720   | 30   | High detail        |
| 200,000   | HIGH   | 1280x720   | 15   | GPU stress test    |

*Your results may vary based on GPU, CPU, drivers, and system load.*


## Contributing Your Examples

If you create something cool:
1. Save your `config.json` preset
2. Record a video or screenshot
3. Share parameters and results!

Ideas for community examples:
- Binary black hole merger
- Accretion disk with jets
- Galaxy collision simulation
- Roche lobe overflow
- Tidal disruption event (TDE)

**Happy experimenting!**
