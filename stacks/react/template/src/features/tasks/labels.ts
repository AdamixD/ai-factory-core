import type { StatusOptions } from "@/components/blocks/data-table";
import type { TaskPriority, TaskStatus } from "@/domain/task";

// Texts of the tasks feature (product UI texts; the blocks bring their own).
export const STATUS: StatusOptions<TaskStatus> = {
  todo: { label: "To do", tone: "neutral" },
  in_progress: { label: "In progress", tone: "info" },
  review: { label: "In review", tone: "warning" },
  done: { label: "Done", tone: "success" },
};

export const PRIORITY: StatusOptions<TaskPriority> = {
  low: { label: "Low", tone: "neutral" },
  medium: { label: "Medium", tone: "info" },
  high: { label: "High", tone: "destructive" },
};

export const options = <T extends string>(labels: StatusOptions<T>) =>
  (Object.entries(labels) as Array<[T, { label: string }]>).map(([value, { label }]) => ({ value, label }));
