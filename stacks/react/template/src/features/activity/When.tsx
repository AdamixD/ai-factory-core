import { useFormat } from "@/components/blocks/i18n";

/** A point in time in the user's locale, with tabular figures. */
export function When({ value }: { value: string }) {
  const format = useFormat();
  return (
    <time dateTime={value} className="text-muted-foreground tabular-nums">
      {format.dateTime(value)}
    </time>
  );
}
