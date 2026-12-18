import argparse
import subprocess
import time
from pathlib import Path
import os

# from importlib.resources import as_file, files
import shutil
import nbformat
import yaml
import re
import json

from structural_tools.scripts.background import DEFAULT_BACKGROUND, build_calc_pad, resolve_background


# point nbconvert at your package templates
TEMPLATE_DIR = Path(__file__).resolve().parents[1] / "templates"


def extract_yaml_frontmatter(cell_source: str):
    """
    Extract YAML frontmatter from a markdown cell.
    Returns dict or empty dict if none found.
    """
    match = re.match(r"^\s*---\r?\n(.*?)\r?\n---\s*", cell_source, re.DOTALL)
    if not match:
        return {}

    meta = yaml.safe_load(match.group(1)) or {}
    # YAML turns e.g. `date: 2026-11-04` into a date object; notebook
    # metadata must be JSON, so stringify anything that isn't.
    return json.loads(json.dumps(meta, default=str))


def apply_calc_pad(nb: nbformat.NotebookNode, notebook_path: Path, background: str | None, grid: bool) -> None:
    """Store the calc-pad layout in the notebook metadata for the template.
    The background is chosen by --background, else the frontmatter's
    `background:` key, else none (plain pages). Its PDF is copied next to
    the notebook so LaTeX can find it.
    """
    pdf = resolve_background(background or nb.metadata.get("background") or DEFAULT_BACKGROUND)
    calc_pad = build_calc_pad(pdf, nb.metadata, grid=grid)
    if calc_pad is None:
        nb.metadata.pop("calc_pad", None)
    else:
        nb.metadata["calc_pad"] = calc_pad
    if pdf is not None:
        destination = notebook_path.resolve().parent / pdf.name
        if destination != pdf:
            shutil.copy(pdf, destination)


def run_jupytext(python_file_path: Path) -> None:
    print(f"Converting {python_file_path} to a Jupyter Notebook with Jupytext\n")

    if not python_file_path.exists():
        raise FileNotFoundError(f"Notebook not found: {python_file_path}")

    cmd = [
        "jupytext",
        "--to",
        "notebook",
        str(python_file_path),
    ]

    start = time.perf_counter()

    subprocess.run(
        cmd,
        check=True,
    )

    elapsed = time.perf_counter() - start
    print(f"\nCompleted in {elapsed:.1f} sec\n")


def run_nbconvert(output_type: str, notebook_path: Path, template: str, generate_new_images: bool) -> None:
    print(f"Exporting {notebook_path} to {output_type} with the {template} template\n")

    if not notebook_path.exists():
        raise FileNotFoundError(f"Notebook not found: {notebook_path}")

    env = os.environ.copy()
    env["CALC_ID"] = notebook_path.stem
    env["CALC_PATH"] = str(notebook_path.resolve())
    env["NBCONVERT"] = "1"
    env["GENERATE_NEW_IMAGES"] = "1" if generate_new_images else "0"

    cmd = [
        "jupyter",
        "nbconvert",
        "--no-input",
        "--execute",
        "--to",
        output_type,
        f"--template={template}",
        f"--TemplateExporter.extra_template_basedirs={str(TEMPLATE_DIR)}",
        # lets templates `include` shared files in TEMPLATE_DIR (e.g. fonts.tex.j2)
        f"--TemplateExporter.extra_template_paths={str(TEMPLATE_DIR)}",
        str(notebook_path),
    ]

    start = time.perf_counter()

    subprocess.run(
        cmd,
        env=env,
        check=True,
    )

    elapsed = time.perf_counter() - start
    print(f"\nCompleted in {elapsed:.1f} sec\n")


def main():
    parser = argparse.ArgumentParser(
        prog="export-notebook",
        description="Run jupyter nbconvert on a notebook with structural_tools wrapper.",
    )

    parser.add_argument(
        "output_type",
        choices=["pdf", "latex"],
        help="Output format (pdf, html, markdown, etc.)",
    )

    parser.add_argument(
        "notebooks",
        nargs="+",
        help="Notebook name without .ipynb extension",
    )

    parser.add_argument(
        "-g",
        "--generate-new-images",
        action="store_true",
        help="Generate new images for the PDF creation.",
    )

    parser.add_argument(
        "-t",
        "--template",
        default="latex-article",
        choices=["latex-article", "latex-report"],
        help="Name of the template to use",
    )

    parser.add_argument(
        "-b",
        "--background",
        default=None,
        help=(
            "Background calc pad: a name found in $STRUCTURAL_TOOLS_BACKGROUNDS or "
            "~/.config/structural-tools/backgrounds, a path to a PDF (with a same-named .yaml layout "
            "beside it), or 'none'. Overrides the frontmatter's "
            f"`background:` key. Default: {DEFAULT_BACKGROUND}"
        ),
    )

    parser.add_argument(
        "--grid",
        action="store_true",
        help="Overlay a labelled coordinate grid for positioning fields in a background's .yaml layout.",
    )

    args = parser.parse_args()

    notebook_paths: list[Path] = []
    for notebook in args.notebooks:
        notebook = Path(notebook)
        if notebook.suffix == ".py":
            run_jupytext(notebook)

        notebook_paths.append(notebook.with_suffix(".ipynb"))

    for notebook_path in notebook_paths:
        nb = nbformat.read(notebook_path, as_version=4)

        for cell in nb.cells:
            if cell.cell_type in {"raw", "markdown"}:
                meta = extract_yaml_frontmatter(cell.source)
                if meta:
                    # merge into notebook metadata
                    nb.metadata.update(meta)
                    break  # usually only one frontmatter block
        apply_calc_pad(nb, notebook_path, args.background, args.grid)
        with open(notebook_path, "w", encoding="utf-8") as f:
            nbformat.write(nb, f)

        run_nbconvert(args.output_type, notebook_path, args.template, args.generate_new_images)


if __name__ == "__main__":
    main()
