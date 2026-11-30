import { type FormEvent, useId, useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { type NewTask, NewTaskSchema } from "@/domain/task";

export function AddTaskForm({ onAdd }: { onAdd: (task: NewTask) => Promise<void> }) {
  const [title, setTitle] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const inputId = useId();
  const errorId = useId();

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
      setTitle("");
    } catch {
      setError("The task could not be saved. Try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <form noValidate onSubmit={submit} className="flex flex-col gap-2">
      <Label htmlFor={inputId}>New task</Label>
      <div className="flex gap-2">
        <Input
          id={inputId}
          value={title}
          onChange={(event) => setTitle(event.target.value)}
          aria-invalid={error !== null}
          aria-describedby={error ? errorId : undefined}
        />
        <Button type="submit" disabled={busy}>
          Add task
        </Button>
      </div>
      {error && (
        <p id={errorId} role="alert" className="text-label text-destructive">
          {error}
        </p>
      )}
    </form>
  );
}
