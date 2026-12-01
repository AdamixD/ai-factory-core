import { HistoryIcon } from "lucide-react";
import { listActivity } from "@/api/activity";
import { type DataColumn, DataTable, type StatusOptions, statusColumn, textColumn } from "@/components/blocks/data-table";
import { PageContainer, PageHeader } from "@/components/blocks/page";
import { EmptyState } from "@/components/blocks/states";
import { ACTIVITY_ACTIONS, type Activity, type ActivityAction } from "@/domain/activity";
import { activitySearch } from "./search";
import { When } from "./When";

// Reference application (ai-factory-core ADR-0036): a data table in server mode – the API
// searches, filters, sorts and pages; the table keeps that state in the URL.

const ACTIONS: StatusOptions<ActivityAction> = {
  created: { label: "Created", tone: "info" },
  updated: { label: "Updated", tone: "neutral" },
  completed: { label: "Completed", tone: "success" },
  commented: { label: "Commented", tone: "neutral" },
  assigned: { label: "Assigned", tone: "warning" },
};

const columns: DataColumn<Activity>[] = [
  { ...textColumn<Activity>("at", "When", { hideable: false }), cell: ({ getValue }) => <When value={String(getValue())} /> },
  textColumn<Activity>("actor", "Who"),
  statusColumn<Activity, ActivityAction>("action", "What", { options: ACTIONS }),
  textColumn<Activity>("task", "Task", { variant: "mono" }),
  textColumn<Activity>("summary", "Summary", { sortable: false }),
];

// Stable between renders, as the data table asks.
const filters = { action: { title: "Action", options: ACTIVITY_ACTIONS.map((value) => ({ value, label: ACTIONS[value].label })) } };
const getRowId = (entry: Activity) => entry.id;
const rowLabel = (entry: Activity) => `${entry.task} ${entry.action}`;

export function ActivityPage() {
  return (
    <PageContainer>
      <PageHeader title="Activity" description="What happened to the tasks, newest first." />
      <DataTable
        mode="server"
        label="Activity"
        fetchPage={listActivity}
        columns={columns}
        search={activitySearch}
        searchPlaceholder="Search activity"
        getRowId={getRowId}
        rowLabel={rowLabel}
        filters={filters}
        empty={<EmptyState icon={<HistoryIcon />} title="No activity yet" description="Changes to tasks appear here." />}
      />
    </PageContainer>
  );
}
