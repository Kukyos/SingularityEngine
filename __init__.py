# SingularityEngine
# GPU-Accelerated Black Hole Simulator

__version__ = "1.0.0"
__author__ = "SingularityEngine Team"

from .simulation.blackhole import BlackHoleManager
from .simulation.nbody import NBodySimulation
from .render.particles import ParticleRenderer
from .render.lensing import LensingRenderer
from .ui.camera import Camera
from .utils.io import FrameExporter

__all__ = [
    'BlackHoleManager',
    'NBodySimulation',
    'ParticleRenderer',
    'LensingRenderer',
    'Camera',
    'FrameExporter'
]
