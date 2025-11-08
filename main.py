"""
SingularityEngine - GPU-accelerated black hole and N-body simulation
Main application entry point with Taichi GUI and event loop.
"""
import taichi as ti
import numpy as np
import json
import argparse
import time
from pathlib import Path

# Import simulation components
from simulation.blackhole import BlackHoleManager
from simulation.nbody import NBodySimulation

# Import rendering components
from render.particles import ParticleRenderer
from render.lensing import LensingRenderer
from render.volumetric import VolumetricRenderer

# Import UI and utilities
from ui.camera import Camera
from utils.io import FrameExporter, ensure_output_directories


class SingularityEngine:
    """
    Main application class for black hole simulation and rendering.
    
    Manages:
    - Taichi initialization
    - Simulation state
    - Render pipeline
    - User input
    - Frame export
    """
    
    def __init__(self, config, args):
        """
        Initialize SingularityEngine.
        
        Args:
            config: Configuration dictionary
            args: Command-line arguments
        """
        self.config = config
        self.args = args
        
        # Get preset configuration
        preset = config['presets'].get(config.get('default_preset', 'MEDIUM'))
        if args.preset:
            preset = config['presets'].get(args.preset.upper(), preset)
        
        self.preset = preset
        self.resolution = tuple(preset['resolution'])
        
        # Initialize Taichi
        self._init_taichi()
        
        # Initialize simulation components
        particle_count = args.particles if args.particles else preset['particle_count']
        self.bh_manager = BlackHoleManager(config['blackhole'])
        self.simulation = NBodySimulation(
            config['physics'],
            self.bh_manager,
            max_particles=particle_count * 10  # Large pool for unlimited spawning + flares
        )
        
        # Initialize particles
        self.simulation.initialize_particles(particle_count, config['particles'])
        
        # Initialize rendering
        self.particle_renderer = ParticleRenderer(config['render'], self.resolution)
        self.particle_renderer.set_trail_length(preset.get('trail_length', 8))
        # Auto-tune renderer for particle count to avoid GPU stalls/crashes
        self.particle_renderer.tune_for_particle_count(particle_count, config['render'])
        self.lensing_renderer = LensingRenderer(self.resolution)
        self.volumetric_renderer = VolumetricRenderer(self.resolution)
        
        # Camera
        self.camera = Camera(config['render'])
        
        # Frame export
        self.exporter = FrameExporter(config['output'])
        ensure_output_directories()
        
        # UI state
        self.paused = False
        self.show_ui = True
        self.lensing_enabled = config['render'].get('enable_lensing', True)
        self.show_diagnostics = False  # Toggle with P key
        
        # Diagnostics tracking
        self.last_energy = 0.0
        self.initial_energy = 0.0
        self.energy_drift = 0.0
        self.angular_momentum = 0.0
        
        # Performance tracking
        self.fps = 0.0
        self.frame_time = 0.0
        self.last_time = time.time()
        
        # Key states
        self.keys = {}
        
        print("SingularityEngine initialized")
        print(f"Backend: {ti.cfg.arch}")
        print(f"Resolution: {self.resolution}")
        print(f"Particles: {particle_count}")
        print(f"Preset: {config.get('default_preset', 'MEDIUM')}")
    
    def _init_taichi(self):
        """Initialize Taichi with best available backend."""
        # Try CUDA first, fallback to CPU
        try:
            ti.init(arch=ti.cuda, device_memory_fraction=0.8)
            print("Using CUDA backend (GPU)")
        except:
            try:
                ti.init(arch=ti.vulkan)
                print("Using Vulkan backend (GPU)")
            except:
                ti.init(arch=ti.cpu)
                print("Using CPU backend (fallback)")
    
    def run(self):
        """Main application loop."""
        # Create Taichi GUI window
        window = ti.ui.Window("SingularityEngine - Black Hole Simulator", 
                              self.resolution, vsync=True)
        canvas = window.get_canvas()
        
        print("\n=== Controls ===")
        print("Space: Pause/Resume")
        print("Left Click: Spawn star cluster at mouse position")
        print("Right Click: Orbit camera")
        print("+/-: Increase/Decrease BH mass")
        print("A/D: Slow down / Speed up time")
        print("0: Reset time scale to 1.0x")
        print("L: Toggle gravitational lensing (visual only)")
        print("P: Toggle physics diagnostics (energy, momentum)")
        print("R: Start/Stop recording frames")
        print("Q/E: Move camera up/down")
        print("Mouse Scroll: Zoom")
        print("ESC: Quit")
        print("================\n")
        
        print("Entering main loop...")
        # Main render loop
        running = True
        frame_count = 0
        while running:
            frame_start = time.time()
            
            # Handle events
            running = self._handle_events(window)
            
            # Update simulation
            if not self.paused:
                self.simulation.step(self.config['particles'])
                frame_count += 1
                
                # Compute diagnostics if enabled
                if self.show_diagnostics:
                    current_energy = self.simulation.compute_total_energy()
                    self.angular_momentum = self.simulation.compute_angular_momentum_magnitude()
                    
                    # Track energy drift
                    if self.initial_energy != 0:
                        self.energy_drift = (current_energy - self.initial_energy) / abs(self.initial_energy)
                    else:
                        self.energy_drift = 0.0
                    
                    self.last_energy = current_energy
                    
                    # Print diagnostics every 1000 frames
                    if frame_count % 1000 == 0:
                        print(f"[Diagnostics] Energy: {current_energy:.2e}, Drift: {self.energy_drift*100:.4f}%, |L|: {self.angular_momentum:.2e}")
            
            # Render
            self._render(canvas)
            
            # Draw UI overlay
            if self.show_ui:
                self._draw_ui(window)
            
            # Export frame if recording
            if self.exporter.is_recording():
                img = self.particle_renderer.get_image()
                self.exporter.save_frame(img)
            
            # Update FPS
            frame_end = time.time()
            self.frame_time = frame_end - frame_start
            self.fps = 1.0 / (self.frame_time + 1e-6)
            
            # Show
            window.show()
    
    def _handle_events(self, window):
        """Handle user input events. Returns False if should quit."""
        # Keyboard
        if window.get_event(ti.ui.PRESS):
            if window.event.key == ti.ui.ESCAPE:
                return False
            elif window.event.key == ti.ui.SPACE:
                self.paused = not self.paused
                print(f"{'Paused' if self.paused else 'Resumed'}")
            elif window.event.key == 'l':
                self.lensing_enabled = self.lensing_renderer.toggle()
                print(f"Lensing: {'ON' if self.lensing_enabled else 'OFF'}")
            elif window.event.key == 'r':
                if self.exporter.is_recording():
                    self.exporter.stop_recording()
                else:
                    self.exporter.start_recording()
            elif window.event.key == '=':  # + key
                self.bh_manager.increase_mass(1000.0)
                print(f"BH mass: {self.bh_manager.get_mass():.0f}")
            elif window.event.key == '-':
                self.bh_manager.decrease_mass(1000.0)
                print(f"BH mass: {self.bh_manager.get_mass():.0f}")
            elif window.event.key == 'u':
                self.show_ui = not self.show_ui
            elif window.event.key == 'a':  # Slow down time
                self.simulation.time_scale[None] /= 1.5
                print(f"Time scale: {self.simulation.time_scale[None]:.2f}x")
            elif window.event.key == 'd':  # Speed up time
                self.simulation.time_scale[None] *= 1.5
                print(f"Time scale: {self.simulation.time_scale[None]:.2f}x")
            elif window.event.key == '0':  # Reset time scale
                self.simulation.time_scale[None] = 1.0
                print(f"Time scale: 1.0x (normal)")
            elif window.event.key == 'p':  # Toggle diagnostics
                self.show_diagnostics = not self.show_diagnostics
                if self.show_diagnostics:
                    # Compute initial energy for drift tracking
                    self.initial_energy = self.simulation.compute_total_energy()
                    self.last_energy = self.initial_energy
                    print("Physics diagnostics: ON")
                else:
                    print("Physics diagnostics: OFF")
        
        # Track key states for camera movement (removed WASD, keeping QE for up/down)
        for key in ['q', 'e']:
            if window.is_pressed(key):
                self.keys[key] = True
            else:
                self.keys[key] = False
        
        # Update camera from keys
        self.camera.handle_keyboard(self.keys)
        
        # Mouse
        mouse_pos = window.get_cursor_pos()
        mouse_screen = np.array([mouse_pos[0] * self.resolution[0], 
                                mouse_pos[1] * self.resolution[1]])
        
        # Left click: spawn particles
        if window.is_pressed(ti.ui.LMB):
            # Get world position
            ray_origin, ray_direction = self.camera.screen_to_world_ray(
                mouse_screen, self.resolution
            )
            # Intersect with orbital plane (y=0)
            plane_point = np.array([0.0, 0.0, 0.0])
            plane_normal = np.array([0.0, 1.0, 0.0])
            world_pos = self.camera.ray_plane_intersection(
                ray_origin, ray_direction, plane_point, plane_normal
            )
            if world_pos is not None:
                self.simulation.add_cluster_at(world_pos, count=500)
                print(f"Spawned cluster at {world_pos}")
        
        # Right click drag: orbit camera
        if window.is_pressed(ti.ui.RMB):
            self.camera.handle_mouse_drag(mouse_screen, button='left')
        else:
            self.camera.handle_mouse_release()
        
        # Mouse wheel: zoom (Taichi doesn't have direct wheel event, use up/down keys)
        if window.is_pressed('i'):  # Zoom in
            self.camera.handle_scroll(0.1)
        if window.is_pressed('o'):  # Zoom out
            self.camera.handle_scroll(-0.1)
        
        return True  # Continue running
    
    def _render(self, canvas):
        """
        Execute render pipeline.
        
        Args:
            canvas: Taichi UI canvas
        """
        # Get camera matrices
        aspect = self.resolution[0] / self.resolution[1]
        view_mat = self.camera.get_view_matrix()
        proj_mat = self.camera.get_projection_matrix(aspect)
        
        # Get black hole position
        bh_pos = self.bh_manager.get_position()
        
        # Render particles
        self.particle_renderer.render(
            self.simulation.particles,
            self.simulation.num_active[None],
            bh_pos,
            view_mat,
            proj_mat
        )
        
        # Apply gravitational lensing
        if self.lensing_enabled:
            # Get black hole screen position
            bh_screen = self.camera.world_to_screen(bh_pos, self.resolution)
            if bh_screen is not None:
                # Estimate screen-space radii
                horizon_radius = self.bh_manager.get_horizon_radius()
                photon_radius = self.bh_manager.get_photon_radius()
                
                # Project radius to screen space (rough approximation)
                test_point = bh_pos + np.array([horizon_radius, 0.0, 0.0])
                test_screen = self.camera.world_to_screen(test_point, self.resolution)
                if test_screen is not None:
                    horizon_screen = np.linalg.norm(test_screen - bh_screen)
                    photon_screen = horizon_screen * (photon_radius / horizon_radius)
                    
                    self.lensing_renderer.apply(
                        self.particle_renderer.color_buffer,
                        bh_screen,
                        horizon_screen,
                        photon_screen
                    )
        
        # Set canvas image
        canvas.set_image(self.particle_renderer.color_buffer)
    
    def _draw_ui(self, window):
        """
        Draw UI overlay with stats.
        
        Args:
            window: Taichi window
        """
        # Get stats
        bh_stats = self.bh_manager.get_stats()
        active_particles = self.simulation.active_count[None]
        
        # Format stats text
        stats_text = [
            f"FPS: {self.fps:.1f}",
            f"Particles: {active_particles}",
            f"BH Mass: {bh_stats['mass']:.0f}",
            f"Stars Eaten: {bh_stats['consumed']}",
            f"Time Scale: {self.simulation.time_scale[None]:.2f}x",
            f"Status: {'PAUSED' if self.paused else 'RUNNING'}",
            f"Lensing: {'ON' if self.lensing_enabled else 'OFF'} (BH gravity always active)",
            f"Recording: {'YES' if self.exporter.is_recording() else 'NO'}"
        ]
        
        # Add diagnostics if enabled
        if self.show_diagnostics:
            stats_text.extend([
                "",
                "=== Physics Diagnostics ===",
                f"Energy: {self.last_energy:.3e}",
                f"Energy Drift: {self.energy_drift*100:.4f}%",
                f"|L| (Ang. Mom.): {self.angular_momentum:.3e}"
            ])
        
        # Draw text (Taichi GUI text rendering is basic)
        # Note: Taichi's UI system has limited text support, so we print to console instead
        # In a production app, you'd use ImGui or overlay a custom UI
        
        # Print stats to console every 60 frames
        if int(time.time() * 60) % 60 == 0:
            status_line = (f"\rFPS: {self.fps:.1f} | Particles: {active_particles} | "
                          f"BH Mass: {bh_stats['mass']:.0f} | Eaten: {bh_stats['consumed']} | "
                          f"Time: {self.simulation.time_scale[None]:.2f}x")
            
            if self.show_diagnostics:
                status_line += f" | E: {self.last_energy:.2e} | ΔE: {self.energy_drift*100:.3f}%"
            
            print(status_line, end='', flush=True)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="SingularityEngine - Black Hole Simulator")
    parser.add_argument('--particles', type=int, help='Number of particles')
    parser.add_argument('--mode', type=str, default='particle', 
                       choices=['particle', 'disk'], 
                       help='Simulation mode')
    parser.add_argument('--preset', type=str, choices=['LOW', 'MEDIUM', 'HIGH'],
                       help='Quality preset')
    parser.add_argument('--config', type=str, default='config.json',
                       help='Path to config file')
    
    args = parser.parse_args()
    
    # Load configuration
    config_path = Path(args.config)
    if not config_path.exists():
        print(f"Error: Config file not found: {args.config}")
        return
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    # Override mode if specified
    if args.mode:
        config['physics']['mode'] = args.mode
    
    # Create and run engine
    engine = SingularityEngine(config, args)
    engine.run()


if __name__ == '__main__':
    main()
