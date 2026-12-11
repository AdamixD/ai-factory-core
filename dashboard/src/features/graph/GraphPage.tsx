import { SearchIcon } from "lucide-react";
import { type KeyboardEvent, useMemo, useRef, useState } from "react";
import { useUrlState } from "@/components/blocks/navigation";
import { PageContainer } from "@/components/blocks/page";
import { EmptyState } from "@/components/blocks/states";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { type Dashboard, githubUrl, type GraphNode, HORIZONS, NODE_TYPES, type NodeType } from "@/domain/dashboard";
import { useText } from "@/lib/text";
import { hasCard } from "@/domain/delivery";
import { ExecutionLink, ExternalLink, Inline, PageHeading, PanelSource, Status, WithDashboard } from "@/lib/view";
import { GraphCanvas } from "./GraphCanvas";
import {
  defaultNode,
  type GraphIndex,
  indexGraph,
  neighbourhood,
  neighbours,
  pullRequestFiles,
  searchNodes,
  type Shown,
  type ShownNode,
  trace,
} from "./graph";
import { Legend, TypeMark } from "./Legend";
import { type GraphSearch, graphSearch, VIEWS } from "./search";

// Graph (FR-34, ADR-0062; grilling of #200 and #236): the neighbourhood of the selected node or
// its trace, filters by type, horizon and status, a search, the details of the selected node and
// the shown nodes as a keyboard-operable list. Everything but the search text lives in the URL.

export function GraphPage() {
  const t = useText();
  const [search, setSearch] = useUrlState(graphSearch);
  return (
    <PageContainer>
      <PageHeading title={t.pages.graph} description={t.graph.description} />
      <WithDashboard shape="sections">
        {(dashboard) => (
          <div className="flex flex-col gap-3">
            <PanelSource parts={["document"]} />
            <Graph dashboard={dashboard} search={search} setSearch={setSearch} />
          </div>
        )}
      </WithDashboard>
    </PageContainer>
  );
}

type SetSearch = (patch: Partial<GraphSearch>, options?: { replace?: boolean }) => void;

function Graph({ dashboard, search, setSearch }: { dashboard: Dashboard; search: GraphSearch; setSearch: SetSearch }) {
  const t = useText();
  const index = useMemo(() => indexGraph(dashboard.graph), [dashboard.graph]);
  const fallback = defaultNode(dashboard, index);
  const selected = search.node || fallback;
  const shown = useMemo<Shown | null>(() => {
    if (!selected || !index.nodes.has(selected)) return null;
    if (search.view === "trace") return trace(index, selected, search.all);
    return neighbourhood(index, selected, search.depth, search);
  }, [index, selected, search]);

  if (!fallback) return <EmptyState title={t.graph.emptyTitle} description={t.graph.empty} />;
  const select = (id: string) => setSearch({ node: id === fallback ? "" : id, files: "" });
  const openGroup = (group: ShownNode) => setSearch({ files: group.id.replace(/^files:/, "") });
  // The group in the details comes from the URL; outside the shown nodes the details show the node.
  const group = search.files ? (shown?.nodes.find((candidate) => candidate.id === `files:${search.files}`) ?? null) : null;
  const node = selected ? index.nodes.get(selected) : undefined;
  return (
    <div className="flex flex-col gap-6">
      <Toolbar index={index} search={search} setSearch={setSearch} onSelect={select} searchOnly={!node} />
      {!node ? (
        <EmptyState
          title={t.graph.notFoundTitle}
          description={t.graph.notFound(search.node)}
          action={<Button onClick={() => setSearch({ node: "" })}>{t.graph.openDefault}</Button>}
        />
      ) : !shown ? (
        <EmptyState
          title={t.graph.traceStartTitle}
          description={t.graph.traceStart}
          action={<Button onClick={() => setSearch({ view: "neighbourhood" })}>{t.graph.showNeighbourhood}</Button>}
        />
      ) : (
        <>
          <div className="grid gap-6 xl:grid-cols-3">
            <div className="flex min-w-0 flex-col gap-3 xl:col-span-2">
              <GraphCanvas
                shown={shown}
                selected={node.id}
                mode={search.view}
                label={(search.view === "trace" ? t.graph.traceCanvas : t.graph.canvas)(shown.nodes.length, node.id)}
                onSelect={(id) => {
                  const picked = shown.nodes.find((candidate) => candidate.id === id);
                  if (picked?.type === "files") openGroup(picked);
                  else select(id);
                }}
              />
              <Legend types={NODE_TYPES.filter((type) => shown.nodes.some((candidate) => candidate.type === type || (type === "file" && candidate.type === "files")))} />
              {shown.hidden > 0 ? <p className="text-sm text-muted-foreground">{t.graph.hidden(shown.hidden)}</p> : null}
            </div>
            <Details dashboard={dashboard} index={index} node={node} group={group} onSelect={select} />
          </div>
          <ShownList shown={shown} selected={node.id} view={search.view} onSelect={select} onGroup={openGroup} />
        </>
      )}
    </div>
  );
}

function Toolbar({
  index,
  search,
  setSearch,
  onSelect,
  searchOnly,
}: {
  index: GraphIndex;
  search: GraphSearch;
  setSearch: SetSearch;
  onSelect: (id: string) => void;
  /** Only the search applies (an unknown node). */
  searchOnly: boolean;
}) {
  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-end gap-4">
        <NodeSearch index={index} onSelect={onSelect} />
        {searchOnly ? null : <ViewControls search={search} setSearch={setSearch} />}
      </div>
      {!searchOnly && search.view === "neighbourhood" ? <NeighbourhoodFilters search={search} setSearch={setSearch} /> : null}
    </div>
  );
}

/**
 * The search with its results below: ArrowDown moves from the input to the first result and the
 * arrows through the results, Escape clears the search, and focus leaving it closes the results.
 */
function NodeSearch({ index, onSelect }: { index: GraphIndex; onSelect: (id: string) => void }) {
  const t = useText();
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  const list = useRef<HTMLUListElement>(null);
  const results = searchNodes(index, query);
  const shown = open && query.trim() !== "";
  const buttons = () => [...(list.current?.querySelectorAll<HTMLButtonElement>("button") ?? [])];
  const close = () => {
    setQuery("");
    setOpen(false);
    input.current?.focus();
  };
  const onInputKey = (event: KeyboardEvent<HTMLInputElement>) => {
    if (event.key === "Escape" && query) {
      event.preventDefault();
      close();
    } else if (event.key === "ArrowDown" && shown) {
      const first = buttons()[0];
      if (first) {
        event.preventDefault();
        first.focus();
      }
    }
  };
  const onResultKey = (event: KeyboardEvent<HTMLButtonElement>) => {
    const all = buttons();
    const at = all.indexOf(event.currentTarget);
    if (event.key === "Escape") {
      event.preventDefault();
      close();
    } else if (event.key === "ArrowDown") {
      event.preventDefault();
      all[Math.min(at + 1, all.length - 1)]?.focus();
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      if (at <= 0) input.current?.focus();
      else all[at - 1]?.focus();
    }
  };
  return (
    <div
      className="relative flex w-full max-w-sm flex-col gap-1.5"
      onBlur={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget)) setOpen(false);
      }}
    >
      <Label htmlFor="graph-search">{t.graph.search}</Label>
      <div className="relative">
        <SearchIcon aria-hidden="true" className="pointer-events-none absolute top-1/2 left-2.5 size-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          ref={input}
          id="graph-search"
          type="search"
          className="pl-8"
          placeholder={t.graph.searchPlaceholder}
          value={query}
          autoComplete="off"
          aria-controls={shown ? "graph-search-results" : undefined}
          onChange={(event) => {
            setQuery(event.target.value);
            setOpen(true);
          }}
          onFocus={() => setOpen(true)}
          onKeyDown={onInputKey}
        />
      </div>
      {shown ? (
        <ul ref={list} id="graph-search-results" aria-label={t.graph.search} className="absolute top-full z-20 mt-1 flex w-full flex-col rounded-lg border bg-popover p-1">
          {results.length === 0 ? <li className="px-2 py-1.5 text-sm text-muted-foreground">{t.graph.noMatch}</li> : null}
          {results.map((result) => (
            <li key={result.id}>
              <Button
                variant="ghost"
                size="sm"
                className="w-full justify-start"
                // Keep the focus in the search while the pointer is down, so the click lands.
                onPointerDown={(event) => event.preventDefault()}
                onKeyDown={onResultKey}
                onClick={() => {
                  setQuery("");
                  setOpen(false);
                  onSelect(result.id);
                }}
              >
                <TypeMark type={result.type} />
                <span className="font-mono">{result.label}</span>
                <span className="truncate text-muted-foreground">{result.title}</span>
              </Button>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  );
}

/** The view, the depth and the status toggle. */
function ViewControls({ search, setSearch }: { search: GraphSearch; setSearch: SetSearch }) {
  const t = useText();
  return (
    <>
      <Choice label={t.graph.view}>
        <ToggleGroup
          aria-label={t.graph.view}
          variant="outline"
          spacing={0}
          value={[search.view]}
          onValueChange={(value: unknown[]) => {
            const next = VIEWS.find((name) => value.includes(name));
            if (next) setSearch({ view: next });
          }}
        >
          {VIEWS.map((name) => (
            <ToggleGroupItem key={name} value={name}>
              {t.graph.views[name]}
            </ToggleGroupItem>
          ))}
        </ToggleGroup>
      </Choice>
      {search.view === "neighbourhood" ? (
        <Choice label={t.graph.depth}>
          <ToggleGroup
            aria-label={t.graph.depth}
            variant="outline"
            spacing={0}
            value={[String(search.depth)]}
            onValueChange={(value: unknown[]) => {
              if (value.includes("1")) setSearch({ depth: 1 });
              else if (value.includes("2")) setSearch({ depth: 2 });
            }}
          >
            <ToggleGroupItem value="1">{t.graph.depths[1]}</ToggleGroupItem>
            <ToggleGroupItem value="2">{t.graph.depths[2]}</ToggleGroupItem>
          </ToggleGroup>
        </Choice>
      ) : null}
      <div className="flex items-center gap-2 pb-2">
        <Switch id="graph-all" checked={search.all} onCheckedChange={(checked) => setSearch({ all: checked })} />
        <Label htmlFor="graph-all">{t.graph.showAll}</Label>
      </div>
    </>
  );
}

/** The type and horizon filters of the neighbourhood. */
function NeighbourhoodFilters({ search, setSearch }: { search: GraphSearch; setSearch: SetSearch }) {
  const t = useText();
  return (
    <div className="flex flex-wrap items-end gap-4">
      <Choice label={t.graph.types}>
        <ToggleGroup
          aria-label={t.graph.types}
          variant="outline"
          size="sm"
          spacing={1}
          className="flex-wrap"
          multiple
          value={search.types}
          onValueChange={(value: unknown[]) => setSearch({ types: NODE_TYPES.filter((type) => value.includes(type)) })}
        >
          {NODE_TYPES.map((type) => (
            <ToggleGroupItem key={type} value={type}>
              <TypeMark type={type} />
              {t.graph.typeNames[type]}
            </ToggleGroupItem>
          ))}
        </ToggleGroup>
      </Choice>
      <Choice label={t.graph.horizons}>
        <ToggleGroup
          aria-label={t.graph.horizons}
          variant="outline"
          size="sm"
          spacing={0}
          multiple
          value={search.horizons}
          onValueChange={(value: unknown[]) => setSearch({ horizons: HORIZONS.filter((name) => value.includes(name)) })}
        >
          {HORIZONS.map((name) => (
            <ToggleGroupItem key={name} value={name}>
              {t.plan.horizons[name]}
            </ToggleGroupItem>
          ))}
        </ToggleGroup>
      </Choice>
    </div>
  );
}

function Choice({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="flex flex-col gap-1.5">
      <span aria-hidden="true" className="text-sm font-medium">
        {label}
      </span>
      {children}
    </div>
  );
}

function NodeButton({ node, onSelect, current = false }: { node: GraphNode; onSelect: (id: string) => void; current?: boolean }) {
  const t = useText();
  return (
    <Button
      variant={current ? "secondary" : "ghost"}
      size="sm"
      aria-current={current ? "true" : undefined}
      aria-label={`${t.graph.select(node.label)}${node.title ? ` ${node.title}` : ""}`}
      className="w-full min-w-0 shrink justify-start"
      onClick={() => onSelect(node.id)}
    >
      <TypeMark type={node.type} />
      <span className="shrink-0 font-mono">{node.label}</span>{" "}
      {node.title ? <span className="truncate text-muted-foreground">{node.title}</span> : null}
    </Button>
  );
}

/** The execution card of an item with pull requests or of a pull request the dashboard knows (spec 237). */
function CardLink({ dashboard, node }: { dashboard: Dashboard; node: GraphNode }) {
  const t = useText();
  if (node.type === "item" && dashboard.items.some((item) => item.id === node.id && item.pull_requests.length > 0)) {
    return (
      <ExecutionLink item={node.id} label={t.delivery.openItemCard(node.id)}>
        {t.delivery.card}
      </ExecutionLink>
    );
  }
  const number = node.type === "pull-request" ? Number(node.id.replace(/^pr:/, "")) : Number.NaN;
  if (!Number.isInteger(number) || !hasCard(dashboard, number)) return null;
  return (
    <ExecutionLink pr={number} label={t.delivery.openCard(number)}>
      {t.delivery.card}
    </ExecutionLink>
  );
}

function Details({
  dashboard,
  index,
  node,
  group,
  onSelect,
}: {
  dashboard: Dashboard;
  index: GraphIndex;
  node: GraphNode;
  group: ShownNode | null;
  onSelect: (id: string) => void;
}) {
  const t = useText();
  if (group) {
    const pr = index.nodes.get(group.id.replace(/^files:/, ""));
    return (
      <Card>
        <CardHeader>
          <CardTitle>
            <h2>{t.graph.groupFiles(pr?.label ?? group.id)}</h2>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <FileList dashboard={dashboard} files={group.files ?? []} />
        </CardContent>
      </Card>
    );
  }
  const fileUrl = node.path ? githubUrl(dashboard, node.type === "spec" ? "tree" : "blob", node.path) : null;
  const files = node.type === "pull-request" ? pullRequestFiles(dashboard, node.id) : null;
  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <h2 className="flex items-center gap-2">
            <TypeMark type={node.type} />
            <span className="font-mono">{node.label}</span>
          </h2>
        </CardTitle>
        <p className="text-sm text-muted-foreground">{t.graph.typeNames[node.type]}</p>
      </CardHeader>
      <CardContent className="flex flex-col gap-4 text-sm">
        {node.title ? (
          <p className="font-medium">
            <Inline text={node.title} />
          </p>
        ) : null}
        <dl className="grid grid-cols-3 gap-x-3 gap-y-1.5">
          <dt className="text-muted-foreground">{t.graph.status}</dt>
          <dd className="col-span-2">{node.status ? <Status value={node.status} /> : t.graph.noStatus}</dd>
          <dt className="text-muted-foreground">{t.graph.horizonsLabel}</dt>
          <dd className="col-span-2">{node.horizons.length ? node.horizons.map((name) => t.plan.horizons[name]).join(", ") : t.graph.noHorizons}</dd>
          {node.path ? (
            <>
              <dt className="text-muted-foreground">{t.graph.path}</dt>
              <dd className="col-span-2 min-w-0 break-all">
                <ExternalLink href={fileUrl} mono>
                  {node.path}
                </ExternalLink>
              </dd>
            </>
          ) : null}
        </dl>
        {node.url ? <ExternalLink href={node.url}>{t.github.open}</ExternalLink> : null}
        <CardLink dashboard={dashboard} node={node} />
        {neighbours(index, node.id).map((links) => (
          <section key={`${links.kind}:${links.direction}`} className="flex flex-col gap-1">
            <h3 className="font-medium">
              {t.graph.links[`${links.kind}:${links.direction}`]} <span className="text-muted-foreground tabular-nums">({links.nodes.length})</span>
            </h3>
            <ul className="flex max-h-48 flex-col overflow-y-auto">
              {links.nodes.map((neighbour) => (
                <li key={neighbour.id}>
                  <NodeButton node={neighbour} onSelect={onSelect} />
                </li>
              ))}
            </ul>
          </section>
        ))}
        {files ? (
          <section className="flex flex-col gap-1">
            <h3 className="font-medium">{t.graph.changedFiles(files.length)}</h3>
            <FileList dashboard={dashboard} files={files} />
          </section>
        ) : null}
      </CardContent>
    </Card>
  );
}

function FileList({ dashboard, files }: { dashboard: Dashboard; files: string[] }) {
  const t = useText();
  if (files.length === 0) return <p className="text-muted-foreground">{t.graph.noFiles}</p>;
  return (
    <ul className="flex max-h-72 flex-col gap-0.5 overflow-y-auto font-mono text-xs">
      {files.map((file) => (
        <li key={file} className="break-all">
          <ExternalLink href={githubUrl(dashboard, "blob", file)} mono>
            {file}
          </ExternalLink>
        </li>
      ))}
    </ul>
  );
}

function ShownList({
  shown,
  selected,
  view,
  onSelect,
  onGroup,
}: {
  shown: Shown;
  selected: string;
  view: GraphSearch["view"];
  onSelect: (id: string) => void;
  onGroup: (group: ShownNode) => void;
}) {
  const t = useText();
  const types: (NodeType | "files")[] = [...NODE_TYPES, "files"];
  return (
    <section aria-labelledby="graph-shown" className="flex flex-col gap-3">
      <h2 id="graph-shown" className="border-b pb-2 font-medium">
        {t.graph.shownTitle} <span className="text-sm text-muted-foreground tabular-nums">({shown.nodes.length})</span>
      </h2>
      <div className="grid gap-x-6 gap-y-4 md:grid-cols-2 xl:grid-cols-3">
        {types.map((type) => {
          const nodes = shown.nodes.filter((node) => node.type === type);
          if (nodes.length === 0) return null;
          return (
            <section key={type} aria-labelledby={`graph-type-${type}`} className="flex min-w-0 flex-col gap-1">
              <h3 id={`graph-type-${type}`} className="flex items-center gap-2 text-sm font-medium">
                <TypeMark type={type === "files" ? "file" : type} />
                {t.graph.typeNames[type]} <span className="text-muted-foreground tabular-nums">({nodes.length})</span>
              </h3>
              <ul className="flex flex-col">
                {nodes.map((node) => (
                  <li key={node.id} className="flex min-w-0 items-center gap-2">
                    {node.type === "files" ? (
                      <Button variant="ghost" size="sm" className="w-full justify-start" onClick={() => onGroup(node)}>
                        <TypeMark type="file" />
                        {t.graph.files(node.files?.length ?? 0)}
                      </Button>
                    ) : (
                      <NodeButton node={{ ...node, type: node.type, horizons: [], path: null, url: null }} current={node.id === selected} onSelect={onSelect} />
                    )}
                    {node.status ? (
                      <span className="shrink-0">
                        <Status value={node.status} />
                      </span>
                    ) : null}
                    {view === "neighbourhood" && node.id !== selected ? (
                      <span className="shrink-0 text-xs text-muted-foreground">{t.graph.steps(node.rank)}</span>
                    ) : null}
                  </li>
                ))}
              </ul>
            </section>
          );
        })}
      </div>
    </section>
  );
}
