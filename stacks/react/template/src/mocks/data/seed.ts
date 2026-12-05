import { ACTIVITY_ACTIONS, type Activity } from "@/domain/activity";
import type { Settings } from "@/domain/settings";
import { OWNERS, TASK_PRIORITIES, TASK_STATUSES, type Task } from "@/domain/task";

// Deterministic mock data of the reference application: the same 120 tasks and 600 activity
// entries on every start, so screenshots and end-to-end tests are stable.

function random(seed: number) {
  let state = seed;
  return () => {
    state = (state * 1_103_515_245 + 12_345) % 2_147_483_648;
    return state / 2_147_483_648;
  };
}

const VERBS = ["Review", "Update", "Prepare", "Check", "Approve", "Draft", "Plan", "Test", "Document", "Archive"];
const OBJECTS = [
  "supplier contract",
  "stability report",
  "label artwork",
  "safety data sheet",
  "batch record",
  "cost estimate",
  "release notes",
  "audit findings",
  "training plan",
  "customer brief",
  "pilot results",
  "quality checklist",
];

export function seedTasks(): Task[] {
  const next = random(42);
  const pick = <T,>(items: readonly T[]) => items[Math.floor(next() * items.length)] as T;
  return Array.from({ length: 120 }, (_, i) => {
    const day = new Date(Date.UTC(2026, 10, 1) + Math.floor(next() * 90) * 86_400_000);
    return {
      id: String(i + 1),
      code: `TSK-${String(1001 + i)}`,
      title: `${pick(VERBS)} ${pick(OBJECTS)}`,
      status: pick(TASK_STATUSES),
      owner: pick(OWNERS),
      priority: pick(TASK_PRIORITIES),
      due: day.toISOString().slice(0, 10),
      estimate: 1 + Math.floor(next() * 40),
    };
  });
}

export function seedActivity(tasks: Task[]): Activity[] {
  const next = random(7);
  const pick = <T,>(items: readonly T[]) => items[Math.floor(next() * items.length)] as T;
  const start = Date.UTC(2026, 11, 1, 9, 0);
  return Array.from({ length: 600 }, (_, i) => {
    const task = pick(tasks);
    const action = pick(ACTIVITY_ACTIONS);
    return {
      id: String(i + 1),
      at: new Date(start - i * 37 * 60_000).toISOString(),
      actor: pick(OWNERS),
      action,
      task: task.code,
      summary: `${task.title} – ${action}`,
    };
  });
}

export const defaultSettings: Settings = {
  workspaceName: "Product",
  contactEmail: "team@example.com",
  dailyDigest: true,
  notifyOnAssign: false,
  density: "comfortable",
};
