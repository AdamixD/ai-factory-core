import { cn } from "cn";
import type { ReactNode } from "react";
import { Separator } from "@/components/ui/separator";

// Page layout (ai-factory-core ADR-0036): every page has one header with its title (the only
// h1, UX-NAV-02), a short description and at most one primary action; content sections share a
// two-column layout (what the section is about on the left, its fields or content on the right).

/** The content area of a page: width and spacing of every screen. */
export function PageContainer({ children, className, width = "wide" }: { children: ReactNode; className?: string; width?: "wide" | "narrow" }) {
  return (
    <div className={cn("mx-auto flex w-full flex-col gap-6", width === "narrow" ? "max-w-4xl" : "max-w-7xl", className)}>
      {children}
    </div>
  );
}

/** The title of the page (h1), its description and its actions (one primary at most). */
export function PageHeader({ title, description, actions }: { title: string; description?: ReactNode; actions?: ReactNode }) {
  return (
    <header className="flex flex-wrap items-end justify-between gap-4">
      <div className="flex min-w-0 flex-col gap-1">
        <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
        {description ? <p className="text-muted-foreground">{description}</p> : null}
      </div>
      {actions ? <div className="flex shrink-0 items-center gap-2">{actions}</div> : null}
    </header>
  );
}

/** One section: its title and description on the left, its content on the right (one column on narrow screens). */
export function PageSection({
  title,
  description,
  children,
  id,
}: {
  title: string;
  description?: ReactNode;
  children: ReactNode;
  id?: string;
}) {
  const headingId = id ? `${id}-title` : undefined;
  return (
    <section aria-labelledby={headingId} className="grid gap-x-10 gap-y-4 py-6 md:grid-cols-3">
      <div className="flex flex-col gap-1">
        <h2 id={headingId} className="font-medium">
          {title}
        </h2>
        {description ? <p className="text-muted-foreground">{description}</p> : null}
      </div>
      <div className="flex min-w-0 flex-col gap-6 md:col-span-2">{children}</div>
    </section>
  );
}

/** Sections separated by rules. */
export function PageSections({ children }: { children: ReactNode }) {
  const items = (Array.isArray(children) ? children : [children]).filter(Boolean);
  return (
    <div className="flex flex-col">
      {items.map((child, index) => (
        <div key={index}>
          {index > 0 ? <Separator /> : null}
          {child}
        </div>
      ))}
    </div>
  );
}
