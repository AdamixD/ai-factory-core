import {
  createBrowserHistory,
  createMemoryHistory,
  createRootRoute,
  createRoute,
  createRouter,
  Outlet,
  Navigate,
  RouterProvider,
  type RouterHistory,
} from "@tanstack/react-router";
import { ActivityIcon, BoxesIcon, LayoutGridIcon, ListTodoIcon, LogOutIcon, SettingsIcon } from "lucide-react";
import { useState } from "react";
import { AppShell, type NavGroup } from "@/components/blocks/app-shell";
import { routeSearch } from "@/components/blocks/navigation";
import { NotFound, RouteError, RoutePending } from "@/components/blocks/states";
import { DropdownMenuItem } from "@/components/ui/dropdown-menu";
import { ActivityPage } from "@/features/activity/ActivityPage";
import { activitySearch } from "@/features/activity/search";
import { WorkspaceSettingsPage } from "@/features/settings/WorkspaceSettingsPage";
import { NewTaskPage } from "@/features/tasks/NewTaskPage";
import { tasksSearch } from "@/features/tasks/search";
import { TasksPage } from "@/features/tasks/TasksPage";
import { CatalogueShowcase } from "./CatalogueShowcase";

// The routes of the product (ai-factory-core ADR-0035): the only file that imports the router.
// Routes are defined in code; `staticData.title` names a page for the breadcrumbs and the
// document title; a page that keeps state in the URL validates it with `routeSearch`. Features
// navigate with Link, useUrlState and useRouteParams from @/components/blocks/navigation.

const nav: NavGroup[] = [
  {
    title: "Operate",
    items: [
      { title: "Tasks", to: "/tasks", icon: ListTodoIcon },
      { title: "Activity", to: "/activity", icon: ActivityIcon },
    ],
  },
  {
    title: "Administration",
    items: [
      { title: "Settings", to: "/settings", icon: SettingsIcon },
      { title: "UI catalogue", to: "/catalogue", icon: LayoutGridIcon },
    ],
  },
];

function Shell() {
  return (
    <AppShell
      appName="Product"
      context={{ name: "Product", description: "Reference application", icon: BoxesIcon }}
      nav={nav}
      account={{
        name: "Anna Nowak",
        email: "anna.nowak@example.com",
        initials: "AN",
        menu: (
          <DropdownMenuItem>
            <LogOutIcon />
            Sign out
          </DropdownMenuItem>
        ),
      }}
    >
      <Outlet />
    </AppShell>
  );
}

const root = createRootRoute({ component: Shell });

const home = createRoute({ getParentRoute: () => root, path: "/", component: () => <Navigate to="/tasks" replace /> });
const tasks = createRoute({ getParentRoute: () => root, path: "tasks", staticData: { title: "Tasks" } });
const taskList = createRoute({ getParentRoute: () => tasks, path: "/", ...routeSearch(tasksSearch), component: TasksPage });
const newTask = createRoute({ getParentRoute: () => tasks, path: "new", staticData: { title: "New task" }, component: NewTaskPage });
const activity = createRoute({
  getParentRoute: () => root,
  path: "activity",
  staticData: { title: "Activity" },
  ...routeSearch(activitySearch),
  component: ActivityPage,
});
const settings = createRoute({
  getParentRoute: () => root,
  path: "settings",
  staticData: { title: "Settings" },
  component: WorkspaceSettingsPage,
});
const catalogue = createRoute({
  getParentRoute: () => root,
  path: "catalogue",
  staticData: { title: "UI catalogue" },
  component: CatalogueShowcase,
});

const routeTree = root.addChildren([home, tasks.addChildren([taskList, newTask]), activity, settings, catalogue]);

function createAppRouter(history: RouterHistory) {
  return createRouter({
    routeTree,
    history,
    defaultPendingComponent: RoutePending,
    defaultErrorComponent: RouteError,
    defaultNotFoundComponent: NotFound,
    scrollRestoration: true,
  });
}

const router = createAppRouter(createBrowserHistory());

declare module "@tanstack/react-router" {
  interface Register {
    router: typeof router;
  }
}

/** The product's router; `initialPath` starts it in memory at that path (tests). */
export function AppRouter({ initialPath }: { initialPath?: string }) {
  const [instance] = useState(() =>
    initialPath ? createAppRouter(createMemoryHistory({ initialEntries: [initialPath] })) : router,
  );
  return <RouterProvider router={instance} />;
}
