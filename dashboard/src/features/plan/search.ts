import { z } from "zod";
import type { UrlSearch } from "@/components/blocks/navigation";
import { BOARD_HORIZONS, type BoardSearch, CARD_TYPES } from "@/domain/board";

/** One value in the URL (`?horizon=Next`) stands for a list of one. */
const list = (raw: unknown) => (typeof raw === "string" ? [raw] : raw);

/**
 * Plan's URL state (src/app/routes.tsx validates it; spec 687 data-model.md "Board search"): the epics, horizons and
 * types chosen – none chosen shows every card – and the Done column's period (`""`: the document's default). An
 * epic or period the document does not know falls back in `boardOf` (UX-FILTER-01).
 */
export const planSearch: UrlSearch<BoardSearch> = {
  schema: z.object({
    epic: z.preprocess(list, z.array(z.string().max(40)).max(50)).catch([]),
    horizon: z.preprocess(list, z.array(z.enum(BOARD_HORIZONS)).max(BOARD_HORIZONS.length)).catch([]),
    type: z.preprocess(list, z.array(z.enum(CARD_TYPES)).max(CARD_TYPES.length)).catch([]),
    done: z.preprocess((raw) => (typeof raw === "number" ? String(raw) : raw), z.string().max(40)).catch(""), // `?done=7` reads as a number
  }),
  defaults: { epic: [], horizon: [], type: [], done: "" },
};
