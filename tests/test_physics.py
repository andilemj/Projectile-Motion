"""Checks of the physics model against known answers.

Three kinds of reference are used:

1. hand-computed closed-form values for the vacuum case;
2. the closed form itself, for the numerical integrator run with zero drag;
3. the analytic solution of a vertical launch with quadratic drag, which is
   the one drag case that has a closed form.
"""
import math

import pytest

from projectile_motion import physics
from projectile_motion.physics import Trajectory, drag_constant

LAUNCHES = [
    (100, 45, 9.81),
    (30, 60, 9.81),
    (5, 10, 1.62),
    (1000, 89, 24.79),
    (250, 1, 3.71),
    (0.5, 30, 500),
    (5000, 45, 0.62),
]


# ----------------------------------------------------------- vacuum closed form

def test_vacuum_matches_hand_computed_values():
    t = Trajectory(100, 45, 9.81)
    assert t.range == pytest.approx(10000 / 9.81)           # v^2 sin(90 deg) / g
    assert t.max_height == pytest.approx(5000 / 19.62)      # (v sin 45)^2 / 2g
    assert t.flight_time == pytest.approx(200 * math.sin(math.radians(45)) / 9.81)
    assert t.vx == pytest.approx(70.710678, rel=1e-7)
    assert t.vy == pytest.approx(70.710678, rel=1e-7)
    assert t.apex_x == pytest.approx(t.range / 2)
    assert t.impact_speed == 100


@pytest.mark.parametrize("v, angle, g", LAUNCHES)
def test_vacuum_path_starts_at_origin_and_lands_at_range(v, angle, g):
    t = Trajectory(v, angle, g)
    assert t.pos(0) == (0, 0)
    x, y = t.pos(t.flight_time)
    assert x == pytest.approx(t.range)
    assert y == pytest.approx(0, abs=1e-9 * max(1.0, t.max_height))
    assert t.pos(t.apex_time)[1] == pytest.approx(t.max_height)


def test_complementary_angles_give_the_same_range():
    assert Trajectory(80, 30, 9.81).range == pytest.approx(Trajectory(80, 60, 9.81).range)


# ------------------------------------------ integrator against the closed form

@pytest.mark.parametrize("v, angle, g", LAUNCHES)
def test_integrator_with_zero_drag_reproduces_closed_form(v, angle, g):
    exact = Trajectory(v, angle, g)
    numeric = Trajectory(v, angle, g, numeric=True)
    assert numeric.numeric and not exact.numeric
    assert numeric.range == pytest.approx(exact.range, rel=1e-9)
    assert numeric.max_height == pytest.approx(exact.max_height, rel=1e-9)
    assert numeric.flight_time == pytest.approx(exact.flight_time, rel=1e-9)
    assert numeric.apex_x == pytest.approx(exact.apex_x, rel=1e-9)
    assert numeric.apex_time == pytest.approx(exact.apex_time, rel=1e-9)
    assert numeric.impact_speed == pytest.approx(exact.impact_speed, rel=1e-9)
    for fraction in (0.0, 0.123, 0.5, 0.777, 1.0):
        when = fraction * exact.flight_time
        nx, ny = numeric.pos(when)
        ex, ey = exact.pos(when)
        assert nx == pytest.approx(ex, rel=1e-9, abs=1e-9 * exact.range)
        assert ny == pytest.approx(ey, rel=1e-9, abs=1e-9 * exact.max_height)


# --------------------------------- integrator against the analytic drag solution

@pytest.mark.parametrize("v, g, k", [
    (50, 9.81, 0.01),
    (300, 9.81, 0.002),
    (20, 1.62, 0.14),
    (1000, 24.79, 0.05),
    (5000, 9.81, 1),
    (5000, 0.01, 1),      # long, slow fall at terminal speed: needs the sqrt(g k) step bound
    (1, 500, 1e-4),
])
def test_vertical_launch_with_drag_matches_analytic_solution(v, g, k):
    """Straight up with quadratic drag has a closed form (terminal speed vt):

        height    = ln(1 + k v^2 / g) / (2 k)
        time up   = atan(v sqrt(k / g)) / sqrt(g k)
        time down = acosh(exp(k height)) / sqrt(g k)
        landing   = vt sqrt(1 - exp(-2 k height)),   vt = sqrt(g / k)
    """
    t = Trajectory(v, 90, g, drag=k)
    height = math.log(1 + k * v * v / g) / (2 * k)
    time_up = math.atan(v * math.sqrt(k / g)) / math.sqrt(g * k)
    time_down = math.acosh(math.exp(k * height)) / math.sqrt(g * k)
    landing = math.sqrt(g / k) * math.sqrt(1 - math.exp(-2 * k * height))
    assert t.max_height == pytest.approx(height, rel=1e-6)
    assert t.apex_time == pytest.approx(time_up, rel=1e-6)
    assert t.flight_time == pytest.approx(time_up + time_down, rel=1e-6)
    assert t.impact_speed == pytest.approx(landing, rel=1e-6)
    assert t.range == pytest.approx(0, abs=1e-9 * height)


# ------------------------------------------------------- behaviour of drag paths

@pytest.mark.parametrize("v, angle, g", LAUNCHES)
@pytest.mark.parametrize("k", [0.0005, 0.014, 0.14])
def test_drag_shortens_lowers_and_slows(v, angle, g, k):
    vacuum = Trajectory(v, angle, g)
    drag = Trajectory(v, angle, g, drag=k)
    assert 0 < drag.range < vacuum.range
    assert 0 < drag.max_height < vacuum.max_height
    assert 0 < drag.flight_time < vacuum.flight_time
    assert drag.impact_speed < v
    assert drag.apex_x > drag.range / 2          # the fall is steeper than the climb
    assert drag.pos(drag.flight_time) == pytest.approx((drag.range, 0), abs=1e-9)
    assert drag.pos(drag.apex_time)[1] == pytest.approx(drag.max_height)


def test_more_drag_means_less_range():
    ranges = [Trajectory(100, 45, 9.81, drag=k).range for k in (0, 0.001, 0.005, 0.02, 0.1, 1)]
    assert ranges == sorted(ranges, reverse=True)


def test_tiny_drag_approaches_the_vacuum_path():
    vacuum = Trajectory(100, 45, 9.81)
    nearly = Trajectory(100, 45, 9.81, drag=1e-9)
    assert nearly.range == pytest.approx(vacuum.range, rel=1e-5)
    assert nearly.max_height == pytest.approx(vacuum.max_height, rel=1e-5)


def test_landing_speed_never_exceeds_terminal_speed_after_a_long_fall():
    g, k = 9.81, 0.05
    terminal = math.sqrt(g / k)
    t = Trajectory(2000, 80, g, drag=k)
    assert t.impact_speed < terminal
    assert t.impact_speed == pytest.approx(terminal, rel=0.01)


def test_path_is_continuous_and_stays_above_ground():
    t = Trajectory(300, 35, 9.81, drag=0.01)
    previous_x = -1.0
    for i in range(501):
        x, y = t.pos(t.flight_time * i / 500)
        assert x > previous_x
        assert y >= -1e-9
        previous_x = x
    assert t.pos(-5) == t.pos(0)                          # clamped outside the flight
    assert t.pos(t.flight_time + 5) == t.pos(t.flight_time)


def test_result_does_not_depend_on_the_step_size(monkeypatch):
    coarse = Trajectory(400, 40, 9.81, drag=0.02)
    monkeypatch.setattr(physics, "STEPS_PER_FLIGHT", 4 * physics.STEPS_PER_FLIGHT)
    monkeypatch.setattr(physics, "DRAG_STEP", physics.DRAG_STEP / 4)
    fine = Trajectory(400, 40, 9.81, drag=0.02)
    assert len(fine._t) > 3 * len(coarse._t)
    assert coarse.range == pytest.approx(fine.range, rel=1e-7)
    assert coarse.max_height == pytest.approx(fine.max_height, rel=1e-7)
    assert coarse.flight_time == pytest.approx(fine.flight_time, rel=1e-7)


@pytest.mark.parametrize("v, angle, g, k", [
    (5000, 45, 9.81, 1),        # every input at the app's upper limit
    (5000, 89.999, 500, 1),
    (5000, 0.001, 0.01, 1),
    (0.001, 45, 500, 1),
    (5000, 45, 0.01, 1e-6),
])
def test_extreme_inputs_stay_finite_and_cheap(v, angle, g, k):
    t = Trajectory(v, angle, g, drag=k)
    for value in (t.range, t.max_height, t.flight_time, t.apex_x, t.impact_speed):
        assert math.isfinite(value) and value >= 0
    assert len(t._t) < 20000


# ----------------------------------------------------------------- other pieces

def test_vacuum_reference_of_a_drag_launch():
    drag = Trajectory(60, 30, 3.71, drag=0.02)
    reference = drag.vacuum()
    assert (reference.v, reference.angle, reference.g, reference.drag) == (60, 30, 3.71, 0)
    assert not reference.numeric
    assert reference.range == pytest.approx(Trajectory(60, 30, 3.71).range)


def test_drag_constant_of_a_football():
    # 0.43 kg, 0.22 m across, Cd 0.25, sea-level air: rho Cd A / 2m
    area = math.pi * 0.11 ** 2
    assert drag_constant(0.43, 0.22, 0.25) == pytest.approx(1.225 * 0.25 * area / 0.86)
    assert drag_constant(0.43, 0.22, 0.25) == pytest.approx(0.01354, rel=1e-3)
    assert drag_constant(1, 0.1, air_density=0) == 0


@pytest.mark.parametrize("kwargs", [
    dict(v=0, angle_deg=45, g=9.81),
    dict(v=-1, angle_deg=45, g=9.81),
    dict(v=10, angle_deg=0, g=9.81),
    dict(v=10, angle_deg=91, g=9.81),
    dict(v=10, angle_deg=45, g=0),
    dict(v=10, angle_deg=45, g=9.81, drag=-0.1),
    dict(v=float("inf"), angle_deg=45, g=9.81),
    dict(v=10, angle_deg=float("nan"), g=9.81),
])
def test_invalid_launches_are_rejected(kwargs):
    with pytest.raises(ValueError):
        Trajectory(**kwargs)


def test_invalid_drag_constant_inputs_are_rejected():
    with pytest.raises(ValueError):
        drag_constant(0, 0.1)
    with pytest.raises(ValueError):
        drag_constant(1, -0.1)
