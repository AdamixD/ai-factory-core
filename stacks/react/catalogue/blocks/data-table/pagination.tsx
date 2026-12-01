import { ChevronLeftIcon, ChevronRightIcon, ChevronsLeftIcon, ChevronsRightIcon } from "lucide-react";
import { useId } from "react";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { useMessages } from "../i18n";
import { PAGE_SIZES, type PageSize } from "./search";

// Pagination of the data table (UX-TABLE-02): the number of rows (or of selected rows), the page
// size, the current page of all pages and the four moves; moves that lead nowhere are disabled.

export interface PaginationProps {
  page: number;
  pages: number;
  size: PageSize;
  total: number;
  selected: number;
  onPage: (page: number) => void;
  onSize: (size: PageSize) => void;
}

export function Pagination({ page, pages, size, total, selected, onPage, onSize }: PaginationProps) {
  const t = useMessages();
  const sizeLabel = useId();
  const items = PAGE_SIZES.map((value) => ({ value: String(value), label: String(value) }));
  const first = page <= 1;
  const last = page >= pages;
  return (
    <div className="flex flex-wrap items-center justify-between gap-x-6 gap-y-2 text-muted-foreground">
      <p aria-live="polite" className="tabular-nums">
        {selected ? t.table.selectedOf(selected, total) : t.table.rows(total)}
      </p>
      <div className="flex flex-wrap items-center gap-x-6 gap-y-2">
        <div className="flex items-center gap-2">
          <span id={sizeLabel}>{t.table.rowsPerPage}</span>
          <Select items={items} value={String(size)} onValueChange={(value) => onSize(Number(value) as PageSize)}>
            <SelectTrigger size="sm" className="w-18" aria-labelledby={sizeLabel}>
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {items.map((item) => (
                <SelectItem key={item.value} value={item.value}>
                  {item.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
        <span className="tabular-nums">{t.table.page(page, Math.max(pages, 1))}</span>
        <div className="flex items-center gap-1">
          <Button variant="outline" size="icon-sm" aria-label={t.table.firstPage} disabled={first} onClick={() => onPage(1)}>
            <ChevronsLeftIcon />
          </Button>
          <Button variant="outline" size="icon-sm" aria-label={t.table.previousPage} disabled={first} onClick={() => onPage(page - 1)}>
            <ChevronLeftIcon />
          </Button>
          <Button variant="outline" size="icon-sm" aria-label={t.table.nextPage} disabled={last} onClick={() => onPage(page + 1)}>
            <ChevronRightIcon />
          </Button>
          <Button variant="outline" size="icon-sm" aria-label={t.table.lastPage} disabled={last} onClick={() => onPage(pages)}>
            <ChevronsRightIcon />
          </Button>
        </div>
      </div>
    </div>
  );
}

/**
 * The footer while the first page loads (UX-STATE-03, UX-TABLE-02): it keeps its place and height
 * but claims no row count, page or navigation it does not know yet.
 */
export function PaginationSkeleton() {
  return (
    <div aria-hidden data-slot="pagination-loading" className="flex flex-wrap items-center justify-between gap-x-6 gap-y-2">
      <Skeleton className="h-4 w-20" />
      <div className="flex flex-wrap items-center gap-x-6 gap-y-2">
        <Skeleton className="h-7 w-36" />
        <Skeleton className="h-4 w-20" />
        <Skeleton className="h-7 w-31" />
      </div>
    </div>
  );
}
