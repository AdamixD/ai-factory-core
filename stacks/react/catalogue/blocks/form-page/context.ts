import { createContext, useContext } from "react";

// Shared by the form page and its fields: the prefix of the fields' element ids, so that the
// error summary links to the right control (UX-FORM-02).

export const FormIdContext = createContext("form");

export function fieldId(prefix: string, name: string): string {
  return `${prefix}-${name.replace(/[^\w-]/g, "-")}`;
}

export function useFieldId(name: string): string {
  return fieldId(useContext(FormIdContext), name);
}
