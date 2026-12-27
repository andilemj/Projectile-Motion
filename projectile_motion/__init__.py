"""Projectile motion: a physics model and a Tkinter visualizer.

The physics (:mod:`projectile_motion.physics`) imports without Tkinter, so it
can be used and tested on its own. The window lives in
:mod:`projectile_motion.app`.
"""
from .physics import SEA_LEVEL_AIR_DENSITY, Trajectory, drag_constant

__all__ = ["Trajectory", "drag_constant", "SEA_LEVEL_AIR_DENSITY"]
__version__ = "0.2.0"
