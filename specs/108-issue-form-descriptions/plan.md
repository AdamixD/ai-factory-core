# Implementation Plan: Issue form field descriptions keep their placeholders

**Branch**: `chore/108-issue-form-descriptions` | **Date**: 2026-12-02 | **Spec**: [spec.md](spec.md)

## Summary

A standard-library test reads the field-level `description:` lines of every form and fails on
`<…>` outside backticks; the fix puts `T-<nn>` and `US-<nn>` in code spans in core and the
product template.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (files outside `docs/`) |
| VII. Decisions | Pass – no new decision |
| VIII. English | Pass |

## Design

- `scripts/tests/test_issue_forms.py`: for each `*.yml` in `.github/ISSUE_TEMPLATE/` and
  `stacks/common/template/.github/ISSUE_TEMPLATE/`, lines that are an indented
  `description:` (a field's, rendered as Markdown, also as a block scalar `|` or `>` with its
  deeper lines) must have no `<…>` once code spans are removed, reported as `path:line`; both directories hold the same files with the same content.
- Edit `task.yml` and `user-story.yml` in both directories.
