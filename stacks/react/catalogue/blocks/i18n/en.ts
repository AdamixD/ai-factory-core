// English texts of the catalogue blocks (ai-factory-core ADR-0036). Every visible text of a
// block comes from a dictionary; `pl.ts` has the same keys (a unit test compares them). A
// product does not change these texts: it passes its own texts (titles, labels, descriptions)
// through the blocks' properties.

const plural = new Intl.PluralRules("en");
const count = (n: number, one: string, other: string) =>
  `${n.toLocaleString("en")} ${plural.select(n) === "one" ? one : other}`;

export const en = {
  ui: {
    toggleSidebar: "Toggle sidebar",
    sidebar: "Navigation",
    switchToDark: "Switch to dark mode",
    switchToLight: "Switch to light mode",
    closeToast: "Close toast",
  },
  shell: {
    breadcrumbs: "Breadcrumbs",
    switchContext: "Switch workspace",
    navigation: "Navigation",
    skipToContent: "Skip to main content",
  },
  states: {
    emptyTitle: "Nothing here yet",
    noResultsTitle: "No results",
    noResultsDescription: "No records match the search or the filters.",
    clearFilters: "Clear filters",
    loading: "Loading",
    errorTitle: "Something went wrong",
    errorDescription: "The data could not be loaded.",
    retry: "Try again",
    notFoundTitle: "Page not found",
    notFoundDescription: "The address may be mistyped, or the page has moved.",
    backHome: "Go to the start page",
  },
  table: {
    search: "Search",
    reset: "Reset",
    view: "View",
    columns: "Columns",
    sortAscending: "Sort ascending",
    sortDescending: "Sort descending",
    clearSorting: "Clear sorting",
    rowsPerPage: "Rows per page",
    page: (page: number, pages: number) => `Page ${page} of ${pages}`,
    firstPage: "First page",
    previousPage: "Previous page",
    nextPage: "Next page",
    lastPage: "Last page",
    rows: (n: number) => count(n, "row", "rows"),
    selected: (n: number) => `${n.toLocaleString("en")} selected`,
    selectedOf: (n: number, total: number) => `${n.toLocaleString("en")} of ${count(total, "row", "rows")} selected`,
    selectAll: "Select all rows on this page",
    selectRow: (label: string) => `Select ${label}`,
    selectCount: (min: number, max: number) =>
      min === max ? `Select ${min.toLocaleString("en")}` : `Select ${min.toLocaleString("en")} to ${max.toLocaleString("en")}`,
    selectedOfMax: (n: number, max: number) => `${n.toLocaleString("en")} of ${max.toLocaleString("en")} selected`,
    selection: "Selection",
    clearSelection: "Clear selection",
    bulkActions: "Actions for the selected rows",
    rowActions: (label: string) => `Actions for ${label}`,
    filterSelected: (n: number) => `${n.toLocaleString("en")} selected`,
    noFilterMatch: "No matching values",
    actions: "Actions",
    bulkFailed: "The action failed. Try again.",
    errorDescription: "The data could not be loaded. Your search and filters are kept.",
  },
  confirm: {
    cancel: "Cancel",
    failed: "The action could not be completed. Try again or cancel.",
  },
  form: {
    errorSummaryTitle: "There is a problem",
    optional: "(optional)",
    save: "Save",
    saving: "Saving…",
    cancel: "Cancel",
    saveChanges: "Save changes",
    noChanges: "No changes to save",
    saved: "Changes saved",
    unsavedTitle: "Leave without saving?",
    unsavedDescription: "The changes on this page are lost if you leave now.",
    leave: "Leave without saving",
    stay: "Stay on this page",
    submitFailed: "The changes could not be saved. Try again.",
    errorPrefix: "Error:",
  },
} as const;

/** Widens the literal strings of `en` so that other locales can have their own words. */
type Widen<T> = T extends string ? string : T extends (...args: infer A) => string ? (...args: A) => string : { [K in keyof T]: Widen<T[K]> };

export type Messages = Widen<typeof en>;
