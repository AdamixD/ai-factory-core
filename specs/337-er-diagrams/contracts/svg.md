# Contract: the SVG files

`<Model>_logical.svg` and `<Model>_physical.svg` in the package directory (`<Model>` =
`model.name`), UTF-8, LF, final newline, generated, never edited (GR-DATA-019).

## Document

- Root `<svg xmlns="http://www.w3.org/2000/svg" width="W" height="H" viewBox="0 0 W H" font-family="Calibri, Carlito, sans-serif">`;
  `<title><Model> - logical|physical (<schema>)</title>` (for screen readers; not drawn).
- A white `<rect>` covering the canvas; 32 px margin around the content.
- Then a `<g fill="none" stroke="#000" stroke-width="1">` with every line and its end symbols, in
  relationship id order; then the boxes in physical-name order (each drawn over the lines).
- Coordinates are integers; font sizes `13.4`, `16.08`, `12.06`.

## Box

- Name: `<text>` bold 16.08 px, 2 px right of the box's left side, baseline 6 px above its top.
- `<rect>` white fill, black 1 px stroke, square corners.
- Key rows, a separator `<path>` across the box, non-key rows (13.4 px, 8 px from the left side,
  17 px apart; [data-model.md](../data-model.md) for the text); foreign key rows `fill="#0048be"`.

## Line

- One `<path>` per line, `M x y L x y …`, orthogonal; `stroke-dasharray="15,3"` when non-identifying.
- End symbols, measured from the box side along the line: bar = a 10 px stroke across the line at
  8 px; circle = `r="3"` white fill at 16 px; crow's foot = two strokes from ±5 px on the side to
  the line 11 px out (the line itself is the middle toe), with its circle or bar at 16 px.
  Parent: `one` bar; `zero-one` bar + circle. Child: `zero-many` crow's foot + circle; `one-many`
  crow's foot + bar; `zero-one` bar + circle.
- Subtype group: a line from the supertype to the symbol's flat top; the half circle (radius 16,
  white fill), an X (two strokes) inside when exclusive, a stroke from its lowest point down to the
  trunk point, the discriminator name 20 px right of the centre; lines from the trunk point to each
  subtype, solid, no end symbols.
