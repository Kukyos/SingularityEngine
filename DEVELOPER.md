# DEVELOPER GUIDE

Guide for extending and modifying SingularityEngine.

## Architecture Overview

### Core Components

1. **Simulation Layer** (`simulation/`)
   - `blackhole.py`: Black hole state management
   - `nbody.py`: GPU kernels for gravity and integration

2. **Rendering Layer** (`render/`)
   - `particles.py`: Particle splatting and color mapping
   - `lensing.py`: Screen-space lensing effect
   - `volumetric.py`: Stub for future volume rendering

3. **UI Layer** (`ui/`)
   - `camera.py`: Orbital camera with mouse/keyboard controls

4. **Utilities** (`utils/`)
   - `io.py`: Frame export and ffmpeg integration

5. **Main** (`main.py`)
   - Application orchestration
   - Event loop and user input

### Data Flow

```
Initialization
  ↓
┌─────────────────────────┐
│  User Input (Events)    │
└───────────┬─────────────┘
            ↓
┌─────────────────────────┐
│  Simulation Step        │
│  • Compute forces       │
│  • Integrate (RK2)      │
│  • Check accretion      │
│  • Spawn flares         │
└───────────┬─────────────┘
            ↓
┌─────────────────────────┐
│  Render Pipeline        │
│  • Particle splatting   │
│  • Gravitational lensing│
│  • Tonemap & display    │
└───────────┬─────────────┘
            ↓
┌─────────────────────────┐
│  Export (if recording)  │
└─────────────────────────┘
```

---

## Extending the Simulation

### Adding New Forces

Add a force term in `simulation/nbody.py`:

```python
@ti.kernel
def compute_accelerations(self, acc: ti.template()):
    for i in range(self.num_active[None]):
        if self.particles[i].active == 1:
            a = ti.Vector([0.0, 0.0, 0.0])
            
            # Black hole gravity
            a += self.compute_bh_gravity(i)
            
            # Particle-particle gravity
            a += self.compute_pp_gravity(i)
            
            # NEW: Add your force here
            a += self.compute_custom_force(i)
            
            acc[i] = a

@ti.func
def compute_custom_force(self, i: ti.i32) -> ti.math.vec3:
    """Your custom force implementation."""
    # Example: Drag force
    drag_coeff = 0.01
    v = self.particles[i].velocity
    return -drag_coeff * v
```

### Implementing Barnes-Hut Octree

Replace O(N²) gravity with O(N log N):

```python
# In simulation/nbody.py

# Add octree data structure
@ti.dataclass
class OctreeNode:
    center: ti.types.vector(3, ti.f32)
    size: ti.f32
    mass: ti.f32
    com: ti.types.vector(3, ti.f32)  # Center of mass
    children: ti.types.vector(8, ti.i32)  # Child indices
    is_leaf: ti.i32

class NBodySimulation:
    def __init__(self, ...):
        # ...
        self.octree = OctreeNode.field(shape=(MAX_NODES,))
        self.octree_root = ti.field(ti.i32, shape=())
    
    @ti.kernel
    def build_octree(self):
        """Build octree from particle positions."""
        # TODO: Implement octree construction
        pass
    
    @ti.func
    def compute_force_octree(self, pos: ti.math.vec3, 
                             node_idx: ti.i32, 
                             theta: ti.f32) -> ti.math.vec3:
        """
        Compute force using Barnes-Hut approximation.
        
        Args:
            pos: Test position
            node_idx: Current octree node index
            theta: Opening angle criterion (0.5 typical)
        """
        node = self.octree[node_idx]
        r = pos - node.com
        dist = r.norm()
        
        # Check opening criterion: s/d < theta
        if node.size / dist < theta or node.is_leaf:
            # Use this node's COM
            return self.G * node.mass * r / (dist**3 + self.softening**3)
        else:
            # Recurse into children
            force = ti.Vector([0.0, 0.0, 0.0])
            for i in range(8):
                if node.children[i] >= 0:
                    force += self.compute_force_octree(pos, node.children[i], theta)
            return force
```

**TODO marker in code**: Search for "TODO: Barnes-Hut" in `nbody.py`

---

## Adding New Rendering Effects

### Example: Accretion Disk Glow

Add a disk plane with radial gradient:

```python
# In render/particles.py

@ti.kernel
def render_accretion_disk(self, bh_pos: ti.types.vector(3, ti.f32),
                          view_mat: ti.types.matrix(4, 4, ti.f32),
                          proj_mat: ti.types.matrix(4, 4, ti.f32)):
    """Render accretion disk as glowing plane."""
    disk_radius = 5.0
    num_samples = 100
    
    for i in range(num_samples):
        angle = (i / num_samples) * 2.0 * 3.14159
        for j in range(20):
            r = (j / 20.0) * disk_radius
            
            # Disk position (XZ plane)
            x = bh_pos[0] + r * ti.cos(angle)
            y = bh_pos[1]
            z = bh_pos[2] + r * ti.sin(angle)
            pos = ti.Vector([x, y, z])
            
            # Color: hot inner, cool outer
            temp = 10.0 * (1.0 - r / disk_radius)
            color = self.temperature_to_color(temp)
            
            # Project and splat
            screen_pos = self.world_to_screen(pos, view_mat, proj_mat)
            self.splat_gaussian(screen_pos, color, 0.5, 3.0)
```

### Example: Jet Rendering

Add bipolar jets from black hole:

```python
@ti.kernel
def render_jets(self, bh_pos: ti.types.vector(3, ti.f32),
                view_mat: ti.types.matrix(4, 4, ti.f32),
                proj_mat: ti.types.matrix(4, 4, ti.f32)):
    """Render jets along spin axis."""
    jet_length = 10.0
    jet_color = ti.Vector([0.5, 0.7, 1.0])  # Blue
    
    # Top jet
    for i in range(50):
        t = i / 50.0
        pos = bh_pos + ti.Vector([0.0, jet_length * t, 0.0])
        screen_pos = self.world_to_screen(pos, view_mat, proj_mat)
        intensity = 1.0 - t  # Fade with distance
        self.splat_gaussian(screen_pos, jet_color, intensity, 2.0)
    
    # Bottom jet (symmetric)
    # ...
```

---

## Implementing SPH (Smooth Particle Hydrodynamics)

For gas dynamics and pressure forces:

```python
# In simulation/nbody.py

@ti.dataclass
class SPHParticle(Particle):
    """Extended particle with SPH properties."""
    density: ti.f32
    pressure: ti.f32

class SPHSimulation(NBodySimulation):
    def __init__(self, ...):
        super().__init__(...)
        self.h = 0.5  # Smoothing length
        self.gamma = 5.0/3.0  # Adiabatic index
    
    @ti.func
    def sph_kernel(self, r: ti.f32, h: ti.f32) -> ti.f32:
        """Cubic spline kernel."""
        q = r / h
        sigma = 1.0 / (3.14159 * h**3)
        
        if q < 1.0:
            return sigma * (1.0 - 1.5*q*q + 0.75*q*q*q)
        elif q < 2.0:
            return sigma * 0.25 * (2.0 - q)**3
        else:
            return 0.0
    
    @ti.kernel
    def compute_density(self):
        """Compute SPH density for each particle."""
        for i in range(self.num_active[None]):
            if self.particles[i].active == 1:
                rho = 0.0
                for j in range(self.num_active[None]):
                    if self.particles[j].active == 1:
                        r = (self.particles[i].position - 
                             self.particles[j].position).norm()
                        rho += self.particles[j].mass * self.sph_kernel(r, self.h)
                self.particles[i].density = rho
                self.particles[i].pressure = (self.gamma - 1.0) * rho
    
    @ti.kernel
    def compute_pressure_force(self, acc: ti.template()):
        """Add SPH pressure acceleration."""
        for i in range(self.num_active[None]):
            if self.particles[i].active == 1:
                a = ti.Vector([0.0, 0.0, 0.0])
                
                for j in range(self.num_active[None]):
                    if i != j and self.particles[j].active == 1:
                        r_vec = self.particles[i].position - self.particles[j].position
                        r = r_vec.norm()
                        
                        if r < 2.0 * self.h:
                            # Pressure force
                            P_i = self.particles[i].pressure
                            P_j = self.particles[j].pressure
                            rho_i = self.particles[i].density
                            rho_j = self.particles[j].density
                            
                            pressure_term = (P_i / (rho_i**2) + P_j / (rho_j**2))
                            kernel_grad = self.sph_kernel_gradient(r, self.h)
                            
                            a -= self.particles[j].mass * pressure_term * kernel_grad * r_vec / r
                
                ti.atomic_add(acc[i], a)
```

**TODO marker**: "TODO: SPH" in config comments

---

## Performance Optimization

### Profiling Taichi Kernels

```python
import taichi as ti

ti.init(arch=ti.cuda, kernel_profiler=True)

# Run simulation...

ti.profiler.print_kernel_profiler_info()
```

Output shows time spent in each kernel.

### Memory Optimization

1. **Use sparse fields** for large empty spaces:
```python
self.density_grid = ti.field(ti.f32)
ti.root.pointer(ti.ijk, 16).dense(ti.ijk, 8).place(self.density_grid)
```

2. **Reduce precision** where possible:
```python
# Use f32 instead of f64
self.particles = Particle.field(shape=(N,))  # Uses ti.f32 by default
```

3. **Reuse temporary fields**:
```python
# Don't allocate new fields each frame
self.temp_acc = ti.Vector.field(3, ti.f32, shape=(MAX_PARTICLES,))

def step(self):
    # Reuse self.temp_acc instead of creating new field
    self.compute_accelerations(self.temp_acc)
```

### GPU Optimization Tips

1. **Coalesce memory access**: Access contiguous memory in kernels
2. **Minimize atomic operations**: Use reduction patterns
3. **Balance work**: Avoid thread divergence (if/else in kernels)
4. **Batch operations**: Combine small kernels into larger ones

---

## Debugging Taichi Code

### Print from Kernels

```python
@ti.kernel
def debug_kernel():
    for i in range(10):
        ti.print(f"Particle {i} pos:", self.particles[i].position)
```

Note: Taichi prints are limited; use sparingly.

### Visual Debugging

```python
# In render/particles.py, add debug visualization

@ti.kernel
def render_debug_vectors(self, particles: ti.template(), ...):
    """Render velocity vectors."""
    for i in range(num_particles):
        if particles[i].active == 1:
            pos = particles[i].position
            vel = particles[i].velocity
            
            # Draw line from pos to pos+vel
            end_pos = pos + vel * 0.1
            
            screen_start = self.world_to_screen(pos, view_mat, proj_mat)
            screen_end = self.world_to_screen(end_pos, view_mat, proj_mat)
            
            self.draw_line(screen_start, screen_end, ti.Vector([1,1,0]))
```

### Assertions

```python
@ti.kernel
def check_validity():
    for i in range(self.num_active[None]):
        pos = self.particles[i].position
        # Check for NaN
        assert not ti.math.isnan(pos[0])
        assert not ti.math.isnan(pos[1])
        assert not ti.math.isnan(pos[2])
```

---

## Testing

### Unit Tests (Python)

```python
# tests/test_blackhole.py

import taichi as ti
from simulation.blackhole import BlackHoleManager

def test_blackhole_mass_increase():
    ti.init(arch=ti.cpu)
    
    config = {'initial_mass': 1000.0, 'horizon_radius': 0.5}
    bh = BlackHoleManager(config)
    
    initial_mass = bh.get_mass()
    bh.increase_mass(500.0)
    
    assert bh.get_mass() == initial_mass + 500.0
    print("✓ Black hole mass increase test passed")

def test_accretion():
    ti.init(arch=ti.cpu)
    
    config = {'initial_mass': 1000.0, 'horizon_radius': 0.5}
    bh = BlackHoleManager(config)
    
    # Simulate accretion
    BlackHoleManager.accrete_particle(bh.bh, 10.0)
    
    stats = bh.get_stats()
    assert stats['consumed'] == 1
    assert stats['accreted_mass'] == 10.0
    print("✓ Accretion test passed")

if __name__ == '__main__':
    test_blackhole_mass_increase()
    test_accretion()
```

Run tests:
```bash
python -m pytest tests/
```

---

## Adding UI with ImGui

For parameter tweaking without restarting:

```python
# Install imgui
# pip install imgui[glfw]

from imgui_bundle import imgui, immapp

class SingularityEngine:
    def _draw_imgui(self):
        imgui.begin("Controls")
        
        # Sliders
        changed, new_G = imgui.slider_float("Gravity", self.simulation.G, 0.0, 500.0)
        if changed:
            self.simulation.G = new_G
        
        changed, new_dt = imgui.slider_float("Timestep", self.simulation.dt, 0.0001, 0.01)
        if changed:
            self.simulation.dt = new_dt
        
        # Buttons
        if imgui.button("Reset Simulation"):
            self.reset()
        
        if imgui.button("Spawn Cluster"):
            self.simulation.add_cluster_at([0, 0, 0], 1000)
        
        imgui.end()
```

---

## Contributing Workflow

1. **Fork** the repository
2. **Create a branch**: `git checkout -b feature/my-feature`
3. **Make changes** and test
4. **Document** new features in README
5. **Commit**: `git commit -m "Add feature X"`
6. **Push**: `git push origin feature/my-feature`
7. **Open Pull Request**

### Code Style

- Follow PEP 8 for Python code
- Use type hints where helpful
- Add docstrings to public functions
- Comment complex Taichi kernels

---

## Future Roadmap

### Planned Features

1. **Multi-black-hole mergers**
   - Multiple BH objects
   - Gravitational wave visualization
   - Chirp mass calculation

2. **Relativistic effects**
   - Geodesic integrator
   - Frame dragging (Kerr metric)
   - Gravitational time dilation

3. **Advanced rendering**
   - OptiX ray-tracing for lensing
   - Volumetric accretion disk
   - Doppler beaming

4. **Performance**
   - Barnes-Hut octree (O(N log N))
   - GPU-accelerated spatial hashing
   - Multi-GPU support

5. **Export formats**
   - HDF5 for large datasets
   - Blender integration (Alembic)
   - VR stereo rendering

### Community Contributions Welcome

- Bug fixes and performance improvements
- Documentation and tutorials
- Example configurations and presets
- Visual effects and post-processing
- Scientific validation and comparisons

---

## Resources

### Taichi Documentation
- [Taichi Docs](https://docs.taichi-lang.org/)
- [Taichi Examples](https://github.com/taichi-dev/taichi/tree/master/python/taichi/examples)

### N-Body Simulation
- Barnes & Hut (1986), "A hierarchical O(N log N) force-calculation algorithm"
- Springel (2005), "The cosmological simulation code GADGET-2"

### Black Hole Physics
- Misner, Thorne, Wheeler, *Gravitation* (1973)
- Luminet (1979), "Image of a spherical black hole with thin accretion disk"
- James et al. (2015), "Gravitational lensing by spinning black holes in astrophysics, and in the movie Interstellar"

### SPH
- Monaghan (1992), "Smoothed Particle Hydrodynamics"
- Price (2012), "Smoothed particle hydrodynamics and magnetohydrodynamics"

---

**Happy Coding!** 🚀
