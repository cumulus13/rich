from time import sleep

from rich.console import Console
from rich.spinner import Spinner
from rich.status import Status


def test_status():
    console = Console(
        color_system=None, width=80, legacy_windows=False, get_time=lambda: 0.0
    )
    status = Status("foo", console=console)
    assert status.console == console
    previous_status_renderable = status.renderable
    status.update(status="bar", spinner_style="red", speed=2.0)

    assert previous_status_renderable == status.renderable
    assert isinstance(status.renderable, Spinner)
    status.update(spinner="dots2")
    assert previous_status_renderable != status.renderable

    # TODO: Testing output is tricky with threads
    with status:
        sleep(0.2)


def test_renderable():
    console = Console(
        color_system=None, width=80, legacy_windows=False, get_time=lambda: 0.0
    )
    status = Status("foo", console=console)
    console.begin_capture()
    console.print(status)
    assert console.end_capture() == "⠋ foo\n"


def test_renderable_spinner_position_right():
    console = Console(
        color_system=None, width=80, legacy_windows=False, get_time=lambda: 0.0
    )
    status = Status("foo", console=console, spinner_position="right")
    console.begin_capture()
    console.print(status)
    assert console.end_capture() == "foo ⠋\n"


def test_update_spinner_position():
    console = Console(
        color_system=None, width=80, legacy_windows=False, get_time=lambda: 0.0
    )
    status = Status("foo", console=console)
    status.update(spinner_position="right")
    console.begin_capture()
    console.print(status)
    assert console.end_capture() == "foo ⠋\n"


def test_persist_default_leaves_nothing_behind():
    console = Console(color_system=None, width=80, legacy_windows=False)
    console.begin_capture()
    with console.status("AAA") as status:
        status.update("BBB")
    result = console.end_capture()
    assert "AAA" not in result
    assert "BBB" not in result


def test_persist_last_keeps_only_final_message():
    console = Console(color_system=None, width=80, legacy_windows=False)
    console.begin_capture()
    with console.status("AAA", persist="last") as status:
        status.update("BBB")
        status.update("CCC")
    result = console.end_capture()
    assert "AAA" not in result
    assert "BBB" not in result
    assert "CCC" in result


def test_persist_all_keeps_every_message():
    console = Console(color_system=None, width=80, legacy_windows=False)
    console.begin_capture()
    with console.status("AAA", persist="all") as status:
        status.update("BBB")
        status.update("CCC")
    result = console.end_capture()
    assert "AAA" in result
    assert "BBB" in result
    assert "CCC" in result
    # Each persisted message should appear on its own line, not stuck to a
    # frozen spinner frame.
    assert "AAA\n" in result
    assert "BBB\n" in result
    assert "CCC\n" in result


def test_persist_via_status_directly():
    console = Console(color_system=None, width=80, legacy_windows=False)
    status = Status("only message", console=console, persist="last")
    console.begin_capture()
    status.start()
    status.stop()
    result = console.end_capture()
    assert "only message" in result
