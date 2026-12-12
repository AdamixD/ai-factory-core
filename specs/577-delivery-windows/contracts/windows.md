# Contract: the delivery windows (schema 2, additive)

## `dashboard.json` (`dashboard/dashboard.schema.json`)

- `$defs.window.properties.id.enum`: `["release", "1", "7", "30", "90"]`.
- `$defs.delivery.properties.windows`: `minItems: 5`, `maxItems: 5`.
- `version` stays 2. A reader that knows only `release`, `30` and `90` finds its windows by id and is not
  affected by the two others; in a product the application and the collector ship together.

## Collector (`scripts/factory_dashboard.py`)

- `WINDOWS = (("release", None), ("1", 1), ("7", 7), ("30", 30), ("90", 90))`; `delivery_window` unchanged.

## Application

- `WINDOW_IDS = ["release", "1", "7", "30", "90"]` (the selector's order).
- URL: `window=release|1d|7d|30d|90d`, fallback `release` (`features/delivery/search.ts`).
- Rate per week: `perWeek(count, seconds)` is `null` unless `seconds > 7 × 86400`.
- The window choice: accessible name "Window" ("Okno"); options "Since the latest release", "1 day",
  "7 days", "30 days", "90 days" ("Od ostatniego wydania", "1 dzień", "7 dni", "30 dni", "90 dni");
  toggle buttons from 640 px, a select below.
- `noRelease`: "There is no release tag yet, so this window has no start. Choose a window in days." /
  "Nie ma jeszcze tagu wydania, więc to okno nie ma początku. Wybierz okno w dniach."
