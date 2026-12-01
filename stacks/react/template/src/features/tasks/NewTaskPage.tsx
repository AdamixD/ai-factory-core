import { z } from "zod";
import { ApiError, createTask, TaskConflictSchema } from "@/api/tasks";
import { FormInput, FormPage, FormRadioGroup, FormSection, FormSelect, type SubmitResult } from "@/components/blocks/form-page";
import { useNavigateTo } from "@/components/blocks/navigation";
import { PageContainer, PageHeader } from "@/components/blocks/page";
import { toast } from "@/components/ui/toast";
import { OWNERS, TASK_PRIORITIES, TaskSchema } from "@/domain/task";
import { PRIORITY } from "./labels";

// Reference application (ai-factory-core ADR-0036): a create form built from the form page block
// – sections, the error summary, API errors on fields, the unsaved-changes guard.

// The form's fields are text; the schema checks and converts them to the domain's types.
const NewTaskForm = z.object({
  title: TaskSchema.shape.title,
  owner: z.enum(OWNERS, "Select an owner"),
  priority: z.enum(TASK_PRIORITIES, "Select a priority"),
  due: z
    .string()
    .trim()
    .min(1, "Enter a due date")
    .pipe(z.iso.date("Enter the due date as year-month-day, like 2026-12-24")),
  estimate: z
    .string()
    .trim()
    .min(1, "Enter the estimate in hours")
    .pipe(
      z.coerce
        .number<string>("Enter the estimate as a whole number of hours")
        .int("Enter the estimate as a whole number of hours")
        .min(1, "The estimate must be at least 1 hour")
        .max(80, "The estimate must be 80 hours or less"),
    ),
});

export function NewTaskPage() {
  const navigate = useNavigateTo();

  async function submit(values: z.output<typeof NewTaskForm>): Promise<SubmitResult | void> {
    try {
      const task = await createTask(values);
      toast.add({ title: "Task created", description: `${task.code} ${task.title}`, type: "success" });
    } catch (error) {
      const conflict = error instanceof ApiError ? TaskConflictSchema.safeParse(error.body) : undefined;
      if (conflict?.success) return { fieldErrors: { [conflict.data.field]: conflict.data.message } };
      return { formError: "The task could not be saved. Try again." };
    }
  }

  return (
    <PageContainer width="narrow">
      <PageHeader title="New task" description="Create a task for the team. You can change it later." />
      <FormPage
        schema={NewTaskForm}
        defaultValues={{ title: "", owner: undefined, priority: "medium", due: "", estimate: "" }}
        onSubmit={submit}
        onSuccess={() => navigate("/tasks")}
        submitLabel="Create task"
        cancelTo="/tasks"
      >
        <FormSection title="Task" description="What needs to be done.">
          <FormInput name="title" label="Title" description="Start with a verb, like “Review the supplier contract”." />
        </FormSection>
        <FormSection title="Planning" description="Who does it, how urgent it is and how long it takes.">
          <FormSelect name="owner" label="Owner" placeholder="Select an owner" options={OWNERS.map((owner) => ({ value: owner, label: owner }))} />
          <FormRadioGroup
            name="priority"
            label="Priority"
            options={TASK_PRIORITIES.map((value) => ({ value, label: PRIORITY[value].label }))}
          />
          <FormInput name="due" label="Due date" description="For example, 2026-12-24" width="medium" />
          <FormInput name="estimate" label="Estimate in hours" description="A whole number from 1 to 80" numeric width="short" />
        </FormSection>
      </FormPage>
    </PageContainer>
  );
}
