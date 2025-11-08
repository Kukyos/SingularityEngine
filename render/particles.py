"""
Particle rendering pipeline: splatting, trails, color mapping.
Converts particle data to visual output with temperature-based colors.
"""
import taichi as ti


@ti.data_oriented
class ParticleRenderer:
    """
    GPU-accelerated particle renderer with Gaussian splatting and trails.
    
    Features:
    - Point splatting with Gaussian falloff
    - Velocity-to-color temperature mapping (fast=blue, slow=red)
    - Emission boost near black hole
    - Trail rendering from previous positions
    """
    
    def __init__(self, config, resolution):
        """
        Initialize particle renderer.
        
        Args:
            config: Render configuration dict
            resolution: [width, height] tuple
        """
        self.config = config
        self.width, self.height = resolution
        
        # Render buffer (RGBA)
        self.color_buffer = ti.Vector.field(4, ti.f32, shape=(self.width, self.height))
        
        # Render parameters
        self.splat_radius = config.get('splat_radius', 2.0)
        self.emission_boost_dist = config.get('emission_boost_distance', 3.0)
        self.emission_boost_factor = config.get('emission_boost_factor', 5.0)
        self.enable_trails = config.get('enable_trails', True)
        
        # Background color
        bg = config.get('background_color', [0.0, 0.0, 0.05])
        self.bg_color = ti.Vector(bg + [1.0], dt=ti.f32)
        
        # Trail buffer (store last N positions per particle)
        self.trail_length = 8  # Will be set by preset
        self.trails = None
        self.trail_index = ti.field(ti.i32, shape=())
        
    def set_trail_length(self, length):
        """Set trail length and allocate trail buffer."""
        self.trail_length = length
        # Allocate trail buffer (max_particles x trail_length x 3)
        # This will be populated from particle positions each frame

    def tune_for_particle_count(self, particle_count: int, render_config: dict):
        """Auto-tune renderer settings for very high particle counts.

        Disables trails and reduces splat radius when particle counts are very
        large to avoid excessive fragment work. This keeps visual richness
        while preventing GPU OOM or stalls.
        """
        auto = render_config.get('auto_tune_for_high_particles', True)
        if not auto:
            return

        # Simple heuristic: for >50k particles, disable trails and shrink splat
        if particle_count > 50000:
            self.enable_trails = False
            self.splat_radius = max(1.0, self.splat_radius * 0.6)
        if particle_count > 100000:
            # Aggressive: further reduce radius
            self.splat_radius = max(0.8, self.splat_radius * 0.5)
    
    @ti.kernel
    def clear_buffer(self):
        """Clear color buffer to background color."""
        for i, j in self.color_buffer:
            self.color_buffer[i, j] = self.bg_color
    
    @ti.func
    def world_to_screen(self, pos: ti.template(), view_mat: ti.template(), 
                        proj_mat: ti.template()) -> ti.math.vec2:
        """
        Transform world position to screen coordinates.
        
        Args:
            pos: World position (3D)
            view_mat: View matrix (4x4)
            proj_mat: Projection matrix (4x4)
            
        Returns:
            Screen position [x, y] in pixel coordinates
        """
        # Transform to clip space
        pos4 = ti.Vector([pos[0], pos[1], pos[2], 1.0])
        view_pos = view_mat @ pos4
        clip_pos = proj_mat @ view_pos
        
        # Perspective divide
        ndc_x = clip_pos[0] / clip_pos[3]
        ndc_y = clip_pos[1] / clip_pos[3]
        
        # NDC to screen
        screen_x = (ndc_x + 1.0) * 0.5 * self.width
        screen_y = (1.0 - ndc_y) * 0.5 * self.height
        
        return ti.Vector([screen_x, screen_y])
    
    @ti.func
    def temperature_to_color(self, temp: ti.f32, seed: ti.f32) -> ti.math.vec3:
        """
        Map temperature (derived from velocity) to RGB color.
        
        Cool (slow) = red, Warm = yellow, Hot (fast) = blue/white
        
        Args:
            temp: Temperature value (0-10+)
            
        Returns:
            RGB color [r, g, b]
        """
        # Normalize temperature to [0,1]
        t = ti.min(ti.max(temp * 0.12, 0.0), 1.0)

        # Use seed to offset hue per-particle for pleasing color variation
        hue = (t * 0.66 + seed * 0.61803398875) % 1.0  # from red->blue range
        sat = 0.6 + 0.4 * (1.0 - t)  # cooler stars slightly more saturated
        val = 0.5 + 0.5 * t  # hotter stars brighter

        # Convert HSV -> RGB (simple fast implementation)
        h = hue * 6.0
        i = ti.floor(h)
        f = h - i
        p = val * (1.0 - sat)
        q = val * (1.0 - sat * f)
        r = ti.cast(0.0, ti.f32)
        g = ti.cast(0.0, ti.f32)
        b = ti.cast(0.0, ti.f32)
        ii = ti.cast(i, ti.i32) % 6
        if ii == 0:
            r, g, b = val, q, p
        elif ii == 1:
            r, g, b = q, val, p
        elif ii == 2:
            r, g, b = p, val, q
        elif ii == 3:
            r, g, b = p, q, val
        elif ii == 4:
            r, g, b = q, p, val
        else:
            r, g, b = val, p, q

        # Slightly desaturate overall to avoid too-bright colors
        desat = 0.92
        r = r * desat
        g = g * desat
        b = b * desat

        return ti.Vector([r, g, b])
    
    @ti.func
    def splat_gaussian(self, screen_pos: ti.math.vec2, color: ti.math.vec3, 
                       intensity: ti.f32, radius: ti.f32):
        """
        Splat a Gaussian blob at screen position.
        
        Args:
            screen_pos: Screen coordinates [x, y]
            color: RGB color
            intensity: Brightness multiplier
            radius: Splat radius in pixels
        """
        cx = ti.cast(screen_pos[0], ti.i32)
        cy = ti.cast(screen_pos[1], ti.i32)
        
        r = ti.cast(radius, ti.i32) + 1
        
        # Inner core splat
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                px = cx + dx
                py = cy + dy
                if 0 <= px < self.width and 0 <= py < self.height:
                    dist_sq = ti.cast(dx * dx + dy * dy, ti.f32)
                    falloff = ti.exp(-dist_sq / (radius * radius * 0.5))
                    contrib_r = color[0] * intensity * falloff
                    contrib_g = color[1] * intensity * falloff
                    contrib_b = color[2] * intensity * falloff
                    # Additive blending (atomic)
                    ti.atomic_add(self.color_buffer[px, py][0], contrib_r)
                    ti.atomic_add(self.color_buffer[px, py][1], contrib_g)
                    ti.atomic_add(self.color_buffer[px, py][2], contrib_b)

        # Soft outer glow (larger radius, low intensity)
        glow_radius = ti.cast(radius * 3.0, ti.i32)
        glow_intensity = intensity * 0.06
        for dx in range(-glow_radius, glow_radius + 1):
            for dy in range(-glow_radius, glow_radius + 1):
                px = cx + dx
                py = cy + dy
                if 0 <= px < self.width and 0 <= py < self.height:
                    dist_sq = ti.cast(dx * dx + dy * dy, ti.f32)
                    # softer falloff for glow
                    falloff = ti.exp(-dist_sq / (radius * radius * 4.0))
                    gi = glow_intensity * falloff
                    ti.atomic_add(self.color_buffer[px, py][0], color[0] * gi)
                    ti.atomic_add(self.color_buffer[px, py][1], color[1] * gi)
                    ti.atomic_add(self.color_buffer[px, py][2], color[2] * gi)
    
    @ti.kernel
    def render_particles(self, particles: ti.template(), num_particles: ti.i32,
                         bh_pos: ti.types.vector(3, ti.f32),
                         view_mat: ti.types.matrix(4, 4, ti.f32),
                         proj_mat: ti.types.matrix(4, 4, ti.f32)):
        """
        Render all active particles with splatting.
        
        Args:
            particles: Particle field
            num_particles: Number of particles to check
            bh_pos: Black hole position (for emission boost)
            view_mat: View matrix
            proj_mat: Projection matrix
        """
        for i in range(num_particles):
            if particles[i].active == 1:
                pos = particles[i].position
                temp = particles[i].temperature
                is_flare = particles[i].lifetime >= 0.0
                
                # Calculate emission boost based on distance to BH
                dist_to_bh = (pos - bh_pos).norm()
                emission = 1.0
                if dist_to_bh < self.emission_boost_dist:
                    boost = 1.0 - (dist_to_bh / self.emission_boost_dist)
                    emission = 1.0 + boost * self.emission_boost_factor
                
                # Flare particles are extra bright
                if is_flare:
                    emission *= 3.0
                    temp = 10.0  # Force hot color
                
                # Per-particle seed for hue variation (deterministic from index)
                seed = (ti.cast(i, ti.f32) * 0.1273) % 1.0
                # Get color from temperature + seed
                color = self.temperature_to_color(temp, seed)
                
                # Project to screen
                screen_pos = self.world_to_screen(pos, view_mat, proj_mat)
                
                # Splat (cap emission to avoid extreme brightness)
                emission = ti.min(emission, 6.0)
                radius = self.splat_radius
                if is_flare:
                    radius *= 1.6
                    emission *= 2.0
                
                self.splat_gaussian(screen_pos, color, emission, radius)
    
    @ti.kernel
    def tonemap_and_clamp(self):
        """Apply simple tonemap and clamp to [0, 1]."""
        for i, j in self.color_buffer:
            # Simple Reinhard tonemap
            rgb = ti.Vector([
                self.color_buffer[i, j][0],
                self.color_buffer[i, j][1],
                self.color_buffer[i, j][2]
            ])
            
            mapped = rgb / (rgb + 1.0)
            
            self.color_buffer[i, j][0] = ti.min(mapped[0], 1.0)
            self.color_buffer[i, j][1] = ti.min(mapped[1], 1.0)
            self.color_buffer[i, j][2] = ti.min(mapped[2], 1.0)
            self.color_buffer[i, j][3] = 1.0
    
    def render(self, particles, num_particles, bh_pos, view_mat, proj_mat):
        """
        Main render function.
        
        Args:
            particles: Particle field
            num_particles: Number of particles
            bh_pos: Black hole position
            view_mat: View matrix (numpy array)
            proj_mat: Projection matrix (numpy array)
        """
        self.clear_buffer()
        
        # Convert matrices to Taichi
        view_ti = ti.Matrix(view_mat, dt=ti.f32)
        proj_ti = ti.Matrix(proj_mat, dt=ti.f32)
        bh_pos_ti = ti.Vector(bh_pos, dt=ti.f32)
        
        # Render particles
        self.render_particles(particles, num_particles, bh_pos_ti, view_ti, proj_ti)
        
        # Tonemap
        self.tonemap_and_clamp()
    
    def get_image(self):
        """
        Get rendered image as numpy array.
        
        Returns:
            numpy array [height, width, 3] in range [0, 1]
        """
        img = self.color_buffer.to_numpy()
        return img[:, :, :3]
