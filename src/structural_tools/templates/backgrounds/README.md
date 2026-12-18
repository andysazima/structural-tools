# Calc-pad backgrounds

No backgrounds are committed to this repo: each user adds their own
letterhead or calc pad. A background is a PDF plus a YAML layout with the
same name:

    my_pad.pdf    the page drawn behind every page of the calc
    my_pad.yaml   margins and the text fields stamped on top of it

## Where to put them

`export-notebook` looks for a named background in, in order:

1. each folder in the `STRUCTURAL_TOOLS_BACKGROUNDS` environment variable
   (separate several with `:`, or `;` on Windows)
2. `~/.config/structural-tools/backgrounds/`
3. this folder (its contents are git-ignored, so this suits an editable install)

Or skip the lookup and pass a path: `export-notebook pdf calc.py -b path/to/my_pad.pdf`.

## Using one

    export-notebook pdf calc.py -b my_pad

or set it in the notebook's frontmatter:

    background: my_pad

## Writing the layout

Start from this and adjust:

```yaml
margins: {top: 1.0in, bottom: 0.75in, left: 0.75in, right: 0.75in}
font_size: small
fields:
  - text: "{project}"          # any frontmatter key; dotted for nesting
    at: [258, 39]              # pt from the page's top-left, y down
  - text: "{page} of {pages}"  # built-ins: {page}, {pages}, {date}
    at: [517, 50]
    width: 72
    align: center
```

To find coordinates, export with `--grid` to draw a labelled grid over the
page and read positions off it. A field is skipped when the frontmatter lacks
any of its placeholders. The full format is documented at the top of
`structural_tools/scripts/background.py`.
