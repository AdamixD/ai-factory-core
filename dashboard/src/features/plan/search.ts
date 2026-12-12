import { z } from "zod";
import type { UrlSearch } from "@/components/blocks/navigation";
import { BOARD_HORIZONS, type BoardSearch, CARD_TYPES } from "@/domain/board";

/** One value in the URL (`?horizon=Next`) stands for a list of one. */
const list = (raw: unknown) => (typeof raw === "string" ? [raw] : raw);

/**
 * Plan's URL state (src/app/routes.tsx validates it; spec 687 data-model.md "Board search"): one epic, the horizons
 * and types shown (all by default) and the Done column's period (`""`: the document's default). An epic or period the
 * document does not know falls back on the page (UX-FILTER-01).
 */
export const planSearch: UrlSearch<BoardSearch> = {
  schema: z.object({
    epic: z.string().max(40).catch(""),
    horizon: z.preprocess(list, z.array(z.enum(BOARD_HORIZONS)).max(BOARD_HORIZONS.length)).catch([...BOARD_HORIZONS]),
    type: z.preprocess(list, z.array(z.enum(CARD_TYPES)).max(CARD_TYPES.length)).catch([...CARD_TYPES]),
    done: z.preprocess((raw) => (typeof raw === "number" ? String(raw) : raw), z.string().max(40)).catch(""), // `?done=7` reads as a number
  }),
  defaults: { epic: "", horizon: [...BOARD_HORIZONS], type: [...CARD_TYPES], done: "" },
};
