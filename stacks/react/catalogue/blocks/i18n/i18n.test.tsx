import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { createFormat, dictionaries, LocaleProvider, type Messages, toDate, useMessages } from ".";

// The dictionaries of the catalogue blocks have the same keys and the same kinds of values in
// every locale (spec 063 FR-007, US9).

function shape(messages: unknown, prefix = ""): string[] {
  if (typeof messages === "function") return [`${prefix}()${messages.length}`];
  if (typeof messages === "string") return [prefix];
  return Object.entries(messages as Record<string, unknown>).flatMap(([key, value]) => shape(value, prefix ? `${prefix}.${key}` : key));
}

describe("dictionaries", () => {
  it("have the same keys, texts and functions in en and pl", () => {
    expect(shape(dictionaries.pl)).toEqual(shape(dictionaries.en));
  });

  it("fails on a missing key (the comparison itself)", () => {
    const table: Record<string, unknown> = { ...dictionaries.en.table };
    delete table.search;
    expect(shape({ ...dictionaries.en, table })).not.toEqual(shape(dictionaries.en));
  });

  it("have no empty text", () => {
    for (const messages of Object.values(dictionaries)) {
      for (const key of shape(messages).filter((k) => !k.includes("()"))) {
        const value = key.split(".").reduce<unknown>((node, part) => (node as Record<string, unknown>)[part], messages);
        expect(value, key).not.toBe("");
      }
    }
  });

  it("use the Polish plural forms", () => {
    const t = dictionaries.pl.table;
    expect([1, 2, 5, 22, 25].map((n) => t.rows(n))).toEqual(["1 wiersz", "2 wiersze", "5 wierszy", "22 wiersze", "25 wierszy"]);
    expect(dictionaries.en.table.rows(1)).toBe("1 row");
  });
});

describe("formats", () => {
  it("format numbers, amounts and dates for the locale", () => {
    const en = createFormat("en");
    const pl = createFormat("pl");
    expect(en.number(1234.5)).toBe("1,234.5");
    expect(pl.number(1234.5)).toBe("1234,5");
    expect(pl.number(12345.5)).toBe("12\u00a0345,5"); // a no-break space groups the thousands
    expect(en.currency(18.42, "EUR")).toBe("€18.42");
    expect(pl.currency(18.42, "EUR")).toBe("18,42\u00a0€");
    expect(en.date("2026-12-01")).toBe("Dec 1, 2026");
    expect(pl.date("2026-12-01")).toBe("1 gru 2026");
  });

  it("read a date without a time as a local date", () => {
    expect(toDate("2026-12-01").getDate()).toBe(1);
  });
});

describe("LocaleProvider", () => {
  function Probe({ pick }: { pick: (t: Messages) => string }) {
    return <p>{pick(useMessages())}</p>;
  }

  it("gives blocks the texts of the chosen locale and sets the document language", () => {
    render(
      <LocaleProvider locale="pl">
        <Probe pick={(t) => t.states.noResultsTitle} />
      </LocaleProvider>,
    );
    expect(screen.getByText("Brak wyników")).toBeInTheDocument();
    expect(document.documentElement.lang).toBe("pl");
  });

  it("defaults to English", () => {
    render(<Probe pick={(t) => t.states.noResultsTitle} />);
    expect(screen.getByText("No results")).toBeInTheDocument();
  });
});
