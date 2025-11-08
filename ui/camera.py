"""
Camera controls for orbital navigation.
Mouse + keyboard controls for camera movement.
"""
import numpy as np
import math


class Camera:
    """
    Orbital camera with zoom, pan, and rotate controls.
    
    Controls:
    - Mouse drag: Orbit around target
    - Mouse wheel: Zoom in/out
    - WASD: Pan camera
    - Q/E: Roll (optional)
    """
    
    def __init__(self, config):
        """
        Initialize camera.
        
        Args:
            config: Render configuration dict
        """
        self.distance = config.get('camera_distance', 15.0)
        self.target = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        
        # Spherical coordinates (theta=azimuth, phi=elevation)
        self.theta = 0.0  # Horizontal angle
        self.phi = math.pi * 0.3  # Vertical angle (slightly above)
        
        # Camera parameters
        self.fov = config.get('fov', 60.0)
        self.near = 0.1
        self.far = 1000.0
        
        # Control sensitivity
        self.orbit_speed = 0.005
        self.zoom_speed = 0.1
        self.pan_speed = 0.05
        
        # Mouse state
        self.last_mouse_pos = None
        self.is_dragging = False
    
    def get_position(self):
        """
        Calculate camera position from spherical coordinates.
        
        Returns:
            Camera position [x, y, z]
        """
        x = self.target[0] + self.distance * math.cos(self.phi) * math.sin(self.theta)
        y = self.target[1] + self.distance * math.sin(self.phi)
        z = self.target[2] + self.distance * math.cos(self.phi) * math.cos(self.theta)
        return np.array([x, y, z], dtype=np.float32)
    
    def get_view_matrix(self):
        """
        Calculate view matrix (world to camera transform).
        
        Returns:
            4x4 view matrix as numpy array
        """
        eye = self.get_position()
        up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        
        # Look-at matrix construction
        forward = self.target - eye
        forward = forward / (np.linalg.norm(forward) + 1e-6)
        
        right = np.cross(forward, up)
        right = right / (np.linalg.norm(right) + 1e-6)
        
        up_corrected = np.cross(right, forward)
        
        # View matrix
        view = np.eye(4, dtype=np.float32)
        view[0, :3] = right
        view[1, :3] = up_corrected
        view[2, :3] = -forward
        view[:3, 3] = -np.array([
            np.dot(right, eye),
            np.dot(up_corrected, eye),
            np.dot(-forward, eye)
        ])
        
        return view
    
    def get_projection_matrix(self, aspect_ratio):
        """
        Calculate perspective projection matrix.
        
        Args:
            aspect_ratio: Width / height
            
        Returns:
            4x4 projection matrix as numpy array
        """
        fov_rad = math.radians(self.fov)
        tan_half_fov = math.tan(fov_rad / 2.0)
        
        proj = np.zeros((4, 4), dtype=np.float32)
        proj[0, 0] = 1.0 / (aspect_ratio * tan_half_fov)
        proj[1, 1] = 1.0 / tan_half_fov
        proj[2, 2] = -(self.far + self.near) / (self.far - self.near)
        proj[2, 3] = -(2.0 * self.far * self.near) / (self.far - self.near)
        proj[3, 2] = -1.0
        
        return proj
    
    def handle_mouse_drag(self, mouse_pos, button='left'):
        """
        Handle mouse drag for camera orbit.
        
        Args:
            mouse_pos: Current mouse position [x, y]
            button: Mouse button ('left' or 'right')
        """
        if self.last_mouse_pos is None:
            self.last_mouse_pos = mouse_pos
            return
        
        dx = mouse_pos[0] - self.last_mouse_pos[0]
        dy = mouse_pos[1] - self.last_mouse_pos[1]
        
        if button == 'left':
            # Orbit
            self.theta += dx * self.orbit_speed
            self.phi -= dy * self.orbit_speed
            
            # Clamp phi to avoid gimbal lock
            self.phi = max(0.01, min(math.pi - 0.01, self.phi))
        
        self.last_mouse_pos = mouse_pos
    
    def handle_mouse_release(self):
        """Handle mouse button release."""
        self.last_mouse_pos = None
    
    def handle_scroll(self, delta):
        """
        Handle mouse scroll for zoom.
        
        Args:
            delta: Scroll delta (positive = zoom in)
        """
        self.distance *= (1.0 - delta * self.zoom_speed)
        self.distance = max(1.0, min(100.0, self.distance))
    
    def handle_keyboard(self, keys):
        """
        Handle keyboard input for panning.
        
        Args:
            keys: Dictionary of key states {key: bool}
        """
        # Calculate camera right and forward vectors
        eye = self.get_position()
        forward = self.target - eye
        forward = forward / (np.linalg.norm(forward) + 1e-6)
        
        up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        right = np.cross(forward, up)
        right = right / (np.linalg.norm(right) + 1e-6)
        
        # WASD movement
        if keys.get('w', False):
            self.target += forward * self.pan_speed
        if keys.get('s', False):
            self.target -= forward * self.pan_speed
        if keys.get('a', False):
            self.target -= right * self.pan_speed
        if keys.get('d', False):
            self.target += right * self.pan_speed
        if keys.get('q', False):
            self.target[1] -= self.pan_speed
        if keys.get('e', False):
            self.target[1] += self.pan_speed
    
    def reset(self):
        """Reset camera to default position."""
        self.target = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.theta = 0.0
        self.phi = math.pi * 0.3
        self.distance = 15.0
    
    def world_to_screen(self, world_pos, resolution):
        """
        Convert world position to screen coordinates.
        
        Args:
            world_pos: World position [x, y, z]
            resolution: Screen resolution [width, height]
            
        Returns:
            Screen position [x, y] or None if behind camera
        """
        view = self.get_view_matrix()
        proj = self.get_projection_matrix(resolution[0] / resolution[1])
        
        # Transform to clip space
        pos4 = np.array([world_pos[0], world_pos[1], world_pos[2], 1.0])
        view_pos = view @ pos4
        clip_pos = proj @ view_pos
        
        # Check if behind camera
        if clip_pos[3] <= 0:
            return None
        
        # Perspective divide
        ndc = clip_pos[:2] / clip_pos[3]
        
        # NDC to screen
        screen_x = (ndc[0] + 1.0) * 0.5 * resolution[0]
        screen_y = (1.0 - ndc[1]) * 0.5 * resolution[1]
        
        return np.array([screen_x, screen_y])
    
    def screen_to_world_ray(self, screen_pos, resolution):
        """
        Get world-space ray from screen position (for mouse picking).
        
        Args:
            screen_pos: Screen position [x, y]
            resolution: Screen resolution [width, height]
            
        Returns:
            (ray_origin, ray_direction) in world space
        """
        # Screen to NDC
        ndc_x = (screen_pos[0] / resolution[0]) * 2.0 - 1.0
        ndc_y = 1.0 - (screen_pos[1] / resolution[1]) * 2.0
        
        # NDC to clip space
        clip = np.array([ndc_x, ndc_y, -1.0, 1.0])
        
        # Inverse projection
        proj = self.get_projection_matrix(resolution[0] / resolution[1])
        proj_inv = np.linalg.inv(proj)
        eye_coords = proj_inv @ clip
        eye_coords = np.array([eye_coords[0], eye_coords[1], -1.0, 0.0])
        
        # Inverse view
        view = self.get_view_matrix()
        view_inv = np.linalg.inv(view)
        world_coords = (view_inv @ eye_coords)[:3]
        
        ray_direction = world_coords / (np.linalg.norm(world_coords) + 1e-6)
        ray_origin = self.get_position()
        
        return ray_origin, ray_direction
    
    def ray_plane_intersection(self, ray_origin, ray_direction, plane_point, plane_normal):
        """
        Calculate ray-plane intersection for mouse picking.
        
        Args:
            ray_origin: Ray start point
            ray_direction: Ray direction (normalized)
            plane_point: Point on plane
            plane_normal: Plane normal (normalized)
            
        Returns:
            Intersection point or None if no intersection
        """
        denom = np.dot(plane_normal, ray_direction)
        if abs(denom) < 1e-6:
            return None
        
        t = np.dot(plane_point - ray_origin, plane_normal) / denom
        if t < 0:
            return None
        
        return ray_origin + ray_direction * t
