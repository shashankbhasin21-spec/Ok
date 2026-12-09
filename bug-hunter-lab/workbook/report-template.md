# Vulnerability report

> A payout tracks **impact**, not effort. The clearer the impact, the higher and
> faster the reward. Keep it factual and reproducible.

**Title:** _(bug class + affected feature, e.g. "IDOR in /api/notes lets any user read another user's private notes")_

**Target / asset:** _(exact product, domain, or endpoint — must be in scope)_

**Severity (your estimate):** _(Critical / High / Medium / Low — and why)_

---

## Summary
_One or two sentences: what the bug is and what an attacker can do with it._

## Steps to reproduce
1. _Log in as test account A (your account)._
2. _..._
3. _Observe: you obtained / modified data belonging to test account B (also yours)._

Keep each step copy-pasteable. Include exact URLs, parameters, and the request
body where relevant.

## Proof of concept
_Request/response snippets, a screenshot, or a short video. Redact anything that
isn't your own test data._

```
# example request
GET /profile/2 HTTP/1.1
Host: ...
Cookie: session=<account A's session>
```

## Impact
_Spell out the real-world consequence. "An attacker with any account can read any
other user's private notes and SSN by changing one number in the URL — no
interaction from the victim required." This paragraph is what gets you paid._

## Affected accounts
_Confirm: only your own test accounts were involved. State which IDs were yours._

## Suggested fix
_e.g. "Enforce an authorization check that the requested object belongs to the
authenticated user; return 403 otherwise."_

## Notes
- Discovered: _date_
- I have not disclosed this publicly and will not until it is resolved and you approve.
