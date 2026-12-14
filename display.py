try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.text import Text

    _console = Console()
except ImportError:
    _console = None

try:
    import pyfiglet
except ImportError:
    pyfiglet = None


def clear_screen():
    if _console is not None:
        _console.clear()
    else:
        print("\n" * 3)


def show(message="", style=""):

    if _console is not None:
        _console.print(
            message, style=style, markup=False, highlight=False, soft_wrap=True
        )
    else:
        print(message)


def banner(title):
    if pyfiglet is not None:
        try:
            art = pyfiglet.figlet_format(title, font="small", width=100)
        except pyfiglet.FontNotFound:
            art = ""
        if art.strip():
            show(art.rstrip(), "bold cyan")
            return
    show(f"==={title}===", "bold cyan")


def panel(text, title="", style=""):
    if _console is not None:
        _console.print(Panel(Text(text), title=title, border_style=style or "none"))
    else:
        show(f"--- {title} ---" if title else "-" * 40)
        show(text)
        show("-" * 40)
