# 📚 SingularityEngine - Documentation Index

**Quick navigation to all project documentation and resources.**

---

## 🚀 Getting Started (New Users)

**Start here if this is your first time!**

1. **[QUICKSTART.md](QUICKSTART.md)** - 5-minute setup guide
   - Installation instructions
   - First run
   - Basic controls
   - Troubleshooting

2. **[REFERENCE.md](REFERENCE.md)** - Quick reference card
   - Essential controls
   - Quick commands
   - Video recording
   - Performance tips

3. **[README.md](README.md)** - Main documentation
   - Complete feature list
   - Installation guide
   - Controls reference
   - Configuration guide
   - Physics explanations

---

## 💡 Usage & Examples

**Learn by example:**

- **[EXAMPLES.md](EXAMPLES.md)** - 10 usage scenarios
  - Lightweight demo
  - Standard quality
  - Cinematic recording
  - Disk mode
  - Custom configs
  - Benchmark results

---

## 🔧 Development & Extension

**For developers and contributors:**

1. **[DEVELOPER.md](DEVELOPER.md)** - Extension guide
   - Architecture overview
   - Adding new forces
   - Barnes-Hut octree
   - New rendering effects
   - SPH implementation
   - Performance optimization
   - Debugging tips
   - Testing

2. **[STRUCTURE.md](STRUCTURE.md)** - Project structure
   - File organization
   - Code statistics
   - Dependency graph
   - Execution flow
   - Customization points

3. **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Project overview
   - Feature checklist
   - Technical specifications
   - Validation
   - Known limitations
   - Success criteria

---

## 📖 Documentation by Topic

### Installation & Setup
- [QUICKSTART.md § Installation](QUICKSTART.md#step-1-install-python)
- [README.md § Requirements](README.md#requirements)
- [README.md § Installation](README.md#installation)
- Run `check_setup.py` to verify system

### Controls & Interface
- [REFERENCE.md § Essential Controls](REFERENCE.md#essential-controls)
- [README.md § Controls](README.md#controls)
- [DEVELOPER.md § Adding UI](DEVELOPER.md#adding-ui-with-imgui)

### Configuration
- [README.md § Configuration](README.md#configuration)
- [EXAMPLES.md § Custom Configuration](EXAMPLES.md#example-6-custom-configuration)
- Edit `config.json` directly

### Physics
- [README.md § Physics Notes](README.md#physics-notes)
- [README.md § Scientific Accuracy](README.md#scientific-accuracy)
- [DEVELOPER.md § Adding New Forces](DEVELOPER.md#adding-new-forces)
- [EXAMPLES.md § Advanced Physics Tweaks](EXAMPLES.md#advanced-physics-tweaks)

### Rendering
- [README.md § Rendering](README.md#rendering)
- [DEVELOPER.md § New Rendering Effects](DEVELOPER.md#adding-new-rendering-effects)
- [STRUCTURE.md § Render Pipeline](STRUCTURE.md#render-pipeline)

### Performance
- [README.md § Performance Tuning](README.md#performance-tuning)
- [EXAMPLES.md § Performance Comparison](EXAMPLES.md#example-10-performance-comparison)
- [DEVELOPER.md § Performance Optimization](DEVELOPER.md#performance-optimization)
- [EXAMPLES.md § Benchmark Results](EXAMPLES.md#benchmark-results-reference)

### Video Export
- [REFERENCE.md § Make a Video](REFERENCE.md#make-a-video)
- [README.md § Exporting Videos](README.md#exporting-videos)
- [EXAMPLES.md § Time-lapse Video](EXAMPLES.md#example-7-time-lapse-video-recording)

### Troubleshooting
- [QUICKSTART.md § Troubleshooting](QUICKSTART.md#troubleshooting)
- [README.md § Troubleshooting](README.md#troubleshooting)
- [REFERENCE.md § Troubleshooting](REFERENCE.md#troubleshooting)

---

## 📁 File Reference

### Core Application Files
| File | Purpose | Lines |
|------|---------|-------|
| `main.py` | Application entry point | ~300 |
| `config.json` | Configuration | ~100 |
| `check_setup.py` | System verification | ~130 |

### Simulation Code
| File | Purpose | Lines |
|------|---------|-------|
| `simulation/blackhole.py` | Black hole physics | ~110 |
| `simulation/nbody.py` | N-body gravity | ~340 |

### Rendering Code
| File | Purpose | Lines |
|------|---------|-------|
| `render/particles.py` | Particle rendering | ~230 |
| `render/lensing.py` | Gravitational lensing | ~180 |
| `render/volumetric.py` | Volume rendering stub | ~60 |

### UI & Utilities
| File | Purpose | Lines |
|------|---------|-------|
| `ui/camera.py` | Camera controls | ~280 |
| `utils/io.py` | Export and encoding | ~180 |

### Quick Start Scripts
| File | Purpose | Platform |
|------|---------|----------|
| `run.ps1` | Launch script | Windows |
| `run.sh` | Launch script | Linux/Mac |

---

## 🎯 Common Tasks

### "I want to run the simulation"
→ [QUICKSTART.md](QUICKSTART.md)

### "How do I record a video?"
→ [REFERENCE.md § Make a Video](REFERENCE.md#make-a-video)

### "How do I change physics parameters?"
→ Edit `config.json` or see [README.md § Configuration](README.md#configuration)

### "It's too slow / low FPS"
→ [README.md § Performance Tuning](README.md#performance-tuning)

### "I want to add new features"
→ [DEVELOPER.md](DEVELOPER.md)

### "I want to create a custom scenario"
→ [EXAMPLES.md § Custom Configuration](EXAMPLES.md#example-6-custom-configuration)

### "I want to understand the code"
→ [STRUCTURE.md](STRUCTURE.md) then [DEVELOPER.md](DEVELOPER.md)

### "Something isn't working"
→ Run `python check_setup.py` then check [README.md § Troubleshooting](README.md#troubleshooting)

---

## 🔍 Search by Keyword

### Physics
- **Gravity**: [README.md § Physics Notes](README.md#physics-notes), `simulation/nbody.py`
- **Black hole**: [README.md § Black Hole Settings](README.md#black-hole-settings), `simulation/blackhole.py`
- **Accretion**: `simulation/nbody.py` line ~180
- **Integration**: [DEVELOPER.md § Adding New Forces](DEVELOPER.md#adding-new-forces)
- **RK2**: `simulation/nbody.py` line ~140

### Rendering
- **Lensing**: [README.md § Gravitational Lensing](README.md#gravitational-lensing), `render/lensing.py`
- **Colors**: `render/particles.py` line ~85
- **Splatting**: `render/particles.py` line ~105
- **Photon ring**: `render/lensing.py` line ~115

### Performance
- **FPS**: [README.md § Performance Tuning](README.md#performance-tuning)
- **GPU**: [README.md § Backend Selection](README.md#backend-selection)
- **Barnes-Hut**: [DEVELOPER.md § Barnes-Hut Octree](DEVELOPER.md#implementing-barnes-hut-octree)
- **Optimization**: [DEVELOPER.md § Performance Optimization](DEVELOPER.md#performance-optimization)

### Configuration
- **Presets**: `config.json` line ~2
- **Particle count**: `config.json` line ~3, command-line `--particles`
- **Resolution**: `config.json` line ~4
- **Timestep**: `config.json` line ~21

### Export
- **Video**: [README.md § Exporting Videos](README.md#exporting-videos)
- **PNG**: `utils/io.py` line ~50
- **ffmpeg**: [README.md § Encode with ffmpeg](README.md#3-encode-with-ffmpeg)
- **Recording**: Press **R** key

---

## 📊 Documentation Metrics

| Document | Size | Purpose | Audience |
|----------|------|---------|----------|
| README.md | 300+ lines | Main guide | All users |
| QUICKSTART.md | 100 lines | Fast setup | New users |
| REFERENCE.md | 100 lines | Quick ref | All users |
| EXAMPLES.md | 300 lines | Usage patterns | Intermediate |
| DEVELOPER.md | 500 lines | Extension | Developers |
| STRUCTURE.md | 300 lines | Architecture | Developers |
| PROJECT_SUMMARY.md | 300 lines | Overview | All |
| INDEX.md | 200 lines | Navigation | All |

**Total documentation**: ~2,100 lines across 8 files

---

## 🎓 Learning Path

### Beginner (1 hour)
1. Read [QUICKSTART.md](QUICKSTART.md) (5 min)
2. Run `python check_setup.py` (1 min)
3. Run `python main.py` (1 min)
4. Experiment with controls (30 min)
5. Read [REFERENCE.md](REFERENCE.md) (5 min)
6. Try [EXAMPLES.md § Example 1](EXAMPLES.md#example-1-lightweight-interactive-demo) (15 min)

### Intermediate (2-4 hours)
1. Read [README.md](README.md) (30 min)
2. Edit `config.json` (15 min)
3. Try all examples in [EXAMPLES.md](EXAMPLES.md) (1 hour)
4. Record a video [REFERENCE.md § Make a Video](REFERENCE.md#make-a-video) (30 min)
5. Read [STRUCTURE.md](STRUCTURE.md) (15 min)

### Advanced (1-2 days)
1. Read [DEVELOPER.md](DEVELOPER.md) (1 hour)
2. Study source code (2 hours)
3. Implement a new feature (4+ hours)
4. Optimize performance (2+ hours)
5. Contribute back!

---

## 🆘 Support

### Self-Help Resources
1. Run `python check_setup.py` for system check
2. Check [README.md § Troubleshooting](README.md#troubleshooting)
3. Review [QUICKSTART.md § Troubleshooting](QUICKSTART.md#troubleshooting)
4. Read error messages carefully

### Common Issues
- **"Import taichi could not be resolved"** → `pip install taichi`
- **"No CUDA device"** → Will use CPU automatically
- **Low FPS** → Use `--preset LOW` or reduce particles
- **Black screen** → Check console for errors

---

## 📝 Changelog

**Version 1.0.0** (Initial Release)
- Complete N-body simulation
- GPU acceleration (CUDA/Vulkan/CPU)
- Gravitational lensing
- Interactive controls
- Video export
- Comprehensive documentation

---

## 🌟 Quick Links

**Essential Files**:
- [main.py](main.py) - Run this!
- [config.json](config.json) - Edit this for settings
- [README.md](README.md) - Read this for details

**Documentation**:
- [QUICKSTART.md](QUICKSTART.md) - Get started fast
- [EXAMPLES.md](EXAMPLES.md) - Learn by example
- [DEVELOPER.md](DEVELOPER.md) - Extend the project

**Utilities**:
- [check_setup.py](check_setup.py) - Verify installation
- [run.ps1](run.ps1) / [run.sh](run.sh) - Quick launch

---

**Navigate with ease!** 🧭📚
