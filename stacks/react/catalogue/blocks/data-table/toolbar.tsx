import { SearchIcon, XIcon } from "lucide-react";
import { type ReactNode, useEffect, useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { InputGroup, InputGroupAddon, InputGroupInput } from "@/components/ui/input-group";
import { useMessages } from "../i18n";
import { SEARCH_MAX_LENGTH } from "./search";

// The toolbar of the data table (UX-FILTER-01, UX-FILTER-02): search, one faceted filter per
// filtered column, a reset when anything filters the rows, then the product's actions and the
// column view options. The search updates the URL shortly after typing stops, replacing the
// history entry, so the back button does not step through every letter.

const SEARCH_DELAY = 300;

export function Toolbar({
  query,
  onQuery,
  placeholder,
  filters,
  filtered,
  onReset,
  actions,
  view,
}: {
  query: string;
  onQuery: (query: string) => void;
  placeholder?: string;
  filters: ReactNode;
  /** Something filters the rows: the search or a filter. */
  filtered: boolean;
  onReset: () => void;
  actions?: ReactNode;
  view: ReactNode;
}) {
  const t = useMessages();
  const [text, setText] = useState(query);
  const typed = useRef(query);
  const latest = useRef(onQuery);

  useEffect(() => {
    latest.current = onQuery;
  }, [onQuery]);

  // The URL changed elsewhere (reset, back button): show its search text.
  useEffect(() => {
    if (query !== typed.current) {
      typed.current = query;
      setText(query);
    }
  }, [query]);

  useEffect(() => {
    if (text === typed.current) return;
    const timer = setTimeout(() => {
      typed.current = text;
      latest.current(text);
    }, SEARCH_DELAY);
    return () => clearTimeout(timer);
  }, [text]);

  return (
    <div className="flex flex-wrap items-center gap-2">
      <InputGroup className="w-full sm:w-64">
        <InputGroupAddon>
          <SearchIcon />
        </InputGroupAddon>
        <InputGroupInput
          type="search"
          maxLength={SEARCH_MAX_LENGTH}
          value={text}
          onChange={(event) => setText(event.target.value)}
          placeholder={placeholder ?? t.table.search}
          aria-label={placeholder ?? t.table.search}
        />
      </InputGroup>
      {filters}
      {filtered ? (
        <Button variant="ghost" size="sm" onClick={onReset}>
          {t.table.reset}
          <XIcon data-icon="inline-end" />
        </Button>
      ) : null}
      <div className="ml-auto flex items-center gap-2">
        {actions}
        {view}
      </div>
    </div>
  );
}
