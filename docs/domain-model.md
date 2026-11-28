# Domain model – ai-factory-core

Core's domain is the development process itself. Terms are defined in
`docs/GLOSSARY.md`.

```mermaid
erDiagram
  CORE_RELEASE ||--o{ BUNDLE : ships
  BUNDLE ||--|{ PRESET : contains
  BUNDLE ||--|| EXTENSION : contains
  CORE_RELEASE ||--o{ SKILL : ships
  CORE_RELEASE ||--o{ GUARDRAIL : ships
  PRODUCT ||--|| PROFILE : has
  PRODUCT ||--o{ SYNC_PR : receives
  SYNC_PR }o--|| CORE_RELEASE : "installs"
  PRODUCT ||--o{ MANAGED_FILE : contains
  PRODUCT ||--o{ LOCAL_FILE : contains
  PRODUCT ||--o{ REQUIREMENT : registers
  PRODUCT ||--o{ ADR : records
  FEATURE }o--|| ISSUE : "numbered by"
  FEATURE ||--|| SPEC : "documented in"
  SPEC }o--o{ REQUIREMENT : cites
  FEATURE ||--o{ PULL_REQUEST : "delivered by"
```

This model is a first sketch; it is refined when the first core features are
specified.
