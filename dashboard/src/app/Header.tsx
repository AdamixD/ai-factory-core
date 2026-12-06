import { useDashboard } from "@/api/dashboard";
import { type Locale, useFormat, useLocale } from "@/components/blocks/i18n";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { useText } from "@/lib/text";
import { useLocaleChoice } from "@/lib/locale-choice";

// The header actions of the dashboard: how fresh the shown state is, and the language.

/** Locally: when the page last loaded the document (it refreshes every 5 s); a snapshot: when CI built it. */
export function Freshness() {
  const t = useText();
  const locale = useLocale();
  const format = useFormat();
  const { data, loadedAt } = useDashboard();
  if (!data) return null;
  const text =
    data.generated.mode === "local" && loadedAt
      ? t.app.updated(new Intl.DateTimeFormat(locale, { timeStyle: "medium" }).format(loadedAt))
      : t.app.generated(format.dateTime(data.generated.at));
  return (
    <span role="status" className="hidden text-sm text-muted-foreground sm:inline">
      {text}
    </span>
  );
}

export function LocaleSwitch() {
  const t = useText();
  const { locale, setLocale } = useLocaleChoice();
  return (
    <ToggleGroup
      aria-label={t.app.language}
      variant="outline"
      size="sm"
      spacing={0}
      value={[locale]}
      onValueChange={(value: unknown[]) => {
        const next = (["en", "pl"] as const).find((name) => value.includes(name) && name !== locale);
        if (next) setLocale(next as Locale);
      }}
    >
      <ToggleGroupItem value="en" aria-label={`EN, ${t.locale.en}`}>
        EN
      </ToggleGroupItem>
      <ToggleGroupItem value="pl" aria-label={`PL, ${t.locale.pl}`}>
        PL
      </ToggleGroupItem>
    </ToggleGroup>
  );
}
