import { z } from "zod";
import type { UrlSearch } from "../navigation";

// The state of a data table in the URL (ai-factory-core ADR-0036, spec 063 FR-003): search
// text, faceted filters, sorting, page and page size. Every field has a default and falls back
// to it when the URL holds an invalid or outdated value, so a copied link always opens.

export const PAGE_SIZES = [10, 25, 50, 100] as const;
export type PageSize = (typeof PAGE_SIZES)[number];
export const DEFAULT_PAGE_SIZE: PageSize = 25;
/** Above this many rows a table uses server mode (UX standard UX-TABLE-05). */
export const CLIENT_MODE_LIMIT = 1_000;
/**
 * The most rows of a short table (`mode: "short"`): a short list of one parent record shown
 * whole, without paging (UX standard UX-TABLE-02). Above it a short table reports an error in
 * development and still shows every row; a longer list uses client or server mode.
 */
export const SHORT_MODE_LIMIT = 25;
/** The longest search text the URL keeps; the search field stops there. */
export const SEARCH_MAX_LENGTH = 200;

export type TableUrlState<TFilter extends string = string> = {
  /** Search text. */
  q: string;
  /** 1-based page number. */
  page: number;
  size: PageSize;
  /** Sorted column, `-` first for descending ("title", "-due"); empty for the default order. */
  sort: string;
} & { [K in TFilter]: string[] };

export interface TableSearch<TFilter extends string = string> extends UrlSearch<TableUrlState<TFilter>> {
  filters: readonly TFilter[];
}

/**
 * The URL schema of a data table: `tableSearch({ filters: ["status", "owner"] })`. Pass it to
 * `routeSearch` in src/app/routes.tsx and to the table's `search` property.
 */
export function tableSearch<const TFilter extends string = never>(
  options: { filters?: readonly TFilter[]; sort?: string } = {},
): TableSearch<TFilter> {
  const filters = options.filters ?? [];
  const defaults = { q: "", page: 1, size: DEFAULT_PAGE_SIZE, sort: options.sort ?? "" } as TableUrlState<TFilter>;
  const shape: Record<string, z.ZodType> = {
    q: z.string().max(SEARCH_MAX_LENGTH).default("").catch(""),
    page: z.coerce.number().int().min(1).max(100_000).default(1).catch(1),
    size: z.coerce
      .number()
      .refine((value): value is PageSize => (PAGE_SIZES as readonly number[]).includes(value))
      .default(DEFAULT_PAGE_SIZE)
      .catch(DEFAULT_PAGE_SIZE),
    sort: z
      .string()
      .regex(/^-?[A-Za-z][\w.]*$|^$/)
      .default(defaults.sort)
      .catch(defaults.sort),
  };
  for (const filter of filters) {
    (defaults as Record<string, unknown>)[filter] = [];
    shape[filter] = z.array(z.string().max(100)).max(50).default([]).catch([]);
  }
  const schema = z.object(shape).transform((value) => value as TableUrlState<TFilter>);
  return { schema: schema as unknown as z.ZodType<TableUrlState<TFilter>>, defaults, filters };
}

/** "-due" → { id: "due", desc: true }; "" → null. */
export function parseSort(sort: string): { id: string; desc: boolean } | null {
  if (!sort) return null;
  return sort.startsWith("-") ? { id: sort.slice(1), desc: true } : { id: sort, desc: false };
}

export function formatSort(sort: { id: string; desc: boolean } | null): string {
  return sort ? `${sort.desc ? "-" : ""}${sort.id}` : "";
}

/** What a server-mode table asks the product's API for. */
export interface TableQuery {
  q: string;
  page: number;
  size: PageSize;
  sort: { id: string; desc: boolean } | null;
  filters: Record<string, string[]>;
}

export interface TablePage<TData> {
  rows: TData[];
  /** The number of rows matching the query across all pages. */
  total: number;
}
