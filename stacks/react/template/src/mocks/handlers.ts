import { activityHandlers } from "./handlers/activity";
import { settingsHandlers } from "./handlers/settings";
import { taskHandlers } from "./handlers/tasks";

export const handlers = [...taskHandlers, ...activityHandlers, ...settingsHandlers];
