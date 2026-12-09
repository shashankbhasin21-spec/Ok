# Hunting checklist (for authorized targets only)

Use this on targets you own or are explicitly authorized to test — e.g. Meta's
in-scope products, tested on **your own test accounts**, following
`facebook.com/whitehat` and the payout guidelines. Never on a stranger's data.

## Before you start
- [ ] Read the program's scope and rules. Confirm the asset is in scope.
- [ ] Enable Whitehat Settings (for Meta) so your traffic is identifiable.
- [ ] Create test accounts. Decide account A ("attacker") and account B ("victim") — **both yours**.
- [ ] Set up Burp Suite Community or OWASP ZAP as a proxy to inspect requests.

## Access control & IDOR (highest payout, start here)
- [ ] For every request that returns *your* data, note any ID in the URL/body/headers.
- [ ] Swap in account B's ID (an object you own on another test account). Does A get B's data?
- [ ] Try sequential / guessable IDs, UUIDs leaked elsewhere, IDs in GraphQL responses.
- [ ] Repeat for *write* actions: can A edit/delete B's object?
- [ ] Check "hidden" functions: admin/moderator endpoints reachable without the role.

## Information disclosure
- [ ] Inspect API/GraphQL responses for fields the UI doesn't show (private data, internal flags).
- [ ] Check error messages, stack traces, and verbose metadata.
- [ ] Look at what's returned for objects you shouldn't be able to see.

## Injection & rendering
- [ ] Reflected/stored XSS: does your input come back into a page unescaped?
- [ ] Open redirects: does a `redirect`/`next`/`url` parameter send you off-site?
- [ ] SSRF: does any feature fetch a URL you control?

## Business logic
- [ ] Can you bypass a privacy setting, block, or rate limit by using a different endpoint?
- [ ] Do server-side checks match the client-side ones? (The client's checks don't count.)

## For each finding, before you report
- [ ] Reproduce it from a clean session, twice.
- [ ] Confirm you only ever touched **your own** accounts/data.
- [ ] Write down the concrete impact: what could a real attacker do?
- [ ] Capture request/response and screenshots/video.
- [ ] Fill out `report-template.md`.
