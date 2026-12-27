"""Projectile physics, with no GUI dependency.

Model
-----
A point mass launched from the origin over flat ground::

    dv/dt = -g * j  -  k * |v| * v

``k`` (units 1/m) is the quadratic-drag constant per unit mass,
``k = rho * Cd * A / (2 * m)``; :func:`drag_constant` computes it for a sphere.

* ``k == 0`` (vacuum) has a closed-form solution, which is used directly.
* ``k > 0`` has none, so the path is integrated numerically with the classical
  fourth-order Runge-Kutta method (RK4). The step never exceeds 1/1000 of the
  vacuum flight time, and is also held to 2% of the drag time-scale
  ``1 / (k|v| + sqrt(g k))``: ``k|v|`` resolves a fast launch while it is still
  decelerating hard, and ``sqrt(g k)``, the drag rate at terminal speed, keeps
  the step small through the slow part near the top.

The integrator is validated in ``tests/test_physics.py`` against the vacuum
closed form (drag set to zero) and against the analytic solution for a
vertical launch with quadratic drag.
"""
from __future__ import annotations

import math
from bisect import bisect_right

__all__ = ["Trajectory", "drag_constant", "SEA_LEVEL_AIR_DENSITY"]

SEA_LEVEL_AIR_DENSITY = 1.225  # kg/m^3 (ISA sea level, 15 degC)

STEPS_PER_FLIGHT = 1000  # step <= vacuum flight time / this
DRAG_STEP = 0.02         # step <= this fraction of 1 / (k|v| + sqrt(g k))
MAX_STEPS = 200_000      # safety net; a valid launch lands in far fewer


def drag_constant(mass, diameter, drag_coefficient=0.47,
                  air_density=SEA_LEVEL_AIR_DENSITY):
    """Drag constant k = rho * Cd * A / (2 m) of a sphere, in 1/m.

    ``mass`` in kg, ``diameter`` in m. The default ``drag_coefficient`` is the
    textbook value for a smooth sphere; real balls range from about 0.2 to 0.5.
    """
    if not (mass > 0 and diameter > 0 and drag_coefficient >= 0 and air_density >= 0):
        raise ValueError("mass and diameter must be positive; "
                         "drag_coefficient and air_density must not be negative")
    area = math.pi * (diameter / 2) ** 2
    return air_density * drag_coefficient * area / (2 * mass)


class Trajectory:
    """One launch: speed ``v`` (m/s), ``angle_deg`` above horizontal, gravity
    ``g`` (m/s^2) and drag constant ``drag`` (1/m, 0 for vacuum).

    Attributes: ``vx``, ``vy`` (launch velocity components), ``range``,
    ``max_height``, ``flight_time``, ``apex_time``, ``apex_x`` (distance at the
    highest point) and ``impact_speed``. :meth:`pos` gives the position at any
    time during the flight.

    ``numeric=True`` integrates numerically even when ``drag`` is zero; it
    exists so the integrator can be checked against the closed form.
    """

    def __init__(self, v, angle_deg, g, drag=0.0, numeric=False):
        for name, value in (("v", v), ("angle_deg", angle_deg), ("g", g), ("drag", drag)):
            if not math.isfinite(value):
                raise ValueError(f"{name} must be a finite number")
        if v <= 0:
            raise ValueError("v must be positive")
        if not 0 < angle_deg <= 90:
            raise ValueError("angle_deg must be above 0 and at most 90")
        if g <= 0:
            raise ValueError("g must be positive")
        if drag < 0:
            raise ValueError("drag must not be negative")

        self.v = v
        self.angle = angle_deg
        self.g = g
        self.drag = drag
        rad = math.radians(angle_deg)
        self.vx = v * math.cos(rad)
        self.vy = v * math.sin(rad)
        self.numeric = bool(numeric or drag > 0)

        if self.numeric:
            self._integrate()
        else:
            self.range = (v ** 2) * math.sin(2 * rad) / g
            self.max_height = self.vy ** 2 / (2 * g)
            self.flight_time = 2 * self.vy / g
            self.apex_time = self.vy / g
            self.apex_x = self.range / 2
            self.impact_speed = v

    def vacuum(self):
        """The same launch with no air: the closed-form reference path."""
        return Trajectory(self.v, self.angle, self.g)

    def pos(self, t):
        """Position (x, y) in metres at time t seconds."""
        if not self.numeric:
            return self.vx * t, self.vy * t - 0.5 * self.g * t * t
        ts = self._t
        t = min(max(t, 0.0), ts[-1])
        i = min(bisect_right(ts, t) - 1, len(ts) - 2)
        h = ts[i + 1] - ts[i]
        if h <= 0.0:
            return self._x[i + 1], self._y[i + 1]
        # Cubic Hermite between the two bracketing samples, using the stored
        # velocities as slopes: smooth, and as accurate as the samples.
        u = (t - ts[i]) / h
        h00 = (1 + 2 * u) * (1 - u) ** 2
        h10 = u * (1 - u) ** 2
        h01 = u * u * (3 - 2 * u)
        h11 = u * u * (u - 1)
        x = (h00 * self._x[i] + h10 * h * self._vx[i]
             + h01 * self._x[i + 1] + h11 * h * self._vx[i + 1])
        y = (h00 * self._y[i] + h10 * h * self._vy[i]
             + h01 * self._y[i + 1] + h11 * h * self._vy[i + 1])
        return x, y

    # ------------------------------------------------------------ integration

    def _step(self, state, dt):
        """One RK4 step of the state (x, y, vx, vy)."""
        g, k = self.g, self.drag
        x, y, vx, vy = state

        def accel(ux, uy):
            rate = k * math.hypot(ux, uy)
            return -rate * ux, -g - rate * uy

        ax1, ay1 = accel(vx, vy)
        vx2, vy2 = vx + 0.5 * dt * ax1, vy + 0.5 * dt * ay1
        ax2, ay2 = accel(vx2, vy2)
        vx3, vy3 = vx + 0.5 * dt * ax2, vy + 0.5 * dt * ay2
        ax3, ay3 = accel(vx3, vy3)
        vx4, vy4 = vx + dt * ax3, vy + dt * ay3
        ax4, ay4 = accel(vx4, vy4)
        return (x + dt * (vx + 2 * vx2 + 2 * vx3 + vx4) / 6,
                y + dt * (vy + 2 * vy2 + 2 * vy3 + vy4) / 6,
                vx + dt * (ax1 + 2 * ax2 + 2 * ax3 + ax4) / 6,
                vy + dt * (ay1 + 2 * ay2 + 2 * ay3 + ay4) / 6)

    def _crossing(self, state, dt, index):
        """Time within one step at which state[index] falls to zero.

        Bisection on the step length: state[index] is positive at 0 and not
        positive at dt, and falls steadily in between.
        """
        lo, hi = 0.0, dt
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if self._step(state, mid)[index] > 0.0:
                lo = mid
            else:
                hi = mid
        return hi

    def _integrate(self):
        k = self.drag
        dt_cap = (2 * self.vy / self.g) / STEPS_PER_FLIGHT
        terminal_rate = math.sqrt(self.g * k)
        state = (0.0, 0.0, self.vx, self.vy)
        t = 0.0
        times, states = [t], [state]
        apex_found = False

        while True:
            if len(times) > MAX_STEPS:
                raise RuntimeError("trajectory did not land within the step budget")
            rate = k * math.hypot(state[2], state[3]) + terminal_rate
            dt = min(dt_cap, DRAG_STEP / rate) if rate > 0 else dt_cap
            new = self._step(state, dt)

            if not apex_found and new[3] <= 0.0:
                # vertical speed passes through zero inside this step
                tau = self._crossing(state, dt, 3)
                top = self._step(state, tau)
                self.apex_time = t + tau
                self.apex_x = top[0]
                self.max_height = top[1]
                apex_found = True

            if apex_found and new[1] <= 0.0:
                # height passes through zero inside this step: land exactly there
                tau = self._crossing(state, dt, 1)
                x, _, vx, vy = self._step(state, tau)
                t += tau
                state = (x, 0.0, vx, vy)
                times.append(t)
                states.append(state)
                break

            t += dt
            state = new
            times.append(t)
            states.append(state)

        self.flight_time = t
        self.range = state[0]
        self.impact_speed = math.hypot(state[2], state[3])
        self._t = times
        self._x = [s[0] for s in states]
        self._y = [s[1] for s in states]
        self._vx = [s[2] for s in states]
        self._vy = [s[3] for s in states]
