import { ChevronRightIcon } from "lucide-react";
import { Link, useUrlState } from "@/components/blocks/navigation";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible";
import { Progress } from "@/components/ui/progress";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { EPIC_GROUPS, type EpicSummary, epicsIn, epicSummaries } from "@/domain/board";
import type { Dashboard } from "@/domain/dashboard";
import { useText } from "@/lib/text";
import { Inline, LINK_LOOK, Status } from "@/lib/view";
import { epicsSearch } from "./search";

// Overview's epics and items (spec 687 FR-009, FR-010): every epic with its progress, filtered by the epic's state
// (in progress by default; the URL keeps it), each expanding to its items with their states – done epics too – and
// linking to Plan filtered by it. It replaces the readers of the horizon Now (the current epic, the stage progress
// and the ready items).

export function EpicsPanel({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const [{ epics: group }, setSearch] = useUrlState(epicsSearch);
  const shown = epicsIn(epicSummaries(dashboard), group);
  return (
    <div className="flex flex-col gap-4">
      <ToggleGroup
        aria-label={t.overview.epicsFilter}
        variant="outline"
        size="sm"
        spacing={0}
        value={[group]}
        onValueChange={(value: unknown[]) => {
          const next = EPIC_GROUPS.find((name) => value.includes(name));
          if (next) setSearch({ epics: next });
        }}
      >
        {EPIC_GROUPS.map((name) => (
          <ToggleGroupItem key={name} value={name}>
            {t.overview.epicGroups[name]}
          </ToggleGroupItem>
        ))}
      </ToggleGroup>
      {shown.length === 0 ? (
        <p className="text-sm text-muted-foreground">{t.overview.noEpics[group]}</p>
      ) : (
        <ul className="flex flex-col divide-y">
          {shown.map((summary) => (
            <li key={summary.epic.id} className="py-2 first:pt-0 last:pb-0">
              <EpicRow summary={summary} />
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function EpicRow({ summary }: { summary: EpicSummary }) {
  const t = useText();
  const { epic, items, done, total } = summary;
  const progress = t.overview.progress(done, total);
  return (
    <Collapsible className="flex flex-col gap-2">
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
        <CollapsibleTrigger
          aria-label={t.overview.epicItems(epic.id)}
          className="group flex min-w-0 flex-1 items-center gap-2 rounded-sm text-left focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none"
        >
          <ChevronRightIcon aria-hidden className="size-4 shrink-0 text-muted-foreground transition-transform group-data-panel-open:rotate-90 motion-reduce:transition-none" />
          <span className="font-mono text-sm">{epic.id}</span>
          <span className="min-w-0 font-medium">
            <Inline text={epic.title} />
          </span>
        </CollapsibleTrigger>
        <Status value={epic.state} />
        {/* the catalogue's grey bar: progress is information, not an alarm (spec 643 FR-005) */}
        {total > 0 ? (
          <span className="flex items-center gap-3">
            <Progress value={(done / total) * 100} aria-label={t.overview.epicProgress(epic.id)} aria-valuetext={progress} className="w-32" />
            <span className="text-sm text-muted-foreground tabular-nums">{progress}</span>
          </span>
        ) : (
          <span className="text-sm text-muted-foreground">{progress}</span>
        )}
        <Link to="/plan" search={{ epic: epic.id }} className={`${LINK_LOOK} text-sm`}>
          {t.overview.openOnPlan}
        </Link>
      </div>
      <CollapsibleContent>
        {items.length === 0 ? (
          <p className="pl-6 text-sm text-muted-foreground">{t.overview.noEpicItems}</p>
        ) : (
          <ul className="flex flex-col gap-1 pl-6">
            {items.map((item) => (
              <li key={item.id} className="flex flex-wrap items-center gap-2 text-sm">
                <span className="font-mono">{item.id}</span>
                <span className="min-w-0">
                  <Inline text={item.title} />
                </span>
                <Status value={item.state} />
              </li>
            ))}
          </ul>
        )}
      </CollapsibleContent>
    </Collapsible>
  );
}
