import { PlusCircleIcon, XIcon } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuCheckboxItem,
  DropdownMenuContent,
  DropdownMenuGroup,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Separator } from "@/components/ui/separator";
import { useFormat, useMessages } from "../i18n";

// One faceted filter of the toolbar (pattern of tablecn, MIT, 6986d7e7, rewritten on the
// catalogue's menu; UX-FILTER-02): a dashed button per filtered column shows the chosen values;
// its menu lists the values with the number of matching rows (client mode) and stays open while
// values are toggled.

export interface FilterOption {
  value: string;
  label: string;
}

export interface FacetedFilterProps {
  title: string;
  options: FilterOption[];
  selected: string[];
  onChange: (values: string[]) => void;
  /** Rows per value among the rows the other filters leave (client mode only). */
  counts?: Map<unknown, number>;
}

export function FacetedFilter({ title, options, selected, onChange, counts }: FacetedFilterProps) {
  const t = useMessages();
  const format = useFormat();
  const chosen = options.filter((option) => selected.includes(option.value));
  function toggle(value: string, checked: boolean) {
    onChange(checked ? [...selected, value] : selected.filter((item) => item !== value));
  }
  return (
    <DropdownMenu>
      <DropdownMenuTrigger render={<Button variant="outline" size="sm" className="border-dashed" />}>
        <PlusCircleIcon data-icon="inline-start" />
        {title}
        {chosen.length ? (
          <>
            <Separator orientation="vertical" className="mx-1 data-vertical:h-4" />
            {chosen.length > 2 ? (
              <Badge variant="secondary" className="rounded-sm px-1 font-normal">
                {t.table.filterSelected(chosen.length)}
              </Badge>
            ) : (
              chosen.map((option) => (
                <Badge key={option.value} variant="secondary" className="rounded-sm px-1 font-normal">
                  {option.label}
                </Badge>
              ))
            )}
          </>
        ) : null}
      </DropdownMenuTrigger>
      <DropdownMenuContent align="start" className="min-w-52">
        <DropdownMenuGroup>
          <DropdownMenuLabel>{title}</DropdownMenuLabel>
          {options.map((option) => (
            <DropdownMenuCheckboxItem
              key={option.value}
              checked={selected.includes(option.value)}
              onCheckedChange={(checked) => toggle(option.value, checked)}
              closeOnClick={false}
            >
              <span className="flex-1">{option.label}</span>
              {counts ? (
                <span className="ml-4 text-xs text-muted-foreground tabular-nums">{format.number(counts.get(option.value) ?? 0)}</span>
              ) : null}
            </DropdownMenuCheckboxItem>
          ))}
        </DropdownMenuGroup>
        {chosen.length ? (
          <>
            <DropdownMenuSeparator />
            <DropdownMenuGroup>
              <DropdownMenuItem onClick={() => onChange([])}>
                <XIcon />
                {t.states.clearFilters}
              </DropdownMenuItem>
            </DropdownMenuGroup>
          </>
        ) : null}
      </DropdownMenuContent>
    </DropdownMenu>
  );
}
