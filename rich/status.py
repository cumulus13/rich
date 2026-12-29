from types import TracebackType
from typing import Literal, Optional, Type

from .console import Console, RenderableType
from .jupyter import JupyterMixin
from .live import Live
from .spinner import Spinner, SpinnerPosition
from .style import StyleType

PersistMode = Literal[False, "last", "all"]


class Status(JupyterMixin):
    """Displays a status indicator with a 'spinner' animation.

    Args:
        status (RenderableType): A status renderable (str or Text typically).
        console (Console, optional): Console instance to use, or None for global console. Defaults to None.
        spinner (str, optional): Name of spinner animation (see python -m rich.spinner). Defaults to "dots".
        spinner_style (StyleType, optional): Style of spinner. Defaults to "status.spinner".
        speed (float, optional): Speed factor for spinner animation. Defaults to 1.0.
        refresh_per_second (float, optional): Number of refreshes per second. Defaults to 12.5.
        spinner_position ("left" | "right", optional): Which side of the status text the
            spinner frame is rendered on. Defaults to "left".
        persist (False | "last" | "all", optional): Controls whether status text is left
            behind in the terminal, as a plain permanent line with no spinner, once it
            stops animating. False (the default) erases everything, matching prior
            behaviour. "last" leaves only the final status text (the one showing when
            the status stops) in the terminal. "all" leaves every distinct message
            passed to :meth:`update` (and the initial ``status``) as its own permanent
            line, building up a log of each step as the status progresses. Defaults to
            False.
    """

    def __init__(
        self,
        status: RenderableType,
        *,
        console: Optional[Console] = None,
        spinner: str = "dots",
        spinner_style: StyleType = "status.spinner",
        speed: float = 1.0,
        refresh_per_second: float = 12.5,
        spinner_position: SpinnerPosition = "left",
        persist: PersistMode = False,
    ):
        self.status = status
        self.spinner_style = spinner_style
        self.speed = speed
        self.persist = persist
        self._spinner = Spinner(
            spinner,
            text=status,
            style=spinner_style,
            speed=speed,
            spinner_position=spinner_position,
        )
        # The Live display itself is always transient: the spinner animation is
        # never left half-frozen on screen. Persistence (see `persist`) is handled
        # separately, by printing plain, spinner-free lines to the console.
        self._live = Live(
            self.renderable,
            console=console,
            refresh_per_second=refresh_per_second,
            transient=True,
        )

    @property
    def renderable(self) -> Spinner:
        return self._spinner

    @property
    def console(self) -> "Console":
        """Get the Console used by the Status objects."""
        return self._live.console

    def update(
        self,
        status: Optional[RenderableType] = None,
        *,
        spinner: Optional[str] = None,
        spinner_style: Optional[StyleType] = None,
        speed: Optional[float] = None,
        spinner_position: Optional[SpinnerPosition] = None,
    ) -> None:
        """Update status.

        Args:
            status (Optional[RenderableType], optional): New status renderable or None for no change. Defaults to None.
            spinner (Optional[str], optional): New spinner or None for no change. Defaults to None.
            spinner_style (Optional[StyleType], optional): New spinner style or None for no change. Defaults to None.
            speed (Optional[float], optional): Speed factor for spinner animation or None for no change. Defaults to None.
            spinner_position (Optional["left" | "right"], optional): Which side of the
                status text the spinner frame is rendered on, or None for no change. Defaults to None.
        """
        if status is not None:
            if self.persist == "all":
                # Commit the outgoing message to the terminal's scrollback, as a
                # plain line with no spinner, before replacing it.
                self.console.print(self.status)
            self.status = status
        if spinner_style is not None:
            self.spinner_style = spinner_style
        if speed is not None:
            self.speed = speed
        if spinner is not None:
            self._spinner = Spinner(
                spinner,
                text=self.status,
                style=self.spinner_style,
                speed=self.speed,
                spinner_position=spinner_position or self._spinner.spinner_position,
            )
            self._live.update(self.renderable, refresh=True)
        else:
            self._spinner.update(
                text=self.status,
                style=self.spinner_style,
                speed=self.speed,
                spinner_position=spinner_position,
            )

    def start(self) -> None:
        """Start the status animation."""
        self._live.start()

    # def stop(self) -> None:
    #     """Stop the spinner animation."""
    #     self._live.stop()
    #     if self.persist:
    #         # Leave the final message behind as a plain, non-animated line -
    #         # never a frozen spinner frame.
    #         self.console.print(self.status)

    def stop(self, persist: Optional["PersistMode"] = None) -> None:
        """Stop the spinner animation."""
        if not self._live.is_started:
            return
        self._live.stop()
        should_persist = self.persist if persist is None else persist
        if should_persist:
            # Leave the final message behind as a plain, non-animated line -
            # never a frozen spinner frame.
            self.console.print(self.status)

    def __rich__(self) -> RenderableType:
        return self.renderable

    def __enter__(self) -> "Status":
        self.start()
        return self

    def __exit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType],
    ) -> None:
        self.stop()


if __name__ == "__main__":  # pragma: no cover
    from time import sleep

    from .console import Console

    console = Console()
    with console.status("[magenta]Covid detector booting up") as status:
        sleep(3)
        console.log("Importing advanced AI")
        sleep(3)
        console.log("Advanced Covid AI Ready")
        sleep(3)
        status.update(status="[bold blue] Scanning for Covid", spinner="earth")
        sleep(3)
        console.log("Found 10,000,000,000 copies of Covid32.exe")
        sleep(3)
        status.update(
            status="[bold red]Moving Covid32.exe to Trash",
            spinner="bouncingBall",
            spinner_style="yellow",
        )
        sleep(5)
    console.print("[bold green]Covid deleted successfully")

    # persist="all" is an alternative to manual console.log() calls above:
    # it automatically leaves every status message behind as a permanent line.
    with console.status("[magenta]Restarting scan", persist="all") as status:
        sleep(2)
        status.update("[bold blue]Re-scanning for Covid")
        sleep(2)
        status.update("[bold green]All clear")
        sleep(2)
