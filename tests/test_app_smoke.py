"""Opens the real window and drives it. Skipped where Tkinter or a display is
missing (for example on a headless CI runner), so it mostly runs locally.
"""
import time
import traceback

import pytest

tk = pytest.importorskip("tkinter")


@pytest.fixture
def app():
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        pytest.skip(f"no display for Tk: {exc}")
    from projectile_motion.app import ProjectileApp

    errors = []
    root.report_callback_exception = (
        lambda *exc: errors.append("".join(traceback.format_exception(*exc))))
    application = ProjectileApp(root)
    root.update()
    yield application
    root.update()
    root.destroy()
    assert not errors, errors[0]


def fly(application, timeout=8.0):
    """Let the launch animation run to its end."""
    end = time.time() + timeout
    application.root.update()
    while application.anim is not None and time.time() < end:
        application.root.update()
        time.sleep(0.005)
    application.root.update()
    assert application.anim is None, "animation did not finish"


def test_vacuum_launch_shows_closed_form_results(app):
    app.launch()
    fly(app)
    assert app.res_range.get() == "1,019.37 m"
    assert app.res_height.get() == "254.84 m"
    assert app.res_time.get() == "14.42 s"
    assert app.res_vacuum.get() == "—"
    assert app.live_x.get() == "1,019.37 m"
    assert app.flight_title.get() == "FLIGHT  ·  4.0× REAL TIME"   # 14.42 s shown in 3.6 s
    assert app.reference is None


def test_drag_launch_shows_the_vacuum_comparison(app):
    app.drag.set("0.005")
    app.launch()
    fly(app)
    assert app.reference is not None
    assert app.res_vacuum.get() == "1,019.37 m"
    assert app.active.range < app.reference.range
    assert float(app.res_range.get().split()[0].replace(",", "")) == pytest.approx(
        app.active.range, abs=0.01)


def test_slider_stretches_to_show_a_typed_value_beyond_its_span(app):
    app.velocity.set("3000")
    app.launch()
    assert float(app.scale_v.get()) == 3000
    assert float(app.scale_v.cget("to")) == 3000
    app.velocity.set("120")
    app.launch()
    assert float(app.scale_v.cget("to")) == 1000
    fly(app)


def test_slider_drag_replaces_the_active_path_instead_of_stacking(app):
    app.keep_paths.set(True)
    app.launch()
    app.drag.set("0.01")
    app.launch()
    kept = len(app.trajectories)
    for value in ("0.02", "0.03", "0.04"):
        app._on_drag_slider(value)
    assert len(app.trajectories) == kept
    assert app.active.drag == 0.04
    fly(app)


def test_invalid_drag_is_refused_without_a_new_launch(app):
    app.launch()
    before = app.active
    app.drag.set("2")           # above the limit
    app.launch(show_errors=False)
    app.drag.set("lots")
    app.launch(show_errors=False)
    assert app.active is before
    fly(app)


def test_clear_resets_everything(app):
    app.drag.set("0.02")
    app.launch()
    app.clear_plot()
    assert app.active is None and app.reference is None and not app.trajectories
    assert app.res_range.get() == app.res_vacuum.get() == "—"
    assert app.flight_title.get() == "FLIGHT"
