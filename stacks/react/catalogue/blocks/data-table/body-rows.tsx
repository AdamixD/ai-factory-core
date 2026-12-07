import * as m from "motion/react-m";
import type { ComponentProps, ReactNode } from "react";
import { Skeleton } from "@/components/ui/skeleton";
import { TableCell, TableRow } from "@/components/ui/table";
import { spring } from "@/styles/motion";

// The body views every mode of the data table shares (ai-factory-core ADR-0036, UX standard
// UX-STATE-01..04): a table row with motion, a state that spans the whole row, and skeleton rows
// in the shape of the table.

export const MotionRow = m.create(TableRow);

export type RowMotion = Pick<ComponentProps<typeof MotionRow>, "initial" | "animate" | "exit" | "transition">;

/**
 * A state view fades in and leaves at once (nothing stale stays on screen or in the DOM), so a
 * state gives way to the rows with motion (spec 063 FR-006).
 */
export const fade: RowMotion = {
  initial: { opacity: 0 },
  animate: { opacity: 1 },
  exit: { opacity: 0, transition: { duration: 0 } },
  transition: spring.small,
};

/** A state (loading failed, empty, no results) in one cell across every column. */
export function StateRow({ columns, children, motion }: { columns: number; children: ReactNode; motion: RowMotion }) {
  return (
    <MotionRow className="hover:bg-transparent" {...motion}>
      <TableCell colSpan={columns} className="p-0 whitespace-normal">
        {children}
      </TableCell>
    </MotionRow>
  );
}

/** Skeleton rows in the shape of the table; the first cell announces the loading once. */
export function LoadingRows({ columns, rows, label, motion }: { columns: number; rows: number; label: string; motion: RowMotion }) {
  return (
    <>
      {Array.from({ length: rows }, (_, index) => (
        <MotionRow key={`loading-${index}`} className="hover:bg-transparent" {...motion}>
          {Array.from({ length: columns }, (_, cell) => (
            <TableCell key={cell}>
              {index === 0 && cell === 0 ? (
                <span className="sr-only" role="status">
                  {label}
                </span>
              ) : null}
              <Skeleton className="h-4 w-full max-w-32" />
            </TableCell>
          ))}
        </MotionRow>
      ))}
    </>
  );
}
