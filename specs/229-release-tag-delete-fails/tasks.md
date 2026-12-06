# Tasks: Test the clean-up that cannot delete the local tag

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 a test makes `git tag -d` fail and checks that the message names the tag to delete by hand; the success test also checks "no tag left". (spec FR-001; plan design)
