from pathlib import Path
import base64
import typer
import mimetypes


def get_app_dir() -> Path:
    path = Path(typer.get_app_dir("tikzio"))
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_cache_dir() -> Path:
    path = get_app_dir() / "cache"
    path.mkdir(parents=True, exist_ok=True)
    return path


def make_data_uri(data: bytes | Path, mime_type: str | None = None) -> str:
    if isinstance(data, Path):
        data = data.read_bytes()
        if mime_type is None:
            assert isinstance(data, Path)
            mime_type = mimetypes.guess_type(data)[0]
    if mime_type is None:
        raise ValueError("MIME type not provided and could not be guessed")
    return f"data:{mime_type};base64,{base64.b64encode(data).decode()}"
