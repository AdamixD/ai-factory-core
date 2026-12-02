# Feature Specification: Issue form field descriptions keep their placeholders

**Feature Branch**: `chore/108-issue-form-descriptions`

**Created**: 2026-12-02

**Status**: Draft

**Input**: Issue #108 (type Task): GitHub renders an issue form field's `description` as
Markdown, so `T-<nn>` and `US-<nn>` show as "T-" and "US-" (seen in the check after #107,
recorded in #106). Cites ADR-0040, ADR-0043.

## Clarifications

### Session 2026-12-02

- Q: Defect or task? → A: Task (a chore): no FR or NFR fixes the forms' wording (ADR-0040);
  #108 was retyped from Bug to Task.
- Q: Which texts? → A: Field descriptions only (`attributes.description`); a form's top-level
  `description` is plain text in the template chooser and shows `T-<nn>` correctly.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A person reads the full ID format in the form (Priority: P1)

**Independent Test**: `python3 -m unittest scripts.tests.test_issue_forms`.

**Acceptance Scenarios**:

1. **Given** the Task and User Story forms in core and the product template, **When** a field
   description shows an ID pattern, **Then** `<nn>` stands in a code span and is not lost.
2. **Given** a field description with `<…>` outside a code span, **When** the test runs,
   **Then** it fails and names the file and line.

## Requirements *(mandatory)*

- **FR-001**: Field descriptions of the issue forms MUST keep every `<…>` inside a code span.
- **FR-002**: The product template's forms MUST equal core's.

## Success Criteria *(mandatory)*

- **SC-001**: The new test fails on `develop` before the fix and passes after it.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #108 | 2026-12-02 | the report |
| #106 | comment of 2026-12-02 | the check after #107 that found it |
| ADR-0043 | proposed | the forms and their check |
