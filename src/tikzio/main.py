import typer
import os
from watchdog.events import FileSystemEventHandler, FileSystemEvent
from watchdog.observers import Observer
import shutil
from typing import Annotated, Optional
from pathlib import Path
from tikzio.tikz import Document
from threading import Lock, Event, Thread

app = typer.Typer()

compilation_lock = Lock()
keep_compiling = True
compilation_waiting = Event()
valid_formats = ["pdf", "webp", "png"]


class Tool(FileSystemEventHandler):
    def __init__(
        self,
        document: Path,
        preamble: Optional[Path],
        outputs: dict[str, Path],
        preview: bool,
    ):
        self.document = document
        self.preamble = preamble
        self.outputs = outputs
        self.preview = preview

        self.paths = set()
        self.paths.add(document)
        if preamble is not None:
            self.paths.add(preamble)

        self.directories = set()
        for path in self.paths:
            self.directories.add(path.parent)

    def go(self):
        try:
            if not compilation_lock.acquire(blocking=False):
                return
            document = Document(self.document.read_text(), self.preamble)
            for format, output in self.outputs.items():
                if format == "pdf":
                    shutil.copy(document.compile(), output)
                elif format == "webp":
                    shutil.copy(document.compile_webp(), output)
                elif format == "png":
                    shutil.copy(document.compile_png(), output)
                else:
                    raise RuntimeError(f"Unknown format: {format}")
                if self.preview:
                    typer.launch(str(output))
            self.preview = False
        except Exception as e:
            typer.echo(f"Error: {e}", err=True)
        finally:
            compilation_lock.release()

    def loop(self):
        while keep_compiling:
            compilation_waiting.wait()
            compilation_waiting.clear()
            if not keep_compiling:
                break
            self.go()


class ToolHandler(FileSystemEventHandler):
    def __init__(self, paths: set[Path]):
        self.paths = paths

    def maybe_go(self, event: FileSystemEvent):
        src_path = event.src_path
        if isinstance(src_path, bytes):
            src_path = src_path.decode("utf-8")
        path = Path(src_path)
        for path_ in self.paths:
            if os.path.samefile(path, path_):
                compilation_waiting.set()
                break

    def on_modified(self, event: FileSystemEvent):
        self.maybe_go(event)

    def on_created(self, event: FileSystemEvent):
        self.maybe_go(event)

    def on_moved(self, event: FileSystemEvent):
        self.maybe_go(event)


@app.command()
def main(
    document: Annotated[Path, typer.Argument()],
    preamble: Annotated[Optional[Path], typer.Option("--preamble", "-r")] = None,
    output: Annotated[Optional[Path], typer.Option("--output", "-o")] = None,
    preview: Annotated[bool, typer.Option("--preview", "-p")] = False,
    continuous: Annotated[bool, typer.Option("--continuous", "-c")] = False,
    format: Annotated[
        str,
        typer.Option(
            "--format",
            "-f",
            help="Format(s) to compile to. Valid formats are: pdf, webp, png. Use comma to separate multiple formats.",
        ),
    ] = "pdf",
    all: Annotated[
        bool, typer.Option("--all", "-a", help="Compile all formats.")
    ] = False,
):
    global keep_compiling
    outputs = {}
    formats = format.split(",")
    if all and formats:
        raise typer.BadParameter("Cannot specify both --all and --format")
    if all:
        formats = valid_formats
    if any(format not in valid_formats for format in formats):
        raise typer.BadParameter(f"Invalid format: {format}")
    if len(formats) > 1:
        if output is not None:
            raise typer.BadParameter("Cannot specify both --output and --format/--all")
    elif len(formats) == 1 and output is not None:
        outputs[formats[0]] = output
    if not outputs:
        for f in formats:
            outputs[f] = document.with_suffix(f".{f}")

    tool = Tool(document, preamble, outputs, preview)
    if not continuous:
        tool.go()
        return

    compilation_waiting.set()
    tool_thread = Thread(target=tool.loop)
    tool_thread.start()

    handler = ToolHandler(tool.paths)
    observer = Observer()
    for directory in tool.directories:
        observer.schedule(handler, str(directory), recursive=True)
    observer.start()

    try:
        while observer.is_alive() and tool_thread.is_alive():
            observer.join(1)
            tool_thread.join(1)
    except KeyboardInterrupt:
        pass
    finally:
        keep_compiling = False
        compilation_waiting.set()
        observer.stop()
        observer.join()
        tool_thread.join()
