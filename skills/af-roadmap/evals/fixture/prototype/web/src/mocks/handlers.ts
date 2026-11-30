import { formulaHandlers } from "./handlers/formulas";
import { rawMaterialHandlers } from "./handlers/raw-materials";
import { taskHandlers } from "./handlers/tasks";

export const handlers = [...taskHandlers, ...rawMaterialHandlers, ...formulaHandlers];
