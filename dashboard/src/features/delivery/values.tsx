import { useCallback, useMemo } from "react";
import { type DataColumn, numberColumn } from "@/components/blocks/data-table";
import { useFormat } from "@/components/blocks/i18n";
import type { Cost, CostRange, Fact } from "@/domain/dashboard";
import { durationParts } from "@/domain/delivery";
import { useText } from "@/lib/text";
import { Inline } from "@/lib/view";

// How the delivery pages say a duration, a count, a pull request's tokens and a cost in the chosen language.

/** A duration in seconds as its two largest parts ("2 d 4 h", "3 h 5 min"). */
export function useDuration(): (seconds: number) => string {
  const t = useText();
  return useCallback(
    (seconds: number) => {
      const { days, hours, minutes } = durationParts(seconds);
      return t.duration(days, hours, minutes);
    },
    [t],
  );
}

/** The tokens of a pull request's usage per measured tool ("2.4M", or "claude-code 2.4M · copilot unknown"); "no data" without usage. */
export function useTokens(): (fact: Fact) => string {
  const t = useText();
  const format = useFormat();
  return useCallback(
    (fact: Fact) => {
      const tools = fact.usage.tools.filter((tool) => tool.status === "measured");
      if (fact.usage.source === null || tools.length === 0) return t.delivery.noData;
      const value = (tokens: number | null) => (tokens === null ? t.delivery.unknown : format.number(tokens, { notation: "compact", maximumFractionDigits: 1 }));
      return tools.length === 1 ? value(tools[0]?.tokens ?? null) : tools.map((tool) => `${tool.tool} ${value(tool.tokens)}`).join(" · ");
    },
    [t, format],
  );
}

/** An amount in USD for the chosen locale; a positive amount below one cent reads "< $0.01" (spec 524). */
export function useMoney(): (dollars: number) => string {
  const t = useText();
  const format = useFormat();
  return useCallback(
    (dollars: number) => {
      const usd = (value: number) => format.currency(value, "USD");
      return dollars > 0 && dollars < 0.01 ? t.money.below(usd(0.01)) : usd(dollars);
    },
    [t, format],
  );
}

/** A cost or a cost range in USD ("$1.20" or "$1.20–$1.45"), or null when it is unknown. */
export function useCost(): (cost: Cost | CostRange | null) => string | null {
  const t = useText();
  const money = useMoney();
  return useCallback(
    (cost: Cost | CostRange | null) => {
      if (!cost || cost.low === null || cost.high === null) return null;
      const low = money(cost.low);
      const high = money(cost.high);
      return low === high ? low : t.money.range(low, high);
    },
    [t, money],
  );
}

/**
 * A cost in a table cell: its text and the value it sorts by – the low end in USD, `undefined` when it
 * is unknown, so unknown costs sort last (`costColumn`). The text may hold `code` (a reason naming
 * the `Usage:` line).
 */
export interface CostCell {
  sort: number | undefined;
  text: string;
}

/** The cell of a cost: the amount or range, else "unknown" – with its reason when `reason` is set (spec 524 FR-013). */
export function useCostCell(): (cost: Cost, options?: { reason?: boolean }) => CostCell {
  const t = useText();
  const cost = useCost();
  return useCallback(
    (value: Cost, options: { reason?: boolean } = {}) => {
      const text = cost(value);
      if (text !== null) return { sort: value.low ?? undefined, text };
      return { sort: undefined, text: options.reason && value.reason ? t.cost.unknownBecause(value.reason) : t.delivery.unknown };
    },
    [t, cost],
  );
}

/**
 * A cost in a table: end-aligned tabular figures, sorted by the low end with unknown costs last
 * (UX-TABLE-03, UX-TABLE-07); an unknown cost is muted, like every missing value.
 */
export function costColumn<TData extends object>(key: Extract<keyof TData, string>, title: string): DataColumn<TData> {
  return {
    ...numberColumn<TData>(key, title),
    accessorKey: undefined,
    accessorFn: (row: TData) => (row[key] as CostCell).sort,
    sortUndefined: "last",
    cell: ({ row }: { row: { original: TData } }) => {
      const cell = row.original[key] as CostCell;
      return (
        // an unknown cost with its reason wraps, so the table keeps its width
        <span className={cell.sort === undefined ? "whitespace-normal text-muted-foreground" : "tabular-nums"}>
          <Inline text={cell.text} />
        </span>
      );
    },
  } as unknown as DataColumn<TData>;
}

/** The words of a count cell in the chosen language (`countColumn`). */
export function useCountWords(): { unknown: string; number: (value: number) => string } {
  const t = useText();
  const format = useFormat();
  return useMemo(() => ({ unknown: t.delivery.unknown, number: (value: number) => format.number(value) }), [t, format]);
}

/**
 * A count in a table: end-aligned tabular figures, or `unknown` (the text for a missing value) for
 * null, never 0. `number` formats for the locale (`useFormat().number`).
 */
export function countColumn<TData extends object>(
  key: Extract<keyof TData, string>,
  title: string,
  words: { unknown: string; number: (value: number) => string },
  options: { sortable?: boolean } = {},
): DataColumn<TData> {
  return {
    ...numberColumn<TData>(key, title, { sortable: options.sortable ?? true }),
    cell: ({ getValue }: { getValue: () => unknown }) => {
      const value = getValue();
      return typeof value === "number" ? (
        <span className="tabular-nums">{words.number(value)}</span>
      ) : (
        <span className="text-muted-foreground">{words.unknown}</span>
      );
    },
  } as DataColumn<TData>;
}
