"""
Black Hole object and event-horizon logic.
Manages black hole properties: mass, position, horizon radius, accretion tracking.
"""
import math
import taichi as ti


@ti.dataclass
class BlackHole:
    """Black hole dataclass for Taichi fields."""
    position: ti.types.vector(3, ti.f32)
    velocity: ti.types.vector(3, ti.f32)  # For momentum conservation
    mass: ti.f32
    horizon_radius: ti.f32
    photon_radius: ti.f32
    spin: ti.f32
    particles_consumed: ti.i32
    total_mass_accreted: ti.f32


@ti.data_oriented
class BlackHoleManager:
    """
    Manages black hole state and provides methods for accretion logic.
    
    The black hole has:
    - position: center of gravitational pull
    - mass: gravitational mass (affects force)
    - horizon_radius: particles within this distance are consumed
    - photon_radius: visual ring radius for lensing effects
    - spin: placeholder for future Kerr metric simulation
    """
    
    def __init__(self, config):
        """
        Initialize black hole manager.
        
        Args:
            config: Dictionary with blackhole configuration
        """
        self.config = config
        self.initial_mass = float(self.config.get('initial_mass', 10000.0))
        self.initial_horizon = float(self.config.get('horizon_radius', 0.5))
        if self.initial_horizon <= 0.0:
            self.initial_horizon = 1.0
        initial_photon = float(self.config.get('photon_radius', self.initial_horizon * 3.0))
        self.photon_scale = initial_photon / max(self.initial_horizon, 1e-6)
        self.min_mass = float(self.config.get('min_mass', 100.0))
        
        # Create single black hole field
        self.bh = BlackHole.field(shape=())
        
        self.reset()
    
    def reset(self):
        """Reset black hole to initial configuration."""
        pos = self.config.get('position', [0.0, 0.0, 0.0])
        self.bh[None].position = ti.Vector(pos, dt=ti.f32)
        self.bh[None].velocity = ti.Vector([0.0, 0.0, 0.0], dt=ti.f32)
        self.bh[None].mass = self.initial_mass
        self.update_radii_from_mass()
        self.bh[None].spin = self.config.get('spin', 0.0)
        self.bh[None].particles_consumed = 0
        self.bh[None].total_mass_accreted = 0.0
    
    def get_position(self):
        """Get black hole position as numpy array."""
        return self.bh[None].position.to_numpy()
    
    def get_mass(self):
        """Get current black hole mass."""
        return self.bh[None].mass
    
    def get_horizon_radius(self):
        """Get event horizon radius."""
        return self.bh[None].horizon_radius
    
    def get_photon_radius(self):
        """Get photon sphere radius for rendering."""
        return self.bh[None].photon_radius
    
    def get_stats(self):
        """Get black hole statistics."""
        return {
            'mass': self.bh[None].mass,
            'consumed': self.bh[None].particles_consumed,
            'accreted_mass': self.bh[None].total_mass_accreted,
            'horizon_radius': self.bh[None].horizon_radius
        }
    
    def increase_mass(self, delta):
        """Manually increase black hole mass (UI control)."""
        if delta <= 0.0:
            return
        self.bh[None].mass += delta
        self.update_radii_from_mass()
    
    def decrease_mass(self, delta):
        """Manually decrease black hole mass (UI control)."""
        if delta <= 0.0:
            return
        new_mass = max(self.min_mass, self.bh[None].mass - delta)
        self.bh[None].mass = new_mass
        self.update_radii_from_mass()

    def update_radii_from_mass(self):
        """Update horizon and photon radii based on current mass."""
        mass_ratio = max(self.bh[None].mass / max(self.initial_mass, 1e-6), 1e-6)
        new_horizon = self.initial_horizon * math.sqrt(mass_ratio)
        self.bh[None].horizon_radius = new_horizon
        self.bh[None].photon_radius = new_horizon * self.photon_scale
