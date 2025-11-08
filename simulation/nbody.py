"""
N-body simulation kernels for particle dynamics.
GPU-accelerated gravity calculation, integration, and accretion logic.
"""
import taichi as ti
import numpy as np


@ti.dataclass
class Particle:
    """Particle data structure."""
    position: ti.types.vector(3, ti.f32)
    velocity: ti.types.vector(3, ti.f32)
    mass: ti.f32
    active: ti.i32  # 1 if alive, 0 if consumed
    temperature: ti.f32  # For color mapping (derived from velocity)
    lifetime: ti.f32  # For flare particles


@ti.data_oriented
class NBodySimulation:
    """
    GPU-accelerated N-body gravity simulation with black hole accretion.
    
    Features:
    - Particle-particle gravity (O(N^2) naive, TODO: Barnes-Hut)
    - Black hole gravity and accretion
    - RK2/semi-implicit integration
    - Flare particle spawning on consumption
    """
    
    def __init__(self, config, bh_manager, max_particles=200000):
        """
        Initialize N-body simulation.
        
        Args:
            config: Physics configuration dict
            bh_manager: BlackHoleManager instance
            max_particles: Maximum particle count (includes flares)
        """
        self.config = config
        self.bh_manager = bh_manager
        self.max_particles = max_particles
        
        # Physics parameters
        self.G = config.get('G', 1.0)
        self.dt = config.get('dt', 0.01)
        self.time_scale = ti.field(ti.f32, shape=())
        self.time_scale[None] = config.get('time_scale', 1.0)
        self.softening = config.get('softening', 0.1)
        self.mode = config.get('mode', 'particle')
        self.drag_coefficient = config.get('drag_coefficient', 0.0)
        # Performance tuning: threshold to switch off O(N^2) gravity
        self.n2_threshold = config.get('n2_threshold', 20000)

        # Fields accessible in kernels for mode and N^2 toggle
        self.use_n2_field = ti.field(ti.i32, shape=())
        self.mode_is_disk = ti.field(ti.i32, shape=())
        # default values (will be set in initialize_particles)
        self.use_n2_field[None] = 1
        self.mode_is_disk[None] = 1 if self.mode == 'disk' else 0
        
        # Particle fields
        self.particles = Particle.field(shape=(max_particles,))
        self.num_active = ti.field(ti.i32, shape=())
        
        # Temporary fields for RK2 integration
        self.k1_vel = ti.Vector.field(3, ti.f32, shape=(max_particles,))
        self.k1_pos = ti.Vector.field(3, ti.f32, shape=(max_particles,))
        
        # Flare tracking
        self.flare_spawn_queue = ti.field(ti.i32, shape=(1000,))  # Queue of particle indices to spawn flares
        self.flare_queue_size = ti.field(ti.i32, shape=())
        
        # Accretion aggregates for momentum-accurate updates
        self.bh_mass_delta = ti.field(ti.f32, shape=())
        self.bh_momentum_delta = ti.Vector.field(3, ti.f32, shape=())
        self.bh_consumed_delta = ti.field(ti.i32, shape=())

        # UI stats (computed on GPU)
        self.active_count = ti.field(ti.i32, shape=())

        # Initialize accumulators
        self.bh_mass_delta[None] = 0.0
        self.bh_momentum_delta[None] = ti.Vector([0.0, 0.0, 0.0], dt=ti.f32)
        self.bh_consumed_delta[None] = 0
    
    @ti.kernel
    def update_bh_position(self):
        """Update black hole position based on velocity (momentum conservation)."""
        dt = self.dt * self.time_scale[None]
        self.bh_manager.bh[None].position += self.bh_manager.bh[None].velocity * dt
        
    def initialize_particles(self, count, cluster_config):
        """
        Initialize particle distribution with realistic orbital mechanics.
        
        Args:
            count: Number of particles to spawn
            cluster_config: Dict with cluster parameters
        """
        radius = cluster_config.get('initial_cluster_radius', 5.0)
        vel_scale = cluster_config.get('initial_velocity_scale', 2.0)
        orbital_randomness = cluster_config.get('orbital_randomness', 0.1)
        
        # Generate positions in a disk/cloud around the black hole
        positions = np.random.randn(count, 3).astype(np.float32)
        norms = np.linalg.norm(positions, axis=1, keepdims=True)
        
        # Distribute particles with varying radii (some close, some far)
        radii = radius * (0.3 + np.random.rand(count, 1) ** 0.5 * 0.7)
        positions = positions / norms * radii
        
        # Flatten to disk (stronger concentration in orbital plane)
        positions[:, 1] *= 0.3
        
        # Calculate orbital velocities for circular orbits (v = sqrt(GM/r))
        # This creates STABLE orbits that will slowly decay
        bh_mass = self.bh_manager.bh[None].mass
        r_magnitudes = np.linalg.norm(positions, axis=1, keepdims=True) + 1e-6
        orbital_speeds = np.sqrt(self.G * bh_mass / r_magnitudes.flatten())
        
        # Tangential direction (perpendicular to radius, in orbital plane)
        # Cross with up vector to get tangent
        up = np.array([0.0, 1.0, 0.0])
        tangent = np.cross(positions, up)
        tang_norms = np.linalg.norm(tangent, axis=1, keepdims=True) + 1e-6
        tangent = tangent / tang_norms
        
        # Apply orbital velocity with slight randomness to create elliptical orbits
        velocities = tangent * (orbital_speeds * vel_scale).reshape(-1, 1)
        
        # Add orbital randomness (creates slightly elliptical/unstable orbits)
        velocities += np.random.randn(count, 3).astype(np.float32) * orbital_randomness
        
        # Add small vertical motion
        velocities[:, 1] += np.random.randn(count).astype(np.float32) * 0.1
        
        self._upload_particles(positions, velocities, count)
        self.num_active[None] = count

        # Auto-tune: disable N^2 when particle count is large
        if count > self.n2_threshold:
            self.use_n2_field[None] = 0
            print(f"Auto-tuning: Disabled N^2 gravity for {count} particles (threshold: {self.n2_threshold})")
        else:
            self.use_n2_field[None] = 1
            print(f"Auto-tuning: Enabled N^2 gravity for {count} particles (threshold: {self.n2_threshold})")
    
    @ti.kernel
    def _upload_particles(self, pos: ti.types.ndarray(), vel: ti.types.ndarray(), count: ti.i32):
        """Upload particle data to GPU."""
        for i in range(count):
            self.particles[i].position = ti.Vector([pos[i, 0], pos[i, 1], pos[i, 2]])
            self.particles[i].velocity = ti.Vector([vel[i, 0], vel[i, 1], vel[i, 2]])
            self.particles[i].mass = 1.0
            self.particles[i].active = 1
            self.particles[i].temperature = 1.0
            self.particles[i].lifetime = -1.0  # Negative means normal particle
    
    @ti.kernel
    def check_accretion(self):
        """
        Check if particles are within black hole horizon and mark for consumption.
        Also queues flare particle spawning and conserves momentum.
        """
        bh_pos = self.bh_manager.bh[None].position
        horizon = self.bh_manager.bh[None].horizon_radius
        
        self.flare_queue_size[None] = 0
        
        for i in range(self.num_active[None]):
            if self.particles[i].active == 1 and self.particles[i].lifetime < 0.0:  # Not a flare
                dist = (self.particles[i].position - bh_pos).norm()
                if dist < horizon:
                    # Aggregate momentum and mass for accurate post-kernel update
                    particle_mass = self.particles[i].mass
                    particle_momentum = self.particles[i].velocity * particle_mass
                    ti.atomic_add(self.bh_momentum_delta[None][0], particle_momentum[0])
                    ti.atomic_add(self.bh_momentum_delta[None][1], particle_momentum[1])
                    ti.atomic_add(self.bh_momentum_delta[None][2], particle_momentum[2])
                    ti.atomic_add(self.bh_mass_delta[None], particle_mass)
                    ti.atomic_add(self.bh_consumed_delta[None], 1)

                    # Consume particle
                    self.particles[i].active = 0

                    # Queue for flare spawning (atomic increment)
                    idx = ti.atomic_add(self.flare_queue_size[None], 1)
                    if idx < 1000:
                        self.flare_spawn_queue[idx] = i
    
    @ti.kernel
    def apply_accretion_results(self):
        """Apply aggregated mass and momentum updates to the black hole."""
        mass_delta = self.bh_mass_delta[None]
        if mass_delta > 0.0:
            bh_mass = self.bh_manager.bh[None].mass
            bh_velocity = self.bh_manager.bh[None].velocity
            momentum_delta = self.bh_momentum_delta[None]
            total_momentum = bh_velocity * bh_mass + momentum_delta
            new_mass = bh_mass + mass_delta
            new_velocity = total_momentum / new_mass
            self.bh_manager.bh[None].velocity = new_velocity
            self.bh_manager.bh[None].mass = new_mass
            self.bh_manager.bh[None].particles_consumed += self.bh_consumed_delta[None]
            self.bh_manager.bh[None].total_mass_accreted += mass_delta

        # Reset accumulators for next step
        self.bh_mass_delta[None] = 0.0
        self.bh_momentum_delta[None] = ti.Vector([0.0, 0.0, 0.0], dt=ti.f32)
        self.bh_consumed_delta[None] = 0

    @ti.kernel
    def update_flares(self):
        """Update lifetime of flare particles and deactivate expired ones."""
        for i in range(self.num_active[None]):
            if self.particles[i].active == 1 and self.particles[i].lifetime >= 0.0:
                self.particles[i].lifetime -= self.dt
                if self.particles[i].lifetime <= 0.0:
                    self.particles[i].active = 0
    
    def spawn_flares(self, flare_config):
        """
        Spawn flare particles for consumed particles.
        
        Args:
            flare_config: Dict with flare parameters
        """
        queue_size = self.flare_queue_size[None]
        # Cap to queue capacity
        if queue_size > 1000:
            queue_size = 1000
        if queue_size == 0:
            return

        flares_per_consumption = flare_config.get('flare_particles_per_consumption', 10)
        lifetime = flare_config.get('flare_lifetime', 0.5)

        # Reserve space on host and then spawn on device via kernel
        current_active = self.num_active[None]
        total_new = queue_size * flares_per_consumption
        if current_active + total_new > self.max_particles:
            # Cap new flares to available slots
            total_new = max(0, self.max_particles - current_active)
            # adjust queue_size to fit into available slots
            queue_size = total_new // flares_per_consumption

        if total_new <= 0:
            return

        # Call kernel to spawn all flares in-place reading consumed particle positions directly
        self._spawn_flares_kernel(current_active, queue_size, flares_per_consumption, lifetime)
        # Update active count
        self.num_active[None] = current_active + queue_size * flares_per_consumption
    
    @ti.kernel
    def _spawn_flares_kernel(self, start_idx: ti.i32, queue_size: ti.i32, flares_per: ti.i32, lifetime: ti.f32):
        """Spawn flares for each consumed particle in the queue.

        Reads consumed particle indices from `self.flare_spawn_queue` and spawns
        `flares_per` particles per consumed index starting at `start_idx`.
        """
        for q in range(queue_size):
            consumed_idx = self.flare_spawn_queue[q]
            base_pos = self.particles[consumed_idx].position
            for f in range(flares_per):
                out_idx = start_idx + q * flares_per + f
                # Random direction per-flare
                theta = ti.random() * 2.0 * 3.14159265
                phi = ti.acos(2.0 * ti.random() - 1.0)
                speed = 5.0 + ti.random() * 5.0
                dir_x = ti.sin(phi) * ti.cos(theta)
                dir_y = ti.sin(phi) * ti.sin(theta)
                dir_z = ti.cos(phi)
                self.particles[out_idx].position = base_pos
                self.particles[out_idx].velocity = ti.Vector([dir_x, dir_y, dir_z]) * speed
                self.particles[out_idx].mass = 0.1
                self.particles[out_idx].active = 1
                self.particles[out_idx].temperature = 10.0
                self.particles[out_idx].lifetime = lifetime

    def step(self, flare_config):
        """
        Advance simulation by one timestep using leapfrog integration.
        
        Args:
            flare_config: Configuration for flare particles
        """
        # Leapfrog integration
        self.compute_accelerations_and_integrate()
        
        # Update BH position from velocity (momentum conservation)
        self.update_bh_position()
        
        # Check accretion and spawn flares
        self.check_accretion()
        self.apply_accretion_results()
        self.bh_manager.update_radii_from_mass()
        self.spawn_flares(flare_config)
        
        # Update flare lifetimes
        self.update_flares()
        
        # Update UI stats
        self.update_active_count()
    
    @ti.kernel
    def compute_accelerations_and_integrate(self):
        """Leapfrog (velocity Verlet / kick-drift-kick) integration for energy conservation."""
        bh_pos = self.bh_manager.bh[None].position
        bh_mass = self.bh_manager.bh[None].mass
        eps = self.softening
        dt = self.dt * self.time_scale[None]
        drag = self.drag_coefficient
        
        # Leapfrog: kick (half velocity), drift (full position), kick (half velocity)
        # Step 1: Compute accelerations at current positions
        for i in range(self.num_active[None]):
            if self.particles[i].active == 1 and self.particles[i].lifetime < 0.0:
                a = ti.Vector([0.0, 0.0, 0.0])
                
                # Black hole gravity (always applied)
                r_vec = bh_pos - self.particles[i].position
                r = r_vec.norm() + eps
                a += self.G * bh_mass * r_vec / (r * r * r)
                
                # Particle-particle gravity (only when enabled for small N)
                if self.use_n2_field[None] == 1:
                    for j in range(self.num_active[None]):
                        if i != j and self.particles[j].active == 1 and self.particles[j].lifetime < 0.0:
                            r_vec_ij = self.particles[j].position - self.particles[i].position
                            r_ij = r_vec_ij.norm() + eps
                            a += self.G * self.particles[j].mass * r_vec_ij / (r_ij * r_ij * r_ij)
                
                # Store acceleration in k1_vel temporarily
                self.k1_vel[i] = a
        
        # Step 2: Kick (half velocity update)
        for i in range(self.num_active[None]):
            if self.particles[i].active == 1 and self.particles[i].lifetime < 0.0:
                self.particles[i].velocity += self.k1_vel[i] * (dt * 0.5)
        
        # Step 3: Drift (full position update with half-updated velocity)
        for i in range(self.num_active[None]):
            if self.particles[i].active == 1 and self.particles[i].lifetime < 0.0:
                self.particles[i].position += self.particles[i].velocity * dt
        
        # Step 4: Recompute accelerations at new positions
        for i in range(self.num_active[None]):
            if self.particles[i].active == 1 and self.particles[i].lifetime < 0.0:
                a = ti.Vector([0.0, 0.0, 0.0])
                
                # Black hole gravity
                r_vec = bh_pos - self.particles[i].position
                r = r_vec.norm() + eps
                a += self.G * bh_mass * r_vec / (r * r * r)
                
                # Particle-particle gravity
                if self.use_n2_field[None] == 1:
                    for j in range(self.num_active[None]):
                        if i != j and self.particles[j].active == 1 and self.particles[j].lifetime < 0.0:
                            r_vec_ij = self.particles[j].position - self.particles[i].position
                            r_ij = r_vec_ij.norm() + eps
                            a += self.G * self.particles[j].mass * r_vec_ij / (r_ij * r_ij * r_ij)
                
                # Store new acceleration
                self.k1_pos[i] = a
        
        # Step 5: Kick (second half velocity update)
        for i in range(self.num_active[None]):
            if self.particles[i].active == 1 and self.particles[i].lifetime < 0.0:
                self.particles[i].velocity += self.k1_pos[i] * (dt * 0.5)
                
                # Optional drag (only if enabled)
                if drag > 0.0:
                    self.particles[i].velocity *= (1.0 - drag * dt)
                
                # Update temperature based on velocity
                speed = self.particles[i].velocity.norm()
                self.particles[i].temperature = speed * 0.5
    
    def add_cluster_at(self, world_pos, count=500, velocity_scale=0.8):
        """
        Add a cluster of particles at a specific world position with proper orbital velocities.
        
        Args:
            world_pos: [x, y, z] world position
            count: Number of particles
            velocity_scale: Velocity scale multiplier
        """
        current = self.num_active[None]
        if current + count > self.max_particles:
            count = self.max_particles - current
            print(f"Warning: Particle limit reached. Adding {count} particles (max: {self.max_particles})")
        
        if count <= 0:
            print("Warning: Cannot add particles - pool full")
            return
        
        # Generate cluster around world_pos with small spread
        positions = np.random.randn(count, 3).astype(np.float32) * 0.5
        positions += np.array(world_pos, dtype=np.float32)
        
        # Calculate orbital velocities for each particle relative to BH
        bh_pos = self.bh_manager.bh[None].position.to_numpy()
        bh_mass = self.bh_manager.bh[None].mass
        
        velocities = np.zeros((count, 3), dtype=np.float32)
        for i in range(count):
            r_vec = positions[i] - bh_pos
            r = np.linalg.norm(r_vec) + 1e-6
            
            # Orbital velocity: v = sqrt(GM/r)
            v_orbital = np.sqrt(self.G * bh_mass / r) * velocity_scale
            
            # Tangent direction (perpendicular to radius)
            up = np.array([0.0, 1.0, 0.0])
            tangent = np.cross(r_vec, up)
            tangent_norm = np.linalg.norm(tangent) + 1e-6
            tangent = tangent / tangent_norm
            
            # Set orbital velocity + small randomness
            velocities[i] = tangent * v_orbital + np.random.randn(3).astype(np.float32) * 0.2
        
        print(f"Spawning {count} particles at {world_pos}")
        self._add_particles_kernel(current, positions, velocities, count)
        self.num_active[None] = current + count
    
    @ti.kernel
    def _add_particles_kernel(self, start_idx: ti.i32, pos: ti.types.ndarray(), 
                              vel: ti.types.ndarray(), count: ti.i32):
        """Add particles at runtime."""
        for i in range(count):
            idx = start_idx + i
            self.particles[idx].position = ti.Vector([pos[i, 0], pos[i, 1], pos[i, 2]])
            self.particles[idx].velocity = ti.Vector([vel[i, 0], vel[i, 1], vel[i, 2]])
            self.particles[idx].mass = 1.0
            self.particles[idx].active = 1
            self.particles[idx].temperature = 1.0
            self.particles[idx].lifetime = -1.0
    
    @ti.kernel
    def update_active_count(self):
        """Count active particles for UI display."""
        count = 0
        for i in range(self.num_active[None]):
            if self.particles[i].active == 1:
                count += 1
        self.active_count[None] = count
    
    @ti.kernel
    def compute_total_energy(self) -> ti.f32:
        """
        Compute total mechanical energy (kinetic + potential).
        E_total = Σ(½mv²) + Σ(-GMm/r)
        
        Returns:
            Total energy (scalar)
        """
        kinetic = 0.0
        potential = 0.0
        bh_pos = self.bh_manager.bh[None].position
        bh_mass = self.bh_manager.bh[None].mass
        eps = self.softening
        
        for i in range(self.num_active[None]):
            if self.particles[i].active == 1:
                # Kinetic energy: ½mv²
                v_sq = self.particles[i].velocity.dot(self.particles[i].velocity)
                kinetic += 0.5 * self.particles[i].mass * v_sq
                
                # Potential energy from black hole: -GMm/r
                r_vec = self.particles[i].position - bh_pos
                r = r_vec.norm() + eps
                potential += -self.G * bh_mass * self.particles[i].mass / r
                
                # Particle-particle potential (if N^2 enabled)
                if self.use_n2_field[None] == 1:
                    for j in range(i + 1, self.num_active[None]):  # Only upper triangle to avoid double counting
                        if self.particles[j].active == 1:
                            r_vec_ij = self.particles[j].position - self.particles[i].position
                            r_ij = r_vec_ij.norm() + eps
                            potential += -self.G * self.particles[i].mass * self.particles[j].mass / r_ij
        
        return kinetic + potential
    
    @ti.kernel
    def compute_angular_momentum_magnitude(self) -> ti.f32:
        """
        Compute magnitude of total angular momentum: |L| = |Σ(m·r×v)|
        
        Returns:
            Magnitude of total angular momentum
        """
        L_total = ti.Vector([0.0, 0.0, 0.0])
        bh_pos = self.bh_manager.bh[None].position
        
        for i in range(self.num_active[None]):
            if self.particles[i].active == 1:
                r = self.particles[i].position - bh_pos  # Position relative to BH
                v = self.particles[i].velocity
                m = self.particles[i].mass
                L_total += m * r.cross(v)  # L = m*(r × v)
        
        return L_total.norm()

