import { useCallback, useMemo, useState } from "react";
import type { LiveSource } from "@/api/live";
import { DashboardProvider } from "@/api/provider";
import { AppProviders } from "@/components/blocks/app-shell";
import type { Locale } from "@/components/blocks/i18n";
import type { Dashboard } from "@/domain/dashboard";
import { LocaleChoiceContext } from "@/lib/locale-choice";
import { AppRouter } from "./routes";

// Composition only: the catalogue's providers, the dashboard document and the router, once.
// The language is English unless the user chose Polish (remembered in the browser).

const KEY = "locale";

function storedLocale(): Locale {
  try {
    return window.localStorage.getItem(KEY) === "pl" ? "pl" : "en";
  } catch {
    return "en";
  }
}

export function App({ initialPath, load, live }: { initialPath?: string; load?: () => Promise<Dashboard>; live?: LiveSource }) {
  const [locale, setLocaleState] = useState<Locale>(storedLocale);
  const setLocale = useCallback((next: Locale) => {
    setLocaleState(next);
    try {
      window.localStorage.setItem(KEY, next);
    } catch {
      // the choice then lasts for this page only
    }
  }, []);
  const choice = useMemo(() => ({ locale, setLocale }), [locale, setLocale]);
  return (
    <LocaleChoiceContext.Provider value={choice}>
      <AppProviders locale={locale}>
        <DashboardProvider load={load} live={live}>
          <AppRouter key={locale} initialPath={initialPath} />
        </DashboardProvider>
      </AppProviders>
    </LocaleChoiceContext.Provider>
  );
}
