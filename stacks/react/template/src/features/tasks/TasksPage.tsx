import { CheckCheckIcon, ListTodoIcon, PlusIcon, Trash2Icon } from "lucide-react";
import { useEffect, useState } from "react";
import { deleteTasks, listTasks, setTaskStatus } from "@/api/tasks";
import { ConfirmDialog } from "@/components/blocks/confirm-dialog";
import {
  actionsColumn,
  type BulkAction,
  type DataColumn,
  DataTable,
  dateColumn,
  numberColumn,
  statusColumn,
  textColumn,
} from "@/components/blocks/data-table";
import { ButtonLink } from "@/components/blocks/navigation";
import { PageContainer, PageHeader } from "@/components/blocks/page";
import { EmptyState } from "@/components/blocks/states";
import { toast } from "@/components/ui/toast";
import { OWNERS, type Task } from "@/domain/task";
import { options, PRIORITY, STATUS } from "./labels";
import { tasksSearch } from "./search";

// Reference application (ai-factory-core ADR-0024, ADR-0036): a list page built from the blocks
// – page header, data table in client mode with faceted filters, row actions and bulk actions.
// Copy this shape for the product's lists; delete the slice when the product has its own.

const plural = (n: number) => `${n} ${n === 1 ? "task" : "tasks"}`;

export function TasksPage() {
  const [tasks, setTasks] = useState<Task[]>();
  const [failed, setFailed] = useState(false);
  const [deleting, setDeleting] = useState<Task | null>(null);

  const [attempt, setAttempt] = useState(0);
  const reload = () => setAttempt((n) => n + 1);

  useEffect(() => {
    let current = true;
    listTasks().then(
      (rows) => current && setTasks(rows),
      () => current && setFailed(true),
    );
    return () => {
      current = false;
    };
  }, [attempt]);

  function retry() {
    setFailed(false);
    setTasks(undefined);
    reload();
  }

  async function complete(rows: Task[]) {
    await setTaskStatus(
      rows.map((row) => row.id),
      "done",
    );
    reload();
    return `${plural(rows.length)} marked as done`;
  }

  async function remove(rows: Task[]) {
    await deleteTasks(rows.map((row) => row.id));
    reload();
    return `${plural(rows.length)} deleted`;
  }

  const columns: DataColumn<Task>[] = [
    textColumn<Task>("code", "Code", { variant: "mono", hideable: false }),
    textColumn<Task>("title", "Title", { variant: "strong", hideable: false }),
    statusColumn<Task, Task["status"]>("status", "Status", { options: STATUS }),
    textColumn<Task>("owner", "Owner", { variant: "muted" }),
    statusColumn<Task, Task["priority"]>("priority", "Priority", { options: PRIORITY }),
    dateColumn<Task>("due", "Due"),
    numberColumn<Task>("estimate", "Estimate (h)", { style: "integer" }),
    actionsColumn<Task>({
      label: (task) => task.code,
      actions: (task) => [
        {
          label: "Mark as done",
          icon: <CheckCheckIcon />,
          onSelect: () =>
            void complete([task]).then(
              (message) => toast.add({ title: message, type: "success" }),
              () => toast.add({ title: "The task could not be updated. Try again.", type: "error" }),
            ),
        },
        { label: "Delete", icon: <Trash2Icon />, destructive: true, onSelect: () => setDeleting(task) },
      ],
    }),
  ];

  const bulkActions: BulkAction<Task>[] = [
    { label: "Mark as done", icon: CheckCheckIcon, run: complete },
    {
      label: "Delete",
      icon: Trash2Icon,
      destructive: true,
      confirm: (rows) => ({
        title: `Delete ${plural(rows.length)}?`,
        description: "The tasks and their history are removed for everyone. This cannot be undone.",
        confirmLabel: `Delete ${plural(rows.length)}`,
      }),
      run: remove,
    },
  ];

  return (
    <PageContainer>
      <PageHeader
        title="Tasks"
        description="Everything the team is working on, newest first."
        actions={
          <ButtonLink to="/tasks/new">
            <PlusIcon data-icon="inline-start" />
            New task
          </ButtonLink>
        }
      />
      <DataTable
        mode="client"
        label="Tasks"
        data={tasks}
        error={failed}
        onRetry={retry}
        columns={columns}
        search={tasksSearch}
        searchPlaceholder="Search tasks"
        searchText={(task) => `${task.code} ${task.title}`}
        getRowId={(task) => task.id}
        rowLabel={(task) => task.code}
        filters={{
          status: { title: "Status", options: options(STATUS) },
          owner: { title: "Owner", options: OWNERS.map((owner) => ({ value: owner, label: owner })) },
          priority: { title: "Priority", options: options(PRIORITY) },
        }}
        selection={{ actions: bulkActions }}
        empty={
          <EmptyState
            icon={<ListTodoIcon />}
            title="No tasks yet"
            description="Tasks the team creates appear here."
            action={
              <ButtonLink to="/tasks/new">
                <PlusIcon data-icon="inline-start" />
                New task
              </ButtonLink>
            }
          />
        }
      />
      {deleting ? (
        <ConfirmDialog
          open
          onOpenChange={(open) => (open ? undefined : setDeleting(null))}
          title={`Delete ${deleting.code}?`}
          description={`"${deleting.title}" and its history are removed for everyone. This cannot be undone.`}
          confirmLabel={`Delete ${deleting.code}`}
          destructive
          onConfirm={async () => {
            toast.add({ title: await remove([deleting]), type: "success" });
          }}
        />
      ) : null}
    </PageContainer>
  );
}
