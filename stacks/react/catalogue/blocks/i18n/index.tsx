import { createContext, type ReactNode, useContext, useEffect, useMemo } from "react";
import { en, type Messages } from "./en";
import { pl } from "./pl";

// Language of the catalogue blocks (ai-factory-core ADR-0036): the product chooses the locale
// once (AppProviders in src/app/App.tsx); blocks take their texts from the dictionary of that
// locale and format numbers and dates with the browser's Intl for it. No i18n library.

export type Locale = "en" | "pl";
export type { Messages };

export const dictionaries: Record<Locale, Messages> = { en, pl };

const LocaleContext = createContext<Locale>("en");

export function LocaleProvider({ locale, children }: { locale: Locale; children: ReactNode }) {
  useEffect(() => {
    document.documentElement.lang = locale;
  }, [locale]);
  return <LocaleContext.Provider value={locale}>{children}</LocaleContext.Provider>;
}

export function useLocale(): Locale {
  return useContext(LocaleContext);
}

export function useMessages(): Messages {
  return dictionaries[useContext(LocaleContext)];
}

/** A date from a Date or an ISO string; a date without a time ("2026-12-01") is a local date. */
export function toDate(value: Date | string): Date {
  if (value instanceof Date) return value;
  return /^\d{4}-\d{2}-\d{2}$/.test(value) ? new Date(`${value}T00:00:00`) : new Date(value);
}

export interface Format {
  number(value: number, options?: Intl.NumberFormatOptions): string;
  currency(value: number, currency: string): string;
  percent(value: number, fractionDigits?: number): string;
  date(value: Date | string, style?: "short" | "medium" | "long"): string;
  dateTime(value: Date | string): string;
}

export function createFormat(locale: Locale): Format {
  const dates = {
    short: new Intl.DateTimeFormat(locale, { dateStyle: "short" }),
    medium: new Intl.DateTimeFormat(locale, { dateStyle: "medium" }),
    long: new Intl.DateTimeFormat(locale, { dateStyle: "long" }),
  };
  const dateTime = new Intl.DateTimeFormat(locale, { dateStyle: "medium", timeStyle: "short" });
  return {
    number: (value, options) => new Intl.NumberFormat(locale, options).format(value),
    currency: (value, currency) => new Intl.NumberFormat(locale, { style: "currency", currency }).format(value),
    percent: (value, fractionDigits = 0) =>
      new Intl.NumberFormat(locale, { style: "percent", maximumFractionDigits: fractionDigits }).format(value),
    date: (value, style = "medium") => dates[style].format(toDate(value)),
    dateTime: (value) => dateTime.format(toDate(value)),
  };
}

export function useFormat(): Format {
  const locale = useContext(LocaleContext);
  return useMemo(() => createFormat(locale), [locale]);
}
