"""
Gravitational lensing post-process effect.
Screen-space radial warping and photon ring rendering.
"""
import taichi as ti


@ti.data_oriented
class LensingRenderer:
    """
    Screen-space gravitational lensing effect.
    
    Simulates light bending around black hole by warping the rendered image
    radially around the black hole's screen position. Adds bright photon ring.
    """
    
    def __init__(self, resolution):
        """
        Initialize lensing renderer.
        
        Args:
            resolution: [width, height] tuple
        """
        self.width, self.height = resolution
        
        # Temporary buffer for lensing input
        self.source_buffer = ti.Vector.field(4, ti.f32, shape=(self.width, self.height))
        self.output_buffer = ti.Vector.field(4, ti.f32, shape=(self.width, self.height))
        
        self.enabled = True
        self.strength = 1.0  # Lensing strength multiplier
    
    @ti.func
    def sample_bilinear(self, x: ti.f32, y: ti.f32) -> ti.math.vec4:
        """
        Bilinear interpolation for smooth texture sampling.
        
        Args:
            x, y: Continuous coordinates
            
        Returns:
            Interpolated RGBA color
        """
        x0 = ti.cast(ti.floor(x), ti.i32)
        y0 = ti.cast(ti.floor(y), ti.i32)
        x1 = x0 + 1
        y1 = y0 + 1
        
        fx = x - ti.floor(x)
        fy = y - ti.floor(y)
        
        # Clamp coordinates
        x0 = ti.max(0, ti.min(x0, self.width - 1))
        x1 = ti.max(0, ti.min(x1, self.width - 1))
        y0 = ti.max(0, ti.min(y0, self.height - 1))
        y1 = ti.max(0, ti.min(y1, self.height - 1))
        
        # Sample four corners
        c00 = self.source_buffer[x0, y0]
        c10 = self.source_buffer[x1, y0]
        c01 = self.source_buffer[x0, y1]
        c11 = self.source_buffer[x1, y1]
        
        # Bilinear interpolation
        c0 = c00 * (1.0 - fx) + c10 * fx
        c1 = c01 * (1.0 - fx) + c11 * fx
        result = c0 * (1.0 - fy) + c1 * fy
        
        return result
    
    @ti.func
    def smoothstep(self, edge0: ti.f32, edge1: ti.f32, x: ti.f32) -> ti.f32:
        """Smooth interpolation function."""
        t = ti.max(0.0, ti.min(1.0, (x - edge0) / (edge1 - edge0)))
        return t * t * (3.0 - 2.0 * t)
    
    @ti.kernel
    def apply_lensing(self, bh_screen_x: ti.f32, bh_screen_y: ti.f32,
                      horizon_radius_screen: ti.f32, photon_radius_screen: ti.f32):
        """
        Apply gravitational lensing distortion.
        
        Warps pixels radially around the black hole position.
        Adds bright photon ring at photon sphere radius.
        
        Args:
            bh_screen_x, bh_screen_y: Black hole screen position
            horizon_radius_screen: Event horizon radius in screen pixels
            photon_radius_screen: Photon sphere radius in screen pixels
        """
        bh_pos = ti.Vector([bh_screen_x, bh_screen_y])
        
        for i, j in self.output_buffer:
            pixel_pos = ti.Vector([ti.cast(i, ti.f32), ti.cast(j, ti.f32)])
            offset = pixel_pos - bh_pos
            dist = offset.norm()
            
            # Initialize with black (event horizon is black)
            color = ti.Vector([0.0, 0.0, 0.0, 1.0])
            
            if dist > horizon_radius_screen:
                # Apply radial warp
                # Stronger warp closer to black hole
                warp_factor = (photon_radius_screen * 2.0) / (dist + 0.1)
                warp_factor = ti.min(warp_factor * self.strength, 5.0)
                
                # Radial distortion
                direction = offset / (dist + 1e-6)
                warped_dist = dist + warp_factor * horizon_radius_screen
                source_pos = bh_pos + direction * warped_dist
                
                # Sample from source buffer
                if 0 <= source_pos[0] < self.width and 0 <= source_pos[1] < self.height:
                    color = self.sample_bilinear(source_pos[0], source_pos[1])
                
                # Add photon ring glow
                ring_dist = ti.abs(dist - photon_radius_screen)
                ring_width = photon_radius_screen * 0.15
                if ring_dist < ring_width:
                    ring_intensity = self.smoothstep(ring_width, 0.0, ring_dist) * 0.8
                    # Orange/yellow photon ring
                    ring_color = ti.Vector([1.0, 0.7, 0.3])
                    color[0] += ring_color[0] * ring_intensity
                    color[1] += ring_color[1] * ring_intensity
                    color[2] += ring_color[2] * ring_intensity
            
            self.output_buffer[i, j] = color
    
    @ti.kernel
    def copy_to_source(self, source: ti.template()):
        """Copy input buffer to source buffer."""
        for i, j in self.source_buffer:
            self.source_buffer[i, j] = source[i, j]
    
    @ti.kernel
    def copy_from_output(self, dest: ti.template()):
        """Copy output buffer to destination."""
        for i, j in dest:
            dest[i, j] = self.output_buffer[i, j]
    
    def apply(self, color_buffer, bh_screen_pos, horizon_radius_screen, photon_radius_screen):
        """
        Apply lensing effect to color buffer.
        
        Args:
            color_buffer: Input/output color buffer (Taichi field)
            bh_screen_pos: [x, y] screen position of black hole
            horizon_radius_screen: Horizon radius in screen pixels
            photon_radius_screen: Photon sphere radius in screen pixels
        """
        if not self.enabled:
            return
        
        # Copy input to source
        self.copy_to_source(color_buffer)
        
        # Apply lensing
        self.apply_lensing(
            bh_screen_pos[0], bh_screen_pos[1],
            horizon_radius_screen, photon_radius_screen
        )
        
        # Copy result back
        self.copy_from_output(color_buffer)
    
    def toggle(self):
        """Toggle lensing effect on/off."""
        self.enabled = not self.enabled
        return self.enabled
    
    def set_strength(self, strength):
        """Set lensing strength multiplier."""
        self.strength = max(0.0, strength)
