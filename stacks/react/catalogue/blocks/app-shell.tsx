import { ChevronsUpDownIcon, type LucideIcon } from "lucide-react";
import * as m from "motion/react-m";
import { Fragment, type ReactNode, useEffect } from "react";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from "@/components/ui/breadcrumb";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuGroup,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { ModeToggle } from "@/components/ui/mode-toggle";
import { MotionProvider, useMove } from "@/components/ui/motion";
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarInset,
  SidebarMenu,
  SidebarMenuBadge,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarProvider,
  SidebarRail,
  SidebarTrigger,
} from "@/components/ui/sidebar";
import { UiLabelsProvider } from "@/components/ui/labels";
import { ThemeProvider } from "@/components/ui/theme-provider";
import { Toaster } from "@/components/ui/toast";
import { TooltipProvider } from "@/components/ui/tooltip";
import { spring } from "@/styles/motion";
import { type Locale, LocaleProvider, useFormat, useMessages } from "./i18n";
import { Link, type LinkTo, useCrumbs, useCurrentPath } from "./navigation";

// App shell (ai-factory-core ADR-0036, variant "inset" chosen in the visual spike of spec 063):
// the content sits on a raised surface; the sidebar behind it is subdued (aesthetic rule E9),
// collapses to icons and becomes a sheet on narrow screens. The header holds the sidebar
// trigger, the breadcrumbs, the product's actions and the colour mode switch. Breadcrumbs, the
// active item and the document title follow the current route.

/** The providers every product mounts once around its router (src/app/App.tsx). */
export function AppProviders({ locale, children }: { locale: Locale; children: ReactNode }) {
  return (
    <ThemeProvider>
      <LocaleProvider locale={locale}>
        <ComponentLabels>
          <MotionProvider>
            <TooltipProvider>
              <Toaster>{children}</Toaster>
            </TooltipProvider>
          </MotionProvider>
        </ComponentLabels>
      </LocaleProvider>
    </ThemeProvider>
  );
}

/** The accessible names of catalogue components (sidebar, mode toggle, toast) in the locale. */
function ComponentLabels({ children }: { children: ReactNode }) {
  return <UiLabelsProvider labels={useMessages().ui}>{children}</UiLabelsProvider>;
}

export interface NavItem {
  title: string;
  to: LinkTo;
  icon: LucideIcon;
  /** A count shown next to the item (items waiting for the user). */
  badge?: number;
}

export interface NavGroup {
  title: string;
  items: NavItem[];
}

export interface ShellContext {
  /** Product or workspace name. */
  name: string;
  /** Second line: site, team or environment. */
  description?: string;
  icon: LucideIcon;
}

export interface ShellAccount {
  name: string;
  email?: string;
  /** Up to two letters shown when there is no picture. */
  initials: string;
  /** Menu items (`DropdownMenuItem` from @/components/ui/dropdown-menu): profile, sign out. */
  menu?: ReactNode;
}

export interface AppShellProps {
  /** Ends the document title: "<page> · <appName>". */
  appName: string;
  context: ShellContext;
  /** Other workspaces the user can switch to; the switcher appears when there are any. */
  contexts?: ShellContext[];
  onContextChange?: (context: ShellContext) => void;
  nav: NavGroup[];
  /** The signed-in user; an application without users (a read-only status view) leaves it out. */
  account?: ShellAccount;
  /** Product actions in the header, before the colour mode switch. */
  actions?: ReactNode;
  /** The current page (the router's outlet). */
  children: ReactNode;
}

function isActive(path: string, to: string): boolean {
  return to === "/" ? path === "/" : path === to || path.startsWith(`${to}/`);
}

function ContextBadge({ context }: { context: ShellContext }) {
  return (
    <>
      <span className="flex size-8 shrink-0 items-center justify-center rounded-lg bg-sidebar-primary text-sidebar-primary-foreground">
        <context.icon className="size-4" />
      </span>
      <span className="grid flex-1 text-left leading-tight">
        <span className="truncate font-semibold">{context.name}</span>
        {context.description ? <span className="truncate text-xs text-muted-foreground">{context.description}</span> : null}
      </span>
    </>
  );
}

function ContextSwitcher({ context, contexts, onContextChange }: Pick<AppShellProps, "context" | "contexts" | "onContextChange">) {
  const t = useMessages();
  if (!contexts?.length) {
    return (
      <SidebarMenu>
        <SidebarMenuItem>
          <SidebarMenuButton size="lg" render={<div />}>
            <ContextBadge context={context} />
          </SidebarMenuButton>
        </SidebarMenuItem>
      </SidebarMenu>
    );
  }
  return (
    <SidebarMenu>
      <SidebarMenuItem>
        <DropdownMenu>
          <DropdownMenuTrigger render={<SidebarMenuButton size="lg" />}>
            <ContextBadge context={context} />
            <ChevronsUpDownIcon className="ml-auto text-muted-foreground" />
          </DropdownMenuTrigger>
          <DropdownMenuContent align="start" className="min-w-56">
            <DropdownMenuGroup>
              <DropdownMenuLabel>{t.shell.switchContext}</DropdownMenuLabel>
              {contexts.map((item) => (
                <DropdownMenuItem key={item.name} onClick={() => onContextChange?.(item)}>
                  <item.icon />
                  {item.name}
                </DropdownMenuItem>
              ))}
            </DropdownMenuGroup>
          </DropdownMenuContent>
        </DropdownMenu>
      </SidebarMenuItem>
    </SidebarMenu>
  );
}

function AccountMenu({ account }: { account: ShellAccount }) {
  const person = (
    <>
      <Avatar className="size-8">
        <AvatarFallback>{account.initials}</AvatarFallback>
      </Avatar>
      <span className="grid flex-1 text-left leading-tight">
        <span className="truncate font-medium">{account.name}</span>
        {account.email ? <span className="truncate text-xs text-muted-foreground">{account.email}</span> : null}
      </span>
    </>
  );
  return (
    <SidebarMenu>
      <SidebarMenuItem>
        <DropdownMenu>
          <DropdownMenuTrigger render={<SidebarMenuButton size="lg" />}>
            {person}
            <ChevronsUpDownIcon className="ml-auto text-muted-foreground" />
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" side="right" className="min-w-56">
            <DropdownMenuGroup>
              <DropdownMenuLabel className="flex items-center gap-2 font-normal text-foreground">{person}</DropdownMenuLabel>
            </DropdownMenuGroup>
            {account.menu ? (
              <>
                <DropdownMenuSeparator />
                <DropdownMenuGroup>{account.menu}</DropdownMenuGroup>
              </>
            ) : null}
          </DropdownMenuContent>
        </DropdownMenu>
      </SidebarMenuItem>
    </SidebarMenu>
  );
}

function Navigation({ nav }: { nav: NavGroup[] }) {
  const path = useCurrentPath();
  const format = useFormat();
  return (
    <>
      {nav.map((group) => (
        <SidebarGroup key={group.title}>
          <SidebarGroupLabel>{group.title}</SidebarGroupLabel>
          <SidebarGroupContent>
            <SidebarMenu>
              {group.items.map((item) => (
                <SidebarMenuItem key={String(item.to)}>
                  <SidebarMenuButton
                    isActive={isActive(path, String(item.to))}
                    tooltip={item.title}
                    render={<Link to={item.to} />}
                  >
                    <item.icon />
                    <span>{item.title}</span>
                  </SidebarMenuButton>
                  {item.badge ? <SidebarMenuBadge className="tabular-nums">{format.number(item.badge)}</SidebarMenuBadge> : null}
                </SidebarMenuItem>
              ))}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>
      ))}
    </>
  );
}

function Crumbs() {
  const t = useMessages();
  const crumbs = useCrumbs();
  if (!crumbs.length) return null;
  return (
    <>
      <span aria-hidden className="mr-1 h-4 w-px shrink-0 bg-border" />
      <Breadcrumb aria-label={t.shell.breadcrumbs}>
        <BreadcrumbList>
          {crumbs.map((crumb, index) => (
            <Fragment key={crumb.path}>
              {index > 0 ? <BreadcrumbSeparator /> : null}
              <BreadcrumbItem>
                {index === crumbs.length - 1 ? (
                  <BreadcrumbPage>{crumb.title}</BreadcrumbPage>
                ) : (
                  <BreadcrumbLink render={<Link to={crumb.path as LinkTo} />}>{crumb.title}</BreadcrumbLink>
                )}
              </BreadcrumbItem>
            </Fragment>
          ))}
        </BreadcrumbList>
      </Breadcrumb>
    </>
  );
}

function useDocumentTitle(appName: string) {
  const crumbs = useCrumbs();
  const page = crumbs.at(-1)?.title;
  useEffect(() => {
    document.title = page ? `${page} · ${appName}` : appName;
  }, [page, appName]);
}

export function AppShell({ appName, context, contexts, onContextChange, nav, account, actions, children }: AppShellProps) {
  const t = useMessages();
  const path = useCurrentPath();
  const move = useMove();
  useDocumentTitle(appName);
  return (
    <SidebarProvider>
      <a
        href="#main-content"
        className="sr-only z-50 rounded-lg bg-background px-3 py-2 font-medium focus:not-sr-only focus:fixed focus:top-2 focus:left-2"
      >
        {t.shell.skipToContent}
      </a>
      <Sidebar variant="inset" collapsible="icon" aria-label={t.shell.navigation}>
        <SidebarHeader>
          <ContextSwitcher context={context} contexts={contexts} onContextChange={onContextChange} />
        </SidebarHeader>
        <SidebarContent>
          <Navigation nav={nav} />
        </SidebarContent>
        {account ? (
          <SidebarFooter>
            <AccountMenu account={account} />
          </SidebarFooter>
        ) : null}
        <SidebarRail />
      </Sidebar>
      <SidebarInset id="main-content" tabIndex={-1} className="outline-none">
        <header className="flex h-12 shrink-0 items-center gap-2 border-b px-4">
          <SidebarTrigger className="-ml-1" />
          <Crumbs />
          <div className="ml-auto flex items-center gap-1">
            {actions}
            <ModeToggle />
          </div>
        </header>
        <MotionProvider>
          <m.div
            key={path}
            className="flex flex-1 flex-col p-6"
            initial={{ opacity: 0, ...move({ y: 8 }) }}
            animate={{ opacity: 1, ...move({ y: 0 }) }}
            transition={spring.small}
          >
            {children}
          </m.div>
        </MotionProvider>
      </SidebarInset>
    </SidebarProvider>
  );
}
