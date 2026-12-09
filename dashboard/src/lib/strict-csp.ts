import { config } from "zod";

// The built page runs under a Content-Security-Policy without 'unsafe-eval' (US-41, ADR-0084):
// Zod parses without its compiled fast path, so it never probes `new Function`, which the policy
// reports as a violation even though Zod catches the error. src/main.tsx imports this module
// first, before any module that builds or parses a schema.
config({ jitless: true });
