import { activityHandlers } from "./handlers/activity";
import { formulaHandlers } from "./handlers/formulas";
import { rawMaterialHandlers } from "./handlers/raw-materials";
import { settingsHandlers } from "./handlers/settings";
import { taskHandlers } from "./handlers/tasks";

export const handlers = [...taskHandlers, ...activityHandlers, ...settingsHandlers, ...rawMaterialHandlers, ...formulaHandlers];
