import { type ReactNode, useState } from "react";
import {
  AlertDialog,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";
import { Spinner } from "@/components/ui/spinner";
import { useMessages } from "./i18n";

// Confirmation of an irreversible or important action (ai-factory-core ADR-0036, UX standard
// UX-ACT-03): the title asks the question with the verb and the count ("Delete 3 tasks?"), the
// description says what happens and whether it can be undone, and the confirm button repeats
// the verb ("Delete 3 tasks"). While the action runs the dialog stays open, cannot be closed
// and the confirm button shows that it is pending, so the action cannot run twice; if the action
// fails, the dialog stays open and says so.

export interface ConfirmDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  /** A question with the verb and the object: "Delete 3 tasks?" */
  title: string;
  /** What happens, and whether and how it can be undone. */
  description: ReactNode;
  /** Repeats the verb of the title: "Delete 3 tasks". */
  confirmLabel: string;
  /** The action is destructive (delete, archive, revoke): the confirm button says so. */
  destructive?: boolean;
  /** Runs the action; the dialog closes when it resolves and stays open when it throws. */
  onConfirm: () => void | Promise<void>;
}

export function ConfirmDialog({ open, onOpenChange, title, description, confirmLabel, destructive, onConfirm }: ConfirmDialogProps) {
  const t = useMessages();
  const [pending, setPending] = useState(false);
  const [failed, setFailed] = useState(false);

  async function confirm() {
    if (pending) return;
    setPending(true);
    setFailed(false);
    try {
      await onConfirm();
      onOpenChange(false);
    } catch {
      setFailed(true); // the dialog stays open and says so; the user can try again or cancel
    } finally {
      setPending(false);
    }
  }

  return (
    <AlertDialog open={open} onOpenChange={(next) => (pending ? undefined : onOpenChange(next))}>
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>{title}</AlertDialogTitle>
          <AlertDialogDescription>{description}</AlertDialogDescription>
        </AlertDialogHeader>
        {failed ? (
          <p role="alert" className="text-destructive">
            {t.confirm.failed}
          </p>
        ) : null}
        <AlertDialogFooter>
          <AlertDialogCancel disabled={pending}>{t.confirm.cancel}</AlertDialogCancel>
          <Button variant={destructive ? "destructive" : "default"} aria-busy={pending || undefined} disabled={pending} onClick={confirm}>
            {pending ? <Spinner data-icon="inline-start" aria-hidden /> : null}
            {confirmLabel}
          </Button>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  );
}
