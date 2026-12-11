import type { Locale } from "@/components/blocks/i18n";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { useText } from "@/lib/text";
import { useLocaleChoice } from "@/lib/locale-choice";

// The header action of the dashboard: the language. How fresh the shown state is, is said by the
// repository line under each page header (src/lib/view.tsx, spec 579).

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
