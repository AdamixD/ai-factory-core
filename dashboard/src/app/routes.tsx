import {
  createHashHistory,
  createMemoryHistory,
  createRootRoute,
  createRoute,
  createRouter,
  lazyRouteComponent,
  Outlet,
  RouterProvider,
  type RouterHistory,
} from "@tanstack/react-router";
import {
  BookOpenIcon,
  FileCheckIcon,
  GaugeIcon,
  GitBranchIcon,
  GitCompareIcon,
  GitPullRequestIcon,
  KanbanIcon,
  LayoutDashboardIcon,
  ListChecksIcon,
  NetworkIcon,
} from "lucide-react";
import { useState } from "react";
import { useDashboard } from "@/api/dashboard";
import { AppShell, type NavGroup } from "@/components/blocks/app-shell";
import { routeSearch } from "@/components/blocks/navigation";
import { NotFound, RouteError, RoutePending } from "@/components/blocks/states";
import { BranchPage } from "@/features/branch/BranchPage";
import { ExecutionPage } from "@/features/delivery/ExecutionPage";
import { deliverySearch, executionSearch } from "@/features/delivery/search";
import { graphSearch } from "@/features/graph/search";
import { OverviewPage } from "@/features/overview/OverviewPage";
import { overviewRouteSearch } from "@/features/overview/search";
import { PlanPage } from "@/features/plan/PlanPage";
import { planSearch } from "@/features/plan/search";
import { ChangesPage, DecisionsPage, FindingsPage, RequirementsPage } from "@/features/registers/RegisterPages";
import { changesSearch, decisionsSearch, findingsSearch, requirementsSearch } from "@/features/registers/search";
import { workSearch } from "@/features/work/search";
import { WorkPage } from "@/features/work/WorkPage";
import { type Text, useText } from "@/lib/text";
import { LocaleSwitch } from "./Header";

// The routes of the dashboard (ai-factory-core ADR-0035, ADR-0062): the only file that imports
// the router. A hash history, so the same bundle works on GitHub Pages under a sub-path and from
// `factory dashboard` without server routes. Titles follow the chosen language.

function Shell() {
  const t = useText();
  const { data } = useDashboard();
  const local = data?.generated.mode === "local";
  const nav: NavGroup[] = [
    {
      title: t.app.nav.repository,
      items: [
        { title: t.pages.overview, to: "/", icon: LayoutDashboardIcon },
        { title: t.pages.plan, to: "/plan", icon: KanbanIcon },
        { title: t.pages.work, to: "/work", icon: GitPullRequestIcon },
        { title: t.pages.delivery, to: "/delivery", icon: GaugeIcon },
        { title: t.pages.graph, to: "/graph", icon: NetworkIcon },
        ...(local ? [{ title: t.pages.branch, to: "/branch" as const, icon: GitBranchIcon }] : []),
      ],
    },
    {
      title: t.app.nav.registers,
      items: [
        { title: t.pages.requirements, to: "/requirements", icon: ListChecksIcon },
        { title: t.pages.decisions, to: "/decisions", icon: BookOpenIcon },
        { title: t.pages.changes, to: "/changes", icon: GitCompareIcon },
        { title: t.pages.findings, to: "/findings", icon: FileCheckIcon },
      ],
    },
  ];
  // The sidebar names the tool, never the repository, whose name can be long (spec 579): the
  // repository is in the line under each page header, and the tab title ends with its name.
  const repository = data?.repository.name;
  const short = repository ? repository.slice(repository.lastIndexOf("/") + 1) || repository : null;
  return (
    <AppShell
      appName={short ? `${t.app.name} · ${short}` : t.app.name}
      context={{ name: t.app.name, description: data ? (local ? t.app.local : t.app.snapshot) : undefined, icon: LayoutDashboardIcon }}
      nav={nav}
      actions={<LocaleSwitch />}
    >
      <Outlet />
    </AppShell>
  );
}

function routeTree(titles: Text["pages"]) {
  const root = createRootRoute({ component: Shell });
  const page = (path: string, title: string) => ({ getParentRoute: () => root, path, staticData: { title } });
  return root.addChildren([
    createRoute({ ...page("/", titles.overview), ...routeSearch(overviewRouteSearch), component: OverviewPage }),
    createRoute({ ...page("plan", titles.plan), ...routeSearch(planSearch), component: PlanPage }),
    createRoute({ ...page("work", titles.work), ...routeSearch(workSearch), component: WorkPage }),
    createRoute({ ...page("branch", titles.branch), component: BranchPage }),
    // The chart library (recharts, the sparklines of spec 643) loads with Delivery only.
    createRoute({
      ...page("delivery", titles.delivery),
      ...routeSearch(deliverySearch),
      component: lazyRouteComponent(() => import("@/features/delivery/DeliveryPage"), "DeliveryPage"),
    }),
    // Under /delivery, so the sidebar keeps Delivery marked while a card is open.
    createRoute({ ...page("delivery/execution", titles.execution), ...routeSearch(executionSearch), component: ExecutionPage }),
    // Cytoscape.js loads with the graph tab only (spec 236).
    createRoute({
      ...page("graph", titles.graph),
      ...routeSearch(graphSearch),
      component: lazyRouteComponent(() => import("@/features/graph/GraphPage"), "GraphPage"),
    }),
    createRoute({ ...page("requirements", titles.requirements), ...routeSearch(requirementsSearch), component: RequirementsPage }),
    createRoute({ ...page("decisions", titles.decisions), ...routeSearch(decisionsSearch), component: DecisionsPage }),
    createRoute({ ...page("changes", titles.changes), ...routeSearch(changesSearch), component: ChangesPage }),
    createRoute({ ...page("findings", titles.findings), ...routeSearch(findingsSearch), component: FindingsPage }),
  ]);
}

function createAppRouter(history: RouterHistory, titles: Text["pages"]) {
  return createRouter({
    routeTree: routeTree(titles),
    history,
    defaultPendingComponent: RoutePending,
    defaultErrorComponent: RouteError,
    defaultNotFoundComponent: NotFound,
    scrollRestoration: true,
  });
}

declare module "@tanstack/react-router" {
  interface Register {
    router: ReturnType<typeof createAppRouter>;
  }
}

/** The dashboard's router; `initialPath` starts it in memory at that path (tests). */
export function AppRouter({ initialPath }: { initialPath?: string }) {
  const titles = useText().pages;
  // Made once per language: App mounts it again (`key`) when the language changes, so the
  // breadcrumbs and the document title follow it; the hash keeps the current page.
  const [router] = useState(() =>
    createAppRouter(initialPath ? createMemoryHistory({ initialEntries: [initialPath] }) : createHashHistory(), titles),
  );
  return <RouterProvider router={router} />;
}
