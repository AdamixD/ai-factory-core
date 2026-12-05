import type { RowData } from "@tanstack/react-table";
import type { LucideIcon } from "lucide-react";
import { XIcon } from "lucide-react";
import { AnimatePresence } from "motion/react";
import * as m from "motion/react-m";
import { type ReactNode, useState } from "react";
import { Button } from "@/components/ui/button";
import { MotionProvider, useMove } from "@/components/ui/motion";
import { Separator } from "@/components/ui/separator";
import { toast } from "@/components/ui/toast";
import { exit, spring } from "@/styles/motion";
import { ConfirmDialog } from "../confirm-dialog";
import { useMessages } from "../i18n";

// Bulk actions on the selected rows (ai-factory-core ADR-0036, UX-TABLE-06, UX-ACT-03): a
// floating bar shows the count and the actions; an irreversible action asks for confirmation
// first; the result is announced by a toast and the selection is cleared.

export interface BulkAction<TData> {
  label: string;
  icon?: LucideIcon;
  /** Deleting, archiving or another destructive action. */
  destructive?: boolean;
  /** Ask first: the confirmation for these rows (UX-ACT-03). Required for irreversible actions. */
  confirm?: (rows: TData[]) => { title: string; description: ReactNode; confirmLabel: string };
  /** Runs the action; returns the text of the toast that reports the result. */
  run: (rows: TData[]) => Promise<string> | string;
}

export function BulkActionBar<TData extends RowData>({
  rows,
  actions,
  onClear,
}: {
  rows: TData[];
  actions: BulkAction<TData>[];
  onClear: () => void;
}) {
  const t = useMessages();
  const move = useMove();
  const [asking, setAsking] = useState<BulkAction<TData> | null>(null);
  const [running, setRunning] = useState(false);

  /**
   * Runs the action and reports the result once: a success by a toast; a failure by a toast,
   * or, for a confirmed action, by the confirmation dialog, which stays open and says so.
   * The selection is kept on failure, so the user can try again.
   */
  async function run(action: BulkAction<TData>, confirmed = false) {
    setRunning(true);
    try {
      toast.add({ title: await action.run(rows), type: "success" });
      onClear();
    } catch (error) {
      if (confirmed) throw error; // ConfirmDialog shows the failure
      toast.add({ title: t.table.bulkFailed, type: "error" });
    } finally {
      setRunning(false);
    }
  }

  const confirmation = asking?.confirm?.(rows);
  return (
    <MotionProvider>
      <div className="pointer-events-none fixed inset-x-0 bottom-6 z-40 flex justify-center px-4">
        <AnimatePresence>
          {rows.length > 0 ? (
            <m.div
              key="bulk-actions"
              role="toolbar"
              aria-label={t.table.bulkActions}
              className="pointer-events-auto flex items-center gap-1 rounded-xl border bg-popover p-1.5 pl-3 text-popover-foreground shadow-lg"
              initial={{ opacity: 0, ...move({ y: 16, scale: 0.96 }) }}
              animate={{ opacity: 1, ...move({ y: 0, scale: 1 }) }}
              exit={{ opacity: 0, ...move({ y: 12, scale: 0.98 }), transition: exit }}
              transition={spring.small}
            >
              <span className="tabular-nums" aria-live="polite">
                {t.table.selected(rows.length)}
              </span>
              <Separator orientation="vertical" className="mx-1 data-vertical:h-5" />
              {actions.map((action) => (
                <Button
                  key={action.label}
                  variant="ghost"
                  size="sm"
                  disabled={running}
                  className={action.destructive ? "text-destructive" : undefined}
                  onClick={() => (action.confirm ? setAsking(action) : void run(action))}
                >
                  {action.icon ? <action.icon data-icon="inline-start" /> : null}
                  {action.label}
                </Button>
              ))}
              <Button variant="ghost" size="icon-sm" aria-label={t.table.clearSelection} onClick={onClear}>
                <XIcon />
              </Button>
            </m.div>
          ) : null}
        </AnimatePresence>
      </div>
      {asking && confirmation ? (
        <ConfirmDialog
          open
          onOpenChange={(open) => (open ? undefined : setAsking(null))}
          title={confirmation.title}
          description={confirmation.description}
          confirmLabel={confirmation.confirmLabel}
          destructive={asking.destructive}
          onConfirm={() => run(asking, true)}
        />
      ) : null}
    </MotionProvider>
  );
}
