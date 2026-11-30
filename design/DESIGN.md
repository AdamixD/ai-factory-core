---
version: alpha
name: AI Factory organisation baseline
description: Neutral v0 baseline of the organisation; products refine it in their own DESIGN.md (F1.6 PR 5).
colors:
  primary: "#1F2937"
  primary-foreground: "#FFFFFF"
  secondary: "#E5E7EB"
  secondary-foreground: "#111827"
  background: "#FFFFFF"
  foreground: "#111827"
  card: "#FFFFFF"
  card-foreground: "#111827"
  popover: "#FFFFFF"
  popover-foreground: "#111827"
  muted: "#F3F4F6"
  muted-foreground: "#4B5563"
  accent: "#F3F4F6"
  accent-foreground: "#111827"
  destructive: "#B91C1C"
  destructive-foreground: "#FFFFFF"
  border: "#D1D5DB"
  input: "#6B7280"
  ring: "#2563EB"
typography:
  body:
    fontSize: 16px
    fontWeight: 400
    lineHeight: 1.5
  heading:
    fontSize: 24px
    fontWeight: 600
    lineHeight: 1.25
  label:
    fontSize: 14px
    fontWeight: 500
    lineHeight: 1.4
rounded:
  sm: 4px
  md: 6px
  lg: 8px
spacing:
  "1": 4px
  "2": 8px
  "4": 16px
  "6": 24px
  "8": 32px
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.primary-foreground}"
    rounded: "{rounded.md}"
  button-secondary:
    backgroundColor: "{colors.secondary}"
    textColor: "{colors.secondary-foreground}"
    rounded: "{rounded.md}"
  button-destructive:
    backgroundColor: "{colors.destructive}"
    textColor: "{colors.destructive-foreground}"
    rounded: "{rounded.md}"
  page:
    backgroundColor: "{colors.background}"
    textColor: "{colors.foreground}"
  muted-surface:
    backgroundColor: "{colors.muted}"
    textColor: "{colors.muted-foreground}"
  card:
    backgroundColor: "{colors.card}"
    textColor: "{colors.card-foreground}"
    rounded: "{rounded.lg}"
  popover:
    backgroundColor: "{colors.popover}"
    textColor: "{colors.popover-foreground}"
    rounded: "{rounded.md}"
  list-item-hover:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.accent-foreground}"
  divider:
    backgroundColor: "{colors.border}"
    height: 1px
  input-field:
    backgroundColor: "{colors.input}"
    rounded: "{rounded.md}"
    height: 36px
  focus-ring:
    backgroundColor: "{colors.ring}"
    width: 2px
---

# AI Factory organisation baseline

## Overview
A neutral, professional baseline for internal business applications: dense enough
for data entry, calm, and accessible (WCAG 2.1 AA). It carries no brand; a
product's own `DESIGN.md` refines it. Products receive this file as
`.factory/design/DESIGN.md` (managed by ai-factory-core, ADR-0024) and export its
tokens to `web/src/styles/tokens.css` with `npm run tokens`.

## Colors
Token names follow the semantic names used by shadcn/ui components, so a component
written for shadcn/ui needs no alias layer.

- **Primary (#1F2937):** dark slate for primary actions and emphasis.
- **Secondary (#E5E7EB):** light grey for secondary actions.
- **Background and foreground (#FFFFFF, #111827):** page and body text.
- **Muted (#F3F4F6, text #4B5563):** quiet surfaces and supporting text.
- **Destructive (#B91C1C):** errors and irreversible actions only.
- **Border (#D1D5DB), input (#6B7280), ring (#2563EB):** separators, form control
  borders (3:1 against the background) and the focus ring. The `divider`,
  `input-field` and `focus-ring` components carry them as their only colour.

## Typography
The system UI font stack (no web font in v0; the stack's stylesheet sets it, a
product may add its brand font in its own `DESIGN.md`): body 16 px, headings
24 px semibold, labels 14 px medium. Font families are not tokens here because
the export would emit a single quoted family without fallbacks.

## Layout
A 4 px base. Spacing steps are named by their multiple of 4 px (`1` 4, `2` 8,
`4` 16, `6` 24, `8` 32), matching Tailwind's numeric scale. Named steps such as
`sm` or `xl` are not used: in Tailwind CSS v4 they would also redefine sizes such
as `max-w-xl`.

## Shapes
Small radii (4–8 px); controls use `md`.

## Do's and Don'ts
- Do use only these tokens through theme classes; never raw colours or arbitrary
  values (enforced by the stack's lint).
- Do keep text contrast at least 4.5:1 and control borders at least 3:1.
- Don't use colour as the only carrier of meaning.
