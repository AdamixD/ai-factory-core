# Data model: Delivery windows of 1 and 7 days

The dashboard document's `delivery.windows` (spec 237 `data-model.md`, ADR-0097) is unchanged in shape;
only its list grows.

## Delivery window (`delivery.windows[]`)

| Field | Change |
|---|---|
| `id` | one of `release`, `1`, `7`, `30`, `90` (was `release`, `30`, `90`) |
| `start` | `generated.at` − 1 or 7 days for the new ids, as for `30` and `90`; `null` only for `release` without a tag |
| `end`, `seconds`, `release`, `merges`, `releases`, `lead_time`, `change_failure`, `restore`, `review`, `cost` | unchanged; computed for the new windows by the same rules |

Rules:
- The array holds exactly five windows in the order `release`, `1`, `7`, `30`, `90` (schema `minItems` and
  `maxItems` 5).
- A window is `(start, end]`: a merge exactly at `start` is outside.
- A window is **long** when `seconds > 604800` (7 days); only a long window has a rate per week in the
  application. `seconds` is `null` for the release window without a tag (no rate, no measures).

## Window in the URL (`/delivery?window=`)

| Window id | URL value |
|---|---|
| `release` | `release` (default) |
| `1` | `1d` |
| `7` | `7d` |
| `30` | `30d` |
| `90` | `90d` |

Any other value reads as `release`.
