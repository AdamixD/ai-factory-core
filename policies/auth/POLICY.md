---
domain: auth
scope: provides:api
applies-to: [source, contract]
version: 0.1.0
---
# Policy: auth

### GR-AUTH-001
**MUST** – Application code calls another system only through a client of the upstream factory built for an entry of `contracts/upstreams.yaml`, never through its own HTTP client.

```python
# Incorrect
import requests
rates = requests.get(f"{base}/rates", auth=("svc", password), timeout=5).json()
# Correct
from app.core import upstream
rates = upstream.client("rates").get("/rates").json()
```
Rationale: one factory gives every call its timeout, `traceparent`, HTTPS and redacted logs, and the list shows reviewers and the identity team every dependency (ADR-0049).

### GR-AUTH-002
**MUST** – An upstream uses `basic` or `api-key` authentication only when its entry says `in-idp: false`; an upstream registered in the identity provider uses an OIDC mode.

```yaml
# Incorrect
- name: billing
  mode: basic
  in-idp: true
# Correct
- name: billing
  mode: oidc-client-credentials
  in-idp: true
```
Rationale: long-lived shared secrets are the exception for systems without OIDC, not a shortcut around the identity provider (ADR-0049).

### GR-AUTH-003
**MUST** – No endpoint accepts Basic authentication or an API key; the API's security schemes are OIDC, OAuth2 or bearer only.

```python
# Incorrect
from fastapi.security import HTTPBasic
# Correct
from app.core.auth import current_principal
```
Rationale: one inbound model (ADR-0045) keeps authentication and its audit in one place; a consumer outside the identity provider needs its own ADR (ADR-0049).
