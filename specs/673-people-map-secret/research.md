# Research: tracker-sync keeps the people map out of public Actions logs (#673)

## R1 – Where the map is stored

- **Decision**: an Environment secret `JIRA_PEOPLE` of the Environment `jira`, passed as
  `JIRA_PEOPLE: ${{ secrets.JIRA_PEOPLE }}`; no fallback to the variable.
- **Rationale**: GitHub prints a step's evaluated environment in the step header of the log and masks only
  secrets; in a public repository a variable passed in `env:` is published on every run (runs of 2026-12-12).
  A secret is printed as `***`. Spec 624 R8 chose a variable because e-mails are not credentials and a variable
  can be read back; the first reason misses that they are personal data, the second is answered by R4.
- **Alternatives considered**: keep the variable and pass it through a file or `$GITHUB_ENV` (it still sits
  unmasked in GitHub's settings and any later reference prints it; rejected); a fallback `secrets.X || vars.X`
  (prints the variable whenever the secret is unset; rejected by the coordinator); only accountIds in the map
  (still links GitHub identities to Jira accounts publicly, and the maintainer chose the organisational e-mail in
  ADR-0114; rejected).

## R2 – Detecting a leftover variable

- **Decision**: the workflow passes `JIRA_PEOPLE_VARIABLE: ${{ vars.JIRA_PEOPLE != '' }}`; the expression is
  evaluated before the step starts, so the header shows `true` or `false`, never the value. An unset variable
  is `''` in an expression. The bot warns on `true` in every mode that reaches Jira (`bootstrap` on the check
  "people", `project` and `full` in the report's warnings); a warning blocks nothing.
- **Rationale**: a repository that followed the old runbook loses the mirror silently after its sync, and the
  variable stays where the next reference prints it. Presence is enough to tell the maintainer what to do.
- **Alternatives considered**: reading the variable through the REST API with the workflow token (needs a
  wider token permission and returns the value to the process; rejected); a `bootstrap`-only warning (a
  repository runs `project` far more often than `bootstrap`; rejected).

## R3 – A JSON secret is masked only whole

- **Decision**: when `GITHUB_ACTIONS` is `true` and the map is valid, the bot writes `::add-mask::<value>` on
  stderr for each value, right after reading the map and before any other output.
- **Rationale**: GitHub masks a secret's whole value (per line), not a part of a JSON object; it advises
  against structured secrets for that reason and offers `add-mask` for derived values. The bot never prints a
  value, so this is defence in depth against a future message or a traceback. Values are validated first (an
  e-mail or accountId pattern without whitespace), so a value cannot inject another workflow command; stderr
  carries workflow commands as stdout does (the bot's `::error` annotations already use it).
- **Alternatives considered**: nothing beyond the secret (leaves a value unmasked if ever printed alone);
  masking the logins too (they are public GitHub logins and the warnings must name them; rejected).

## R4 – Checking a map that cannot be read back

- **Decision**: `bootstrap`'s fact names the mapped logins: `N people mapped (login, …), each one assignable
  account in <project>`; the runbook says to keep the map's source outside the repository and set the whole
  map again for any change.
- **Rationale**: logins are public and already named in warnings; the values stay unnamed.
- **Alternatives considered**: a fingerprint per login in the report (meaningless to a person; rejected).

## R5 – Which documents change

- **Decision**: documents that instruct or describe the current mechanism change: the runbook, `docs/tech.md` and
  the workflow header. The records stay as they were decided: accepted ADR-0114 and CR-029, and every file of
  spec 624 – this spec and its contract `contracts/people-secret.md` supersede its research R8 and the input of
  its `contracts/jira-people.md`; its quickstart's step 1 is replaced by the runbook's "Set the map".
- **Rationale**: an accepted ADR or CR is changed by a new record, not rewritten (af-adr, af-requirements); a
  spec on `develop` is history and immutable (constitution II; CI `Spec artefacts` refuses a change).

## R6 – Records

- **Decision**: CR-032 (proposed) amends FR-65's "Environment variable `JIRA_PEOPLE`" and "WHILE the variable is
  unset" to the secret; FR-65 is amended in place when the maintainer accepts it, as with CR-029. ADR-0118
  (proposed) refines ADR-0114: the map is an Environment secret, a leftover variable is reported, values are
  masked. IDs allocated by the coordinating session on 2026-12-12 (ADR-0069: ADR-0115 to ADR-0117 and CR-031
  are held by parallel branches).
- **Rationale**: FR-65's text names the mechanism; ADR-0114 stays in force for everything else, so refine, not
  supersede.
