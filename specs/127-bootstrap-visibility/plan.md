# Implementation Plan: Bootstrap runbook names the repository visibility

**Branch**: `feat/127-bootstrap-visibility` | **Date**: 2026-12-07 | **Spec**: [spec.md](spec.md)

## Summary

Text change in one runbook of the product template, plus one test in
`scripts/tests/test_poc_readiness_texts.py`. No script, workflow or setting changes; the
runbook only describes the commands the maintainer runs.

## Decisions

- D1: the visibility is read from the product profile, else asked (FR-001); no new profile
  field is introduced here.
- D2: the separate `gh repo edit --visibility public` line is dropped, as the repository is
  created with the right visibility.
