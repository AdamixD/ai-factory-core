import { createContext, useContext } from "react";
import type { Locale } from "@/components/blocks/i18n";

/** The language the user chose; remembered in the browser (grilling of #200). */
export interface LocaleChoice {
  locale: Locale;
  setLocale: (locale: Locale) => void;
}

export const LocaleChoiceContext = createContext<LocaleChoice | null>(null);

export function useLocaleChoice(): LocaleChoice {
  const choice = useContext(LocaleChoiceContext);
  if (!choice) throw new Error("useLocaleChoice needs the LocaleChoiceContext of src/app/App.tsx");
  return choice;
}
