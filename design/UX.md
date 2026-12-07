---
version: 1.0.0
name: AI Factory UX standard
description: Behaviour rules for every AI Factory application with a UI; each rule names its source, the catalogue part that implements it and its check (spec 063, ADR-0036, FR-23).
---

# UX standard of the AI Factory organisation

How screens behave, as rules every product with a UI follows (FR-23, ADR-0036). The UI
catalogue implements them – blocks and components in `web/src/components/` – and the
checks named under each rule enforce the automated ones; the rest are the reference for the
UI review (axis `ui` of `af-code-review`). Products receive this file as `.factory/design/UX.md`
and never change it: a rule that does not fit is a request to ai-factory-core.

Each rule has an ID (`UX-<AREA>-<NN>`, stable: a retired rule keeps its number), a
**Rule** written as MUST / MUST NOT (SHOULD only where judgement is needed), its
**Source**, the catalogue part that **Implements** it, and how it is **Checked**:
`unit:` or `e2e:` a test of the stack by file and title (paths of a product), or
`review (ui)`. A rule with both has tests for the parts a test can check; the rest of the rule
(wording, placement, judgement) is reviewed.

## Sources and licences

- Rules marked GOV.UK are adapted from the GOV.UK Design System
  (https://design-system.service.gov.uk/). Contains public sector information licensed under
  the Open Government Licence v3.0
  (https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The adaptation
  does not imply endorsement by the Government Digital Service.
- Rules marked Carbon paraphrase guidance of the Carbon Design System
  (https://carbondesignsystem.com/patterns/overview/, © IBM) in our own words; only the
  links are taken from it.
- Rules marked AI Factory are the organisation's own decisions (spec 063).

## Forms

### UX-FORM-01 Validate when the form is submitted
**Rule:** Validation MUST run when the user submits, not while they type a first answer; after a failed submit, a corrected field MUST clear its error as it changes.
**Source:** GOV.UK Design System – Recover from validation errors (adapted, OGL v3.0): https://design-system.service.gov.uk/patterns/validation/
**Implemented by:** `FormPage`, `SettingsPage` (form-page block)
**Checked by:** unit: web/src/components/blocks/form-page/form-page.test.tsx › lists every error in a focused summary with links, and next to each field; unit: web/src/components/blocks/form-page/form-page.test.tsx › validates on submit, then clears an error as the field is corrected

### UX-FORM-02 Summarise the problems
**Rule:** A failed submit MUST show an error summary titled "There is a problem" above the form, list every error as a link to its field, and move the focus to the summary.
**Source:** GOV.UK Design System – Error summary (adapted, OGL v3.0): https://design-system.service.gov.uk/components/error-summary/
**Implemented by:** `FormPage` error summary (form-page block)
**Checked by:** unit: web/src/components/blocks/form-page/form-page.test.tsx › lists every error in a focused summary with links, and next to each field; e2e: web/e2e/new-task.spec.ts › the error summary lists the problems, takes the focus and links to the fields

### UX-FORM-03 Show each error at its field
**Rule:** Each invalid field MUST show its message between its label (and hint) and the control, say how to fix the answer ("Enter a title"), be marked invalid, and be prefixed "Error:" for screen readers; browser validation bubbles MUST NOT appear.
**Source:** GOV.UK Design System – Error message (adapted, OGL v3.0): https://design-system.service.gov.uk/components/error-message/
**Implemented by:** form fields of the form-page block (`noValidate` form)
**Checked by:** unit: web/src/components/blocks/form-page/form-page.test.tsx › lists every error in a focused summary with links, and next to each field; review (ui)

### UX-FORM-04 Mark optional fields, not required ones
**Rule:** Fields MUST be required unless marked "(optional)" after the label; required fields MUST NOT carry asterisks.
**Source:** GOV.UK Design System – Question pages (adapted, OGL v3.0): https://design-system.service.gov.uk/patterns/question-pages/
**Implemented by:** `optional` property of the form fields
**Checked by:** unit: web/src/components/blocks/form-page/form-page.test.tsx › explains an out-of-range value and marks optional fields; review (ui)

### UX-FORM-05 Size fields for the expected answer
**Rule:** The width of a text field MUST suggest the length of the answer (short for codes and numbers, medium for names and dates, full for free text).
**Source:** GOV.UK Design System – Text input (adapted, OGL v3.0): https://design-system.service.gov.uk/components/text-input/
**Implemented by:** `width` property of `FormInput`
**Checked by:** review (ui)

### UX-FORM-06 Ask for numbers in text fields
**Rule:** Numbers MUST be asked for in text fields that open the numeric keyboard (`inputmode`), never in `type="number"` fields; the schema converts and checks them.
**Source:** GOV.UK Design System – Text input (adapted, OGL v3.0): https://design-system.service.gov.uk/components/text-input/
**Implemented by:** `numeric` property of `FormInput`
**Checked by:** review (ui)

### UX-FORM-07 Explain the format in hint text
**Rule:** A field that expects a format MUST show an example in its hint text under the label ("For example, 2026-12-24"); placeholders MUST NOT carry instructions.
**Source:** GOV.UK Design System – Dates (adapted, OGL v3.0): https://design-system.service.gov.uk/patterns/dates/
**Implemented by:** `description` property of the form fields
**Checked by:** review (ui)

### UX-FORM-08 Keep what the user entered
**Rule:** Entered values MUST stay after a validation error or a rejected save; errors returned by the API MUST be shown at their fields and in the summary.
**Source:** GOV.UK Design System – Recover from validation errors (adapted, OGL v3.0): https://design-system.service.gov.uk/patterns/validation/
**Implemented by:** `onSubmit` result `fieldErrors` of `FormPage`
**Checked by:** unit: web/src/components/blocks/form-page/form-page.test.tsx › shows errors from the API on their fields and keeps the values; e2e: web/e2e/new-task.spec.ts › a duplicate title from the API is shown on the field and the values stay; unit: web/src/components/blocks/form-page/form-page.test.tsx › reports a save that throws in the summary and keeps the values

### UX-FORM-09 Show that a save is running
**Rule:** While a submit runs, its button MUST show that it is pending and MUST NOT submit again.
**Source:** GOV.UK Design System – Button (adapted, OGL v3.0): https://design-system.service.gov.uk/components/button/
**Implemented by:** submit button of `FormPage` and `SettingsPage`
**Checked by:** unit: web/src/components/blocks/form-page/form-page.test.tsx › shows the pending state and submits once

### UX-FORM-10 Ask before unsaved changes are lost
**Rule:** Leaving a form with unsaved changes MUST ask for confirmation inside the application and through the browser's prompt when the tab closes; a successful save MUST NOT ask.
**Source:** AI Factory
**Implemented by:** `useLeaveGuard` (navigation block) in `FormPage`
**Checked by:** unit: web/src/components/blocks/form-page/form-page.test.tsx › asks before leaving with unsaved changes; unit: web/src/components/blocks/form-page/form-page.test.tsx › does not ask after a successful save; e2e: web/e2e/new-task.spec.ts › leaving with unsaved changes asks first; review (ui)

### UX-FORM-11 Group fields into sections
**Rule:** Related fields MUST be grouped into sections with a title and a short description on the left and the fields on the right; a page MUST have one save action. Settings that outgrow one page (more than about five sections) MUST be split into sub-pages, one route per group, each with its own save.
**Source:** Carbon Design System – Forms (paraphrased): https://carbondesignsystem.com/building-blocks/core/patterns/forms
**Implemented by:** `FormSection` / `PageSection` (form-page and page blocks)
**Checked by:** review (ui)

### UX-FORM-12 Save settings only after a change
**Rule:** On a settings page "Save changes" MUST be enabled only after a change, with "No changes to save" next to it until then (UX-ACT-05), and a successful save MUST be confirmed by a toast.
**Source:** AI Factory
**Implemented by:** `SettingsPage` (form-page block)
**Checked by:** unit: web/src/components/blocks/form-page/form-page.test.tsx › enables saving only after a change and confirms the save by a toast; e2e: web/e2e/settings.spec.ts › settings are saved after a change

## Actions

### UX-ACT-01 One primary action, named by its verb
**Rule:** A screen MUST have at most one primary button; buttons MUST say what happens with a verb ("Create task", not "OK").
**Source:** GOV.UK Design System – Button (adapted, OGL v3.0): https://design-system.service.gov.uk/components/button/; Carbon Design System – Common actions (paraphrased): https://carbondesignsystem.com/building-blocks/core/patterns/common-actions
**Implemented by:** `PageHeader` action slot (page block), `Button`; the action of the data table's short mode is secondary (outline) unless `primary` is set
**Checked by:** unit: web/src/components/blocks/data-table/short-table.test.tsx › draws the action as a secondary button unless it is the page's one primary action (UX-ACT-01); review (ui)

### UX-ACT-02 Destructive actions look destructive
**Rule:** Destructive actions MUST use the destructive style and come last among their peers.
**Source:** Carbon Design System – Common actions (paraphrased): https://carbondesignsystem.com/building-blocks/core/patterns/common-actions
**Implemented by:** `destructive` variants of `Button`, row actions and bulk actions
**Checked by:** review (ui)

### UX-ACT-03 Confirm irreversible actions
**Rule:** An irreversible action MUST ask first: the title asks the question with the verb and the count ("Delete 3 tasks?"), the description says what happens and whether it can be undone, and the confirm button repeats the verb ("Delete 3 tasks"); the result MUST be reported, and a failure MUST keep the dialog open and say so.
**Source:** Carbon Design System – Dialogs (paraphrased): https://carbondesignsystem.com/building-blocks/core/patterns/dialogs
**Implemented by:** `ConfirmDialog` (confirm-dialog block), `confirm` of bulk actions
**Checked by:** unit: web/src/components/blocks/data-table/data-table.test.tsx › runs a confirmed bulk action on the selected rows and reports it; e2e: web/e2e/tasks.spec.ts › selected tasks are deleted after a confirmation and the result is announced; unit: web/src/components/blocks/confirm-dialog.test.tsx › keeps the dialog open and says so when the action fails; unit: web/src/components/blocks/data-table/data-table.test.tsx › keeps the confirmation open and says so when a confirmed action fails, without a second report; unit: web/src/components/blocks/data-table/data-table.test.tsx › reports a failed action by a toast and keeps the selection; review (ui)

### UX-ACT-04 Links go, buttons do
**Rule:** Controls that navigate MUST be links (`Link`, `ButtonLink`); controls that change data MUST be buttons.
**Source:** AI Factory
**Implemented by:** `Link`, `ButtonLink` (navigation block); the action of the short mode of `DataTable` (`ButtonLink`)
**Checked by:** e2e: web/e2e/shell.spec.ts › navigation, breadcrumbs and the title follow the route; unit: web/src/components/blocks/data-table/short-table.test.tsx › opens the action's link with the ticked rows in table order; review (ui)

### UX-ACT-05 Explain disabled controls
**Rule:** Controls SHOULD stay enabled and explain a problem when used; a control that MUST be disabled has its reason visible nearby.
**Source:** Carbon Design System – Disabled states (paraphrased): https://carbondesignsystem.com/building-blocks/core/patterns/disabled-states
**Implemented by:** form-page and data-table blocks, including the short mode (the disabled action and checkboxes at the maximum, with the hint next to the action)
**Checked by:** unit: web/src/components/blocks/data-table/short-table.test.tsx › disables the unticked rows at the maximum and says why next to the action; review (ui)

### UX-ACT-06 Show read-only values as text
**Rule:** Values the user cannot change MUST be shown as text, not as disabled fields.
**Source:** Carbon Design System – Read-only states (paraphrased): https://carbondesignsystem.com/building-blocks/core/patterns/read-only-states
**Implemented by:** page and form-page blocks
**Checked by:** review (ui)

## Feedback

### UX-FEED-01 Report results by toast
**Rule:** The result of an action MUST be announced by a toast that says what happened, in the past tense with the count ("2 tasks deleted").
**Source:** Carbon Design System – Notifications (paraphrased): https://carbondesignsystem.com/building-blocks/core/patterns/notifications
**Implemented by:** `toast` (catalogue), bulk actions of the data-table block, `SettingsPage`
**Checked by:** e2e: web/e2e/tasks.spec.ts › selected tasks are deleted after a confirmation and the result is announced; review (ui)

### UX-FEED-02 Keep lasting messages on the page
**Rule:** A message the user must act on or read later MUST be an inline alert on the page, not a toast.
**Source:** Carbon Design System – Notifications (paraphrased): https://carbondesignsystem.com/building-blocks/core/patterns/notifications
**Implemented by:** `Alert` (catalogue)
**Checked by:** review (ui)

## States

### UX-STATE-01 Explain an empty data set
**Rule:** A list without records MUST say what will appear and offer to create the first record.
**Source:** Carbon Design System – Empty states (paraphrased): https://carbondesignsystem.com/building-blocks/core/patterns/empty-states
**Implemented by:** `EmptyState` (states block), `empty` of `DataTable`
**Checked by:** unit: web/src/components/blocks/data-table/data-table.test.tsx › shows the empty state of an empty data set; e2e: web/e2e/states.spec.ts › the tasks table without any data; e2e: web/e2e/states.spec.ts › the activity table without any data; review (ui)

### UX-STATE-02 Tell no results from no data
**Rule:** When the search or filters match nothing, the list MUST say so and offer to clear them, distinct from an empty data set.
**Source:** Carbon Design System – Empty states (paraphrased): https://carbondesignsystem.com/building-blocks/core/patterns/empty-states; Carbon Design System – Filtering (paraphrased): https://carbondesignsystem.com/building-blocks/core/patterns/filtering
**Implemented by:** `NoResults` (states block)
**Checked by:** unit: web/src/components/blocks/data-table/data-table.test.tsx › searches after typing stops and tells no results from an empty data set; e2e: web/e2e/tasks.spec.ts › search text with reserved characters is kept exactly

### UX-STATE-03 Keep the layout while loading
**Rule:** Loading MUST keep the layout with skeletons in the shape of the content and announce it once to screen readers.
**Source:** Carbon Design System – Loading (paraphrased): https://carbondesignsystem.com/building-blocks/core/patterns/loading
**Implemented by:** `LoadingState`, `RoutePending` (states block), `FormPageLoading` (form-page block), loading rows and footer of `DataTable`
**Checked by:** review (ui); unit: web/src/components/blocks/data-table/data-table.test.tsx › shows the loading state until the page arrives; unit: web/src/components/blocks/data-table/data-table.test.tsx › shows no row count and no paging until the page arrives (UX-STATE-03, UX-TABLE-02); unit: web/src/components/blocks/form-page/form-page.test.tsx › keeps the shape of a form page while loading: sections and the footer, announced once (UX-STATE-03); unit: web/src/features/settings/WorkspaceSettingsPage.test.tsx › keeps the shape of the form page: sections and the footer, no table rows (UX-STATE-03); e2e: web/e2e/states.spec.ts › the tasks table while loading; e2e: web/e2e/states.spec.ts › the activity table while loading; e2e: web/e2e/states.spec.ts › settings while loading

### UX-STATE-04 Recover from errors
**Rule:** A failure MUST say what could not be done, keep the user's input and filters, and offer a retry.
**Source:** GOV.UK Design System – There is a problem with the service pages (adapted, OGL v3.0): https://design-system.service.gov.uk/patterns/problem-with-the-service-pages/
**Implemented by:** `ErrorState`, `RouteError` (states block); the error text of `DataTable` says the search and filters are kept
**Checked by:** unit: web/src/components/blocks/data-table/data-table.test.tsx › shows the error state with a retry; unit: web/src/components/blocks/data-table/data-table.test.tsx › shows no row count and no paging after a failed load, and says the search and filters are kept; unit: web/src/components/blocks/states.test.tsx › says only that the data could not be loaded by default (UX-STATE-04, UX-TEXT-02); unit: web/src/components/blocks/data-table/data-table.test.tsx › shows the error state and retries with the same query; unit: web/src/components/blocks/states.test.tsx › shows a loading error inside the shell and retries the route; unit: web/src/components/blocks/data-table/data-table.test.tsx › says in Polish that the search and filters are kept after a failed load; unit: web/src/components/blocks/states.test.tsx › says it in Polish, without filters, with the Polish dictionary; e2e: web/e2e/states.spec.ts › the tasks table when loading fails, in Polish; e2e: web/e2e/states.spec.ts › settings when loading fails, in Polish; e2e: web/e2e/states.spec.ts › the tasks table when loading fails; e2e: web/e2e/states.spec.ts › the activity table when loading fails; e2e: web/e2e/states.spec.ts › settings when loading fails

### UX-STATE-05 Handle unknown addresses
**Rule:** An unknown address MUST show a not-found page inside the application with a way back.
**Source:** GOV.UK Design System – Page not found pages (adapted, OGL v3.0): https://design-system.service.gov.uk/patterns/page-not-found-pages/
**Implemented by:** `NotFound` (states block) as the router's not-found view
**Checked by:** e2e: web/e2e/shell.spec.ts › an unknown address shows the not-found page inside the shell

## Tables

### UX-TABLE-01 Lists of records use the data table
**Rule:** A list of records MUST use the data-table block: the naming column first in strong text, codes in the monospace face, row actions in one menu at the end.
**Source:** Carbon Design System – Data table (paraphrased): https://carbondesignsystem.com/building-blocks/core/components/data-table
**Implemented by:** `DataTable` and its column helpers (data-table block); `mode: "short"` for short lists of one parent record
**Checked by:** review (ui)

### UX-TABLE-02 Page long lists
**Rule:** Lists MUST be paged with 25 rows by default (10, 25, 50, 100), showing the number of rows and the page of all pages; a list of at most 25 records of one parent record MAY use the short mode of the data table instead, which is not paged.
**Source:** Carbon Design System – Pagination (paraphrased): https://carbondesignsystem.com/building-blocks/core/components/pagination
**Implemented by:** pagination of `DataTable` (shown once the data is known); `mode: "short"` and `SHORT_MODE_LIMIT` (data-table block)
**Checked by:** unit: web/src/components/blocks/data-table/data-table.test.tsx › shows the first page of 25 rows and the total; unit: web/src/components/blocks/data-table/data-table.test.tsx › shows no row count and no paging until the page arrives (UX-STATE-03, UX-TABLE-02); unit: web/src/components/blocks/data-table/short-table.test.tsx › shows every row of a short table without a toolbar, selection or paging; unit: web/src/components/blocks/data-table/short-table.test.tsx › reports a short table above the limit in development and still shows every row

### UX-TABLE-03 Align numbers
**Rule:** Numbers and amounts MUST align to the end with tabular figures and be formatted for the locale.
**Source:** GOV.UK Design System – Table (adapted, OGL v3.0): https://design-system.service.gov.uk/components/table/
**Implemented by:** `numberColumn` (data-table block), `useFormat` (i18n block)
**Checked by:** e2e: web/e2e/tasks.spec.ts › numbers are end-aligned with tabular figures (E3, UX-TABLE-03); unit: web/src/components/blocks/i18n/i18n.test.tsx › format numbers, amounts and dates for the locale

### UX-TABLE-04 Never show status by colour alone
**Rule:** A status MUST show its label next to its colour.
**Source:** Carbon Design System – Status indicators (paraphrased): https://carbondesignsystem.com/building-blocks/core/patterns/status-indicators
**Implemented by:** `statusColumn`, `StatusBadge` (data-table block)
**Checked by:** unit: web/src/components/blocks/data-table/data-table.test.tsx › shows a status with its label, never by colour alone; unit: web/eslint.rules.test.ts › rejects a status shown by colour alone (E10)

### UX-TABLE-05 Switch to server mode for large lists
**Rule:** A list of more than 1,000 records MUST be fetched a page at a time from the API (server mode).
**Source:** AI Factory
**Implemented by:** `mode` of `DataTable`; the `data` property documents the limit
**Checked by:** review (ui)

### UX-TABLE-06 Act only on visible selections
**Rule:** Row selection MUST be opt-in; bulk actions MUST act only on rows selected in the current view, and a new search, filter, sort or page MUST clear the selection; in the short mode every row stays visible, so a sort keeps it.
**Source:** Carbon Design System – Data table (paraphrased): https://carbondesignsystem.com/building-blocks/core/components/data-table
**Implemented by:** `selection` of `DataTable`, `BulkActionBar`; `selection` of the short mode
**Checked by:** unit: web/src/components/blocks/data-table/data-table.test.tsx › selects the whole page and clears the selection on a new query; unit: web/src/components/blocks/data-table/short-table.test.tsx › keeps the selection of a short table when it is sorted

### UX-TABLE-07 Sort by one column
**Rule:** Sorting MUST be chosen in the column header, by one column at a time, ascending first, and announced with `aria-sort`.
**Source:** Carbon Design System – Data table (paraphrased): https://carbondesignsystem.com/building-blocks/core/components/data-table
**Implemented by:** `SortHeader` (data-table block); local sorting of the short mode
**Checked by:** unit: web/src/components/blocks/data-table/data-table.test.tsx › sorts every column ascending first, then descending; unit: web/src/components/blocks/data-table/data-table.test.tsx › restores filters, sorting and the page from the URL; unit: web/src/components/blocks/data-table/short-table.test.tsx › sorts a short table ascending first without changing the address

## Filtering and search

### UX-FILTER-01 Keep the view in the URL
**Rule:** Search, filters, sorting, the page and the page size MUST live in the URL, so that a copied link opens the same view; an invalid or outdated value MUST fall back to its default without an error.
**Source:** AI Factory
**Implemented by:** `tableSearch`, `useUrlState`, `routeSearch` (data-table and navigation blocks)
**Checked by:** unit: web/src/components/blocks/data-table/data-table.test.tsx › falls back from an unknown filter value and a page beyond the last; e2e: web/e2e/tasks.spec.ts › filters, sorting and the page survive a copied URL; e2e: web/e2e/tasks.spec.ts › an outdated URL falls back to valid defaults; e2e: web/e2e/activity.spec.ts › server mode keeps its query in the URL

### UX-FILTER-02 Filter inline with visible choices
**Rule:** Filters MUST sit above the list, one per filtered column, show the chosen values, show the number of matching rows where known, and offer a reset while anything filters the list.
**Source:** Carbon Design System – Filtering (paraphrased): https://carbondesignsystem.com/building-blocks/core/patterns/filtering
**Implemented by:** `FacetedFilter`, toolbar of `DataTable`
**Checked by:** e2e: web/e2e/tasks.spec.ts › filters, sorting and the page survive a copied URL; unit: web/src/components/blocks/data-table/data-table.test.tsx › counts the matching rows per filter value and resets every filter; review (ui)

### UX-FILTER-03 Search as the user types, gently
**Rule:** Search MUST apply shortly after typing stops, without adding a history entry per keystroke, and MUST keep the text exactly, including reserved characters; the field accepts up to 200 characters, the length the URL keeps.
**Source:** Carbon Design System – Search (paraphrased): https://carbondesignsystem.com/building-blocks/core/patterns/search
**Implemented by:** toolbar of `DataTable`
**Checked by:** e2e: web/e2e/tasks.spec.ts › search text with reserved characters is kept exactly; unit: web/src/components/blocks/data-table/data-table.test.tsx › searches without a history entry per keystroke, up to 200 characters

## Navigation

### UX-NAV-01 Navigate in the app shell
**Rule:** Navigation MUST be in the app shell's sidebar with the current item marked; the sidebar MUST collapse to icons with tooltips and become a sheet on narrow screens.
**Source:** GOV.UK Design System – Service navigation (adapted, OGL v3.0): https://design-system.service.gov.uk/components/service-navigation/; Carbon Design System – UI shell left panel (paraphrased): https://carbondesignsystem.com/building-blocks/core/components/ui-shell-left-panel
**Implemented by:** `AppShell` (app-shell block)
**Checked by:** e2e: web/e2e/shell.spec.ts › the sidebar collapses to icons and keeps its labels as tooltips; e2e: web/e2e/shell.spec.ts › on a narrow screen the sidebar is a sheet; e2e: web/e2e/shell.spec.ts › navigation, breadcrumbs and the title follow the route

### UX-NAV-02 Title every page
**Rule:** Every page MUST have one h1 with its title, the document title "<page> · <application>", and breadcrumbs from the routes.
**Source:** GOV.UK Design System – Question pages (adapted, OGL v3.0): https://design-system.service.gov.uk/patterns/question-pages/; GOV.UK Design System – Breadcrumbs (adapted, OGL v3.0): https://design-system.service.gov.uk/components/breadcrumbs/
**Implemented by:** `PageHeader` (page block), `useCrumbs` (navigation block), `AppShell`
**Checked by:** e2e: web/e2e/shell.spec.ts › navigation, breadcrumbs and the title follow the route

### UX-NAV-03 Let keyboard users skip to the content
**Rule:** Every page MUST start with a skip link to the main content.
**Source:** GOV.UK Design System – Skip link (adapted, OGL v3.0): https://design-system.service.gov.uk/components/skip-link/
**Implemented by:** `AppShell` (app-shell block)
**Checked by:** review (ui)

### UX-NAV-04 Show where the focus is
**Rule:** Every interactive element MUST show a visible focus indicator.
**Source:** AI Factory
**Implemented by:** the catalogue components (focus ring token)
**Checked by:** e2e: web/e2e/shell.spec.ts › keyboard focus is visible on every stop of the tasks page

### UX-NAV-05 Route through the adapters
**Rule:** Product features MUST navigate and read the URL only through the navigation block; the router MUST be imported only in `src/app/routes.tsx`.
**Source:** AI Factory
**Implemented by:** navigation block, the stack's lint
**Checked by:** unit: web/eslint.rules.test.ts › names the navigation adapters when a feature imports the router; unit: web/eslint.rules.test.ts › allows the router in src/app/routes.tsx only; unit: web/src/app/routes.test.tsx › rejects a link to a route that does not exist

## Content

### UX-TEXT-01 Speak the product's language
**Rule:** The texts of the blocks MUST come from the dictionary of the product's locale, and numbers and dates MUST be formatted for it.
**Source:** AI Factory
**Implemented by:** `LocaleProvider`, `useMessages`, `useFormat` (i18n block)
**Checked by:** unit: web/src/components/blocks/i18n/i18n.test.tsx › have the same keys, texts and functions in en and pl; e2e: web/e2e/tasks.spec.ts › the table's texts and formats are Polish

### UX-TEXT-02 Write plainly and specifically
**Rule:** Labels, hints and errors MUST be plain and specific: an error says what to do ("Enter a due date"), without "invalid", codes or apologies.
**Source:** GOV.UK Design System – Error message (adapted, OGL v3.0): https://design-system.service.gov.uk/components/error-message/
**Implemented by:** texts of the blocks and the reference application
**Checked by:** review (ui)

### UX-TEXT-03 Pass the accessibility scan
**Rule:** Every screen and state MUST pass WCAG 2.1 A and AA checks in light and dark mode.
**Source:** AI Factory
**Implemented by:** the catalogue; the end-to-end scan of every page
**Checked by:** e2e: web/e2e/catalogue.spec.ts › every catalogue component and block passes axe in each state
