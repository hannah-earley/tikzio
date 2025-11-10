# TikZio

TikZio is a tool to efficiently render small tex documents, often tikz diagrams. To do so, it precompiles the preambles (as custom latex formats).

## Dependencies

- `uv`
- `pdflatex`, `texfot`
- `pdftocairo` (for png compilation)
- `cwebp` (for webp compilation)

## Installation

`make install`

## Usage

```
 Usage: tikzio [OPTIONS] DOCUMENT

╭─ Arguments ────────────────────────────────────────────────────────────────────────────────────────────────╮
│ *    document      PATH  [required]                                                                        │
╰────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Options ──────────────────────────────────────────────────────────────────────────────────────────────────╮
│ --preamble            -r      PATH                                                                         │
│ --output              -o      PATH                                                                         │
│ --preview             -p                                                                                   │
│ --continuous          -c                                                                                   │
│ --format              -f      TEXT  Format(s) to compile to. Valid formats are: pdf, webp, png. Use comma  │
│                                     to separate multiple formats.                                          │
│                                     [default: pdf]                                                         │
│ --all                 -a            Compile all formats.                                                   │
│ --install-completion                Install completion for the current shell.                              │
│ --show-completion                   Show completion for the current shell, to copy it or customize the     │
│                                     installation.                                                          │
│ --help                              Show this message and exit.                                            │
╰────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```