import { CircleAlertIcon } from "lucide-react";
import { Alert, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { type Dashboard, githubUrl, jiraUrl, type OwnerRef, ticketOf } from "@/domain/dashboard";
import { type Owner, ownerOf, refLabel, refTitle } from "@/domain/owner";
import { useText } from "@/lib/text";
import { ExternalLink } from "@/lib/view";

// The item and the epic of a pull request as links to their GitHub issues (spec 620): the cells of
// Work's and Delivery's columns and the execution card's badges, in the dashboard's existing looks
// (mono link, outline badge), so a later colour change restyles them. With a Jira tracker each ID is
// followed by its ticket's key (spec 621, ADR-0116): muted mono text linking to the ticket, no colour, no logo.

export type OwnerPart = "item" | "epic";

/** A link to an item's or an epic's GitHub issue, named for screen readers by its title, then its Jira key. */
export function RefLink({ dashboard, value }: { dashboard: Dashboard; value: OwnerRef }) {
  const t = useText();
  const label = refLabel(value);
  return (
    <span className="inline-flex flex-wrap items-center gap-x-2">
      <ExternalLink href={githubUrl(dashboard, "issues", value.issue)} mono label={t.owner.link(label, refTitle(dashboard, value))}>
        {label}
      </ExternalLink>
      <TicketLink dashboard={dashboard} label={label} />
    </span>
  );
}

/** The Jira key of an item, an epic or an issue by its label, as a muted link to the ticket; nothing without one. */
export function TicketLink({ dashboard, label }: { dashboard: Dashboard; label: string }) {
  const t = useText();
  const ticket = ticketOf(dashboard, label);
  if (!ticket || !dashboard.tracker) return null;
  return (
    <ExternalLink href={jiraUrl(dashboard.tracker, ticket.key)} mono muted label={t.owner.ticket(ticket.key)}>
      {ticket.key}
    </ExternalLink>
  );
}

/** Why the Jira keys are missing, once on Work and Delivery; nothing without a tracker or with its keys. */
export function TrackerNotice({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const { tracker } = dashboard;
  if (!tracker || tracker.available) return null;
  return (
    <Alert>
      <CircleAlertIcon />
      <AlertTitle>{t.tracker.unavailable(tracker.reason ?? "–")}</AlertTitle>
    </Alert>
  );
}

/** One owner cell: the link, "–" without one, or "–, next snapshot" for a live pull request the snapshot does not know. */
export function OwnerCell({ dashboard, owner, part }: { dashboard: Dashboard; owner: Owner; part: OwnerPart }) {
  const t = useText();
  if (owner.kind === "pending") return <span className="text-muted-foreground">{t.source.nextSnapshot}</span>;
  const found = owner.kind === "known" ? (part === "item" ? owner.item : owner.epic) : null;
  return found ? <RefLink dashboard={dashboard} value={found} /> : <span className="text-muted-foreground">{t.owner.none}</span>;
}

/** The execution card's item and epic, as outline badges next to the pull request's number. */
export function OwnerBadges({ dashboard, issue }: { dashboard: Dashboard; issue: number | null }) {
  const t = useText();
  const owner = ownerOf(dashboard, issue);
  if (owner.kind !== "known") return null;
  const badge = (value: OwnerRef, name: (label: string, title: string) => string) => (
    <Badge variant="outline" className="font-mono">
      <ExternalLink href={githubUrl(dashboard, "issues", value.issue)} label={name(refLabel(value), refTitle(dashboard, value))}>
        {refLabel(value)}
      </ExternalLink>
      <TicketLink dashboard={dashboard} label={refLabel(value)} />
    </Badge>
  );
  return (
    <>
      {badge(owner.item, t.owner.itemBadge)}
      {owner.epic ? badge(owner.epic, t.owner.epicBadge) : null}
    </>
  );
}
