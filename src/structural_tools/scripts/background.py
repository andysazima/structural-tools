"""Calc-pad backgrounds: a PDF plus a YAML layout describing where text goes.

Backgrounds are not shipped with the package: each user supplies their own.
A background is a pair of files with the same stem, e.g.

    my_pad.pdf    the page drawn behind every page of the calc
    my_pad.yaml   margins and the fields stamped on top of it

Layout format (all coordinates in pt, measured from the page's TOP-LEFT
corner with y increasing DOWN; run `export-notebook -b <pad> --grid` to overlay a
labelled coordinate grid and read positions straight off the page):

    margins: {top: 1.42in, bottom: 0.45in, left: 0.75in, right: 0.42in}
    font_size: small            # default LaTeX size for every field
    fields:
      - text: "{project}"       # any frontmatter key, dotted for nesting
        at: [258, 39]
      - text: "{author.initials}"
        at: [467, 39]
      - text: "{page} of {pages}"
        at: [517, 50]
        width: 72               # optional: wrap in a box this wide...
        align: center           # ...aligned left | center | right
        size: footnotesize      # optional per-field size

Named backgrounds are looked up, in order, in:

    1. each folder in $STRUCTURAL_TOOLS_BACKGROUNDS (os.pathsep-separated)
    2. ~/.config/structural-tools/backgrounds/
    3. structural_tools/templates/backgrounds/ (git-ignored; handy for an
       editable install)

or pass a path to the PDF directly (`-b path/to/my_pad.pdf`).

Placeholders resolve against the notebook's YAML frontmatter. Built-ins:
`{page}`, `{pages}`, and `{date}` (today, unless frontmatter sets `date`).
A field whose placeholders aren't all present in the frontmatter is
skipped, so optional fields need no extra configuration. Frontmatter values
are LaTeX-escaped; literal text in the layout is passed through as LaTeX.
"""

from __future__ import annotations

import os
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml
from nbconvert.filters import escape_latex

BACKGROUND_DIR = Path(__file__).resolve().parents[1] / "templates" / "backgrounds"
USER_BACKGROUND_DIR = Path.home() / ".config" / "structural-tools" / "backgrounds"
BACKGROUND_DIRS_ENV = "STRUCTURAL_TOOLS_BACKGROUNDS"
# Plain pages unless a background is asked for, e.g. with
# `-b my_pad` or `background: my_pad` in frontmatter.
DEFAULT_BACKGROUND = "none"

_PLACEHOLDER = re.compile(r"\{([A-Za-z_][\w.]*)\}")
_ALIGN = {"left": r"\raggedright", "center": r"\centering", "right": r"\raggedleft"}
_BUILTINS = {"page": r"\thepage{}", "pages": r"\pageref*{LastPage}", "date": r"\today"}
_MARGIN_KEYS = {"top": "tmargin", "bottom": "bmargin", "left": "lmargin", "right": "rmargin"}


def background_dirs() -> list[Path]:
    """Folders searched for named backgrounds, highest priority first."""
    env = os.environ.get(BACKGROUND_DIRS_ENV, "")
    dirs = [Path(d).expanduser() for d in env.split(os.pathsep) if d.strip()]
    return [*dirs, USER_BACKGROUND_DIR, BACKGROUND_DIR]


def resolve_background(name_or_path: str) -> Path | None:
    """Find a background PDF by name (see `background_dirs`) or by path.
    Args:
        name_or_path: a background name (with or without .pdf), a path to a
            PDF, or "none" to disable the background.
    Returns:
        Path to the PDF, or None when disabled.
    """
    name_or_path = name_or_path.strip()
    if name_or_path.lower() == "none":
        return None
    # Named folders first: the export copies the PDF next to the notebook, and
    # that copy (which has no .yaml beside it) must not shadow the original.
    dirs = background_dirs()
    for candidate in (*(d / name_or_path for d in dirs), Path(name_or_path).expanduser()):
        pdf = candidate.with_suffix(".pdf")
        if pdf.is_file():
            return pdf.resolve()
    available = ", ".join(sorted({p.stem for d in dirs if d.is_dir() for p in d.glob("*.pdf")})) or "none installed"
    searched = ", ".join(str(d) for d in dirs)
    raise FileNotFoundError(
        f"background {name_or_path!r} not found (available: {available}). Put <name>.pdf and <name>.yaml "
        f"in one of: {searched}, or pass a path to the PDF."
    )


def _lookup(metadata: Mapping[str, Any], dotted: str) -> Any:
    """Value at a dotted path in nested mappings, or KeyError."""
    value: Any = metadata
    for part in dotted.split("."):
        if not isinstance(value, Mapping) or part not in value:
            raise KeyError(dotted)
        value = value[part]
    return value


def _fill(text: str, metadata: Mapping[str, Any]) -> str | None:
    """Substitute placeholders; None if any is missing from metadata."""

    def sub(match: re.Match[str]) -> str:
        key = match.group(1)
        try:
            return escape_latex(str(_lookup(metadata, key)))
        except KeyError:
            if key in _BUILTINS:
                return _BUILTINS[key]
            raise

    try:
        return _PLACEHOLDER.sub(sub, text)
    except KeyError:
        return None


def _field_latex(field: Mapping[str, Any], metadata: Mapping[str, Any], default_size: str) -> str | None:
    """One `\\put` command for a layout field, or None if it's skipped."""
    text = _fill(str(field["text"]), metadata)
    if text is None:
        return None
    x, y = field["at"]
    body = f"\\{field.get('size', default_size)} {text}"
    if "width" in field:
        align = _ALIGN[field.get("align", "left")]
        body = f"\\parbox{{{field['width']}pt}}{{{align}{body}}}"
    return f"\\put({x},{-y}){{{body}}}"


def build_calc_pad(pdf: Path | None, metadata: Mapping[str, Any], grid: bool = False) -> dict[str, Any] | None:
    """Everything the LaTeX template needs to draw the calc pad.
    Args:
        pdf: background PDF (its .yaml layout is read from alongside it),
            or None for no background.
        metadata: notebook metadata, i.e. the merged YAML frontmatter.
        grid: overlay a coordinate grid for positioning fields.
    Returns:
        A JSON-serializable dict stored in the notebook's metadata under
        `calc_pad`, or None when there's nothing to draw.
    """
    if pdf is None:
        return {"background": "", "geometry": "", "fields": [], "grid": True} if grid else None

    layout_path = pdf.with_suffix(".yaml")
    if layout_path.is_file():
        layout = yaml.safe_load(layout_path.read_text(encoding="utf-8")) or {}
    else:
        print(f"warning: no layout {layout_path} found; drawing {pdf.name} with no fields and default margins")
        layout = {}
    margins = layout.get("margins") or {}
    unknown = set(margins) - set(_MARGIN_KEYS)
    if unknown:
        raise ValueError(f"{layout_path.name}: unknown margin(s) {sorted(unknown)}; use {sorted(_MARGIN_KEYS)}")
    default_size = layout.get("font_size", "small")
    fields = [_field_latex(f, metadata, default_size) for f in layout.get("fields") or []]
    return {
        "background": pdf.name,
        "geometry": ",".join(f"{_MARGIN_KEYS[k]}={v}" for k, v in margins.items()),
        "fields": [f for f in fields if f is not None],
        "grid": grid,
    }
