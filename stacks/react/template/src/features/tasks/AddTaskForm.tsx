import { PlusIcon } from "lucide-react";
import { type FormEvent, useId, useState } from "react";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Field, FieldError, FieldLabel } from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import { toast } from "@/components/ui/toast";
import { type NewTask, NewTaskSchema } from "@/domain/task";

// A form in a dialog: catalogue components only (Dialog, Field, Input, Button), the
// error is announced next to the field, and a toast confirms the result.
export function AddTaskForm({ onAdd }: { onAdd: (task: NewTask) => Promise<void> }) {
  const [open, setOpen] = useState(false);
  const [title, setTitle] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const inputId = useId();
  const errorId = useId();

  function changeOpen(next: boolean) {
    setOpen(next);
    if (!next) {
      setTitle("");
      setError(null);
    }
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const parsed = NewTaskSchema.safeParse({ title });
    if (!parsed.success) {
      setError(parsed.error.issues[0]?.message ?? "Invalid title");
      return;
    }
    setError(null);
    setBusy(true);
    try {
      await onAdd(parsed.data);
      changeOpen(false);
      toast.add({ title: "Task added", description: parsed.data.title, type: "success" });
    } catch {
      setError("The task could not be saved. Try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <Dialog open={open} onOpenChange={changeOpen}>
      <DialogTrigger render={<Button />}>
        <PlusIcon data-icon="inline-start" />
        New task
      </DialogTrigger>
      <DialogContent>
        <form noValidate onSubmit={submit} className="flex flex-col gap-6">
          <DialogHeader>
            <DialogTitle>New task</DialogTitle>
            <DialogDescription>The task is saved in the mock API until the product has a backend.</DialogDescription>
          </DialogHeader>
          <Field data-invalid={error !== null || undefined}>
            <FieldLabel htmlFor={inputId}>Title</FieldLabel>
            <Input
              id={inputId}
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              aria-invalid={error !== null}
              aria-describedby={error ? errorId : undefined}
            />
            {error && <FieldError id={errorId}>{error}</FieldError>}
          </Field>
          <DialogFooter>
            <DialogClose render={<Button variant="outline" />}>Cancel</DialogClose>
            <Button type="submit" disabled={busy}>
              Add task
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
