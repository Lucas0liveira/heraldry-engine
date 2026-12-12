# Heraldry Engine

Parse **blazon**, the formal language used to describe coats of arms (e.g.
"Azure, a bend Or"), and draw the arms. Later: check the rules of heraldry
and turn a drawing back into blazon.

This repository is the **starter**: type a simple blazon and see the shield
drawn.

## Run it

Requirements: Python 3.10+ and `make`.

```sh
make install   # pip install -r requirements.txt (FastAPI, uvicorn, pytest, httpx)
make run       # serves the page at http://127.0.0.1:8003
make test      # runs the test suite
```

If your Python command is not `python` (for example `python3` or `py`), pass
it to make: `make test PYTHON=python3`. Everything works offline.

## What works now

- **Parser** (`engine/blazon.py`): a hand-written parser for a small subset
  of blazon, case-insensitive, with an optional final full stop:

  ```
  blazon   := tincture [ "," ("a" | "an") ordinary tincture ]
  ordinary := bend | fess | pale | chevron | cross | saltire | chief
  tincture := or | argent | azure | gules | vert | sable | purpure
  ```

  Invalid blazon raises `BlazonError` with a message and the character
  position, e.g. *Unknown or unsupported ordinary 'lion'. Ordinaries: bend,
  chevron, … (charges are not supported yet)*. Field divisions, quartering and
  furs are recognised just enough to say they are not supported yet.
- **Renderer** (`engine/render.py`): SVG of a heater-shaped shield with the
  field and the ordinary in its tincture, all drawn in code and clipped to the
  shield outline.
- **API** (`app/main.py`): `GET /api/render?blazon=Gules, a chevron Argent`
  returns the parsed arms and the SVG, or a 400 with the error and its
  position.
- **Page** (`web/`): a text box; the shield updates as you type; parse errors
  are shown with a marker under the offending word, and the last valid shield
  is faded.
- **Tests** (`tests/`): every supported form parses, invalid blazon is
  rejected with a clear error at the right position, and rendering returns
  valid SVG.

The rule of tincture is not checked yet: "Or, a bend Argent" (metal on metal)
is accepted.

## Project layout

```
engine/  blazon parser and SVG renderer
app/     FastAPI app
web/     the page (HTML + plain JavaScript)
tests/   pytest tests
```

## Roadmap

1. **Field divisions and lines of partition**: per pale, per fess, per bend,
   quarterly…; engrailed, indented, wavy and other lines.
2. **A formal grammar with good errors**: a grammar file, error recovery and
   suggestions ("did you mean 'gules'?").
3. **Charges drawn in code**: roundels, mullets, crosses, and later beasts.
4. **Charge arrangement**: numbers of charges, "in chief", "two and one",
   "on a bend three…".
5. **The rule of tincture**: warn about colour on colour and metal on metal.
6. **Arms → blazon**: generate correct blazon from a structured description
   or a drawing.
7. **Marshalling**: quartering and impalement of several coats.
8. **Furs and patterns**: ermine, vair, and their variants.
9. **An interactive editor**: build arms by clicking, with the blazon kept in
   sync.
10. **An armorial with search**: a collection of arms searchable by tincture,
    ordinary and charge.

## Licence

MIT, see [LICENSE](LICENSE).
