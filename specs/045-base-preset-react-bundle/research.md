# Research: Spec Kit presets and bundles at the pin

Spec Kit v1.4.5, commit `6ba8beefff8d6408cadd62038e92d459093e33a8` (the pin in
`.factory/speckit.lock.json`). Sources: the pinned checkout's
`docs/presets/overview.md`, `docs/presets/api.md`, `docs/bundles/api.md`,
`docs/bundles/cli.md`, `presets/scaffold/preset.yml`,
`presets/constitution-sync/README.md`; experiment in a scratch project on
2026-11-30 (`specify init --here --integration claude --script sh`, then
`extension add --dev speckit/extensions/ai-factory`, `preset add --dev <preset>`,
`bundle install <bundle> --offline`). No new tool or version is introduced, so no
vault research note is needed.

## R1 – Constitution lifecycle
- `specify init` seeds `.specify/memory/constitution.md` once from the resolved
  `constitution-template` (upstream placeholder in a fresh project).
- Installing a preset never rewrites the live constitution unless the upstream
  `constitution-sync` preset is installed (observed: the placeholder stayed after
  `preset add --dev` of a preset that provides `constitution-template`).
- Decision: init writes the base preset's template itself (grilling). Rejected:
  `constitution-sync` (wraps `/speckit-constitution` with propagation into
  templates and command files; upstream recommends runtime resolution for
  organisation presets).

## R2 – Template composition
- Strategies `replace`, `prepend`, `append`, `wrap`; composition needs a lower
  `replace` base (upstream core template).
- `specify preset resolve spec-template` showed the core template plus
  `[append] ai-factory-base`.
- `/speckit-specify`, `/speckit-plan` and `/speckit-tasks` read the composed
  template through `.specify/scripts/bash/resolve-template.sh <name> --json`
  (`TEMPLATE_CONTENT`), never a single file.
- Decision: `append` everywhere, so upstream template changes still arrive on a
  Spec Kit upgrade.

## R3 – Local bundles
- "Local bundle assets are not a source of component payloads"; components come
  from packaged (wheel) components or catalogs. Bundle references need catalogs.
- An ordinary install "skips compatible installed components": after
  `extension add --dev` and `preset add --dev` at the same versions,
  `specify bundle install <dir> --offline` printed `Installed 'ai-factory-react'
  (0 added, 2 already present)` and wrote `.specify/bundle-records.json` with
  `required_components` (pins, priority, strategy), `contributed_components: []`
  and `installed_versions`.
- A changed bundle version or owned components needs `--refresh` on reinstall.
- Decision: components first with `--dev`, then the bundle offline; the bundle
  record documents and verifies the pinned set. A catalog (ADR-0005 option 4)
  stays rejected.

## R4 – Files written
- `preset add --dev <dir>`: `.specify/presets/<id>/` (copy of the source),
  `.specify/presets/.registry` (JSON: version, `source: local`, `manifest_hash`,
  priority, `installed_at`).
- `bundle install`: `.specify/bundle-records.json` (`installed_at`,
  `updated_at` volatile).
- A template-only preset registers no commands or skills.
- To confirm during implementation in core: whether `.specify/integrations/*.manifest.json`
  or `.specify/memory/.constitution-template.json` change on preset install (the
  drift check must then account for them).
