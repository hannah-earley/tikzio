import tempfile
import shutil
import hashlib
import subprocess
from pathlib import Path
from tikzio.config import default_preamble
from tikzio.util import get_cache_dir, make_data_uri


def documentify(content: str = "") -> str:
    content = content.strip()
    if content:
        content += "\n"
    return f"\\begin{{document}}\n{content}\\end{{document}}"


def runcmd(*args: str, **kwargs):
    proc = subprocess.run(
        args, **kwargs, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Failed to compile:\n{proc.stdout.decode()}")


def runtex(*args: str, cwd: Path, tex: str = "pdflatex"):
    runcmd("texfot", tex, "-interaction=nonstopmode", "-halt-on-error", *args, cwd=cwd)


class Preamble:
    def __init__(self, preamble: str | None = None):
        if preamble is None:
            preamble = default_preamble
        self.preamble = preamble.strip()
        self.cache_key = hashlib.sha256(preamble.encode()).hexdigest()[:12]
        self.cache_file = get_cache_dir() / f"{self.cache_key}.fmt"

    def compile(self, force: bool = False):
        if self.cache_file.exists() and not force:
            self.cache_file.touch()
            return

        with tempfile.TemporaryDirectory() as tmpdir_:
            tmpdir = Path(tmpdir_)
            (tmpdir / "preamble.tex").write_text(self.preamble + "\n" + documentify())
            runtex("-ini", "&pdflatex", "mylatexformat.ltx", "preamble", cwd=tmpdir)
            shutil.move(tmpdir / "mylatexformat.fmt", self.cache_file)


class Document:
    def __init__(self, content: str, preamble: Preamble | str | Path | None = None):
        if preamble is None:
            preamble = Preamble()
        elif isinstance(preamble, Path):
            preamble = Preamble(preamble.read_text())
        elif isinstance(preamble, str):
            preamble = Preamble(preamble)
        self.preamble = preamble
        self.content = content.strip()
        self.cache_key = f"{self.preamble.cache_key}-{hashlib.sha256(content.encode()).hexdigest()[:12]}"
        self.cache_file_base = get_cache_dir() / self.cache_key
        self.cache_file = get_cache_dir() / f"{self.cache_key}.pdf"
        self.cache_file_png = get_cache_dir() / f"{self.cache_key}.png"
        self.cache_file_webp = get_cache_dir() / f"{self.cache_key}.webp"

    def compile(self, force: bool = False) -> Path:
        if self.cache_file.exists() and not force:
            self.cache_file.touch()
            return self.cache_file

        self.preamble.compile(force=force)
        with tempfile.TemporaryDirectory() as tmpdir_:
            tmpdir = Path(tmpdir_)
            (tmpdir / "document.tex").write_text(documentify(self.content))
            shutil.copy(self.preamble.cache_file, tmpdir / "mylatexformat.fmt")
            runtex("-ini", "&mylatexformat", "document", cwd=tmpdir)
            shutil.move(tmpdir / "document.pdf", self.cache_file)

        return self.cache_file

    def compile_png(self, force: bool = False) -> Path:
        if self.cache_file_png.exists() and not force:
            self.cache_file_png.touch()
            return self.cache_file_png
        self.compile(force=force)

        runcmd(
            "pdftocairo",
            "-png",
            "-transp",
            "-r",
            "720",
            "-singlefile",
            str(self.cache_file),
            str(self.cache_file_base),
        )

        return self.cache_file_png

    def compile_webp(self, force: bool = False) -> Path:
        if self.cache_file_webp.exists() and not force:
            self.cache_file_webp.touch()
            return self.cache_file_webp
        self.compile_png(force=force)

        runcmd(
            "cwebp",
            "-lossless",
            str(self.cache_file_png),
            "-o",
            str(self.cache_file_webp),
        )

        return self.cache_file_webp

    def data_uri(self, force: bool = False) -> str:
        self.compile_webp(force=force)
        return make_data_uri(self.cache_file_webp, "image/webp")
