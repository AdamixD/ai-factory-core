import { useLocale } from "@/components/blocks/i18n";
import { en, type Text } from "./en";
import { pl } from "./pl";

export type { Text };
export const texts = { en, pl } satisfies Record<string, Text>;

/** The dashboard's texts in the locale of the app providers (the catalogue's LocaleProvider). */
export function useText(): Text {
  return texts[useLocale()];
}
