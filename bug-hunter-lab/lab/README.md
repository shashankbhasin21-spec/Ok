# The Lab — challenges

Run it:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 app.py          # → http://127.0.0.1:5000
```

Log in with `alice` / `password1` to start. Then try to find each bug **before**
reading the hint. Every bug is also marked with a `# [VULN]` comment in `app.py`
if you get stuck.

| # | Bug class | Where to look | Goal |
|---|-----------|---------------|------|
| 1 | **IDOR / broken object-level auth** | `/profile/<id>` | As alice (id 1), read bob's and admin's private notes |
| 2 | **Missing function-level access control** | `/admin` | Reach the admin panel as a normal user |
| 3 | **Reflected XSS** | `/search?q=` | Make the page run `alert(document.domain)` |
| 4 | **Broken auth** | `/login` | Spot why the login is unsafe even though it "works" |

### Hints (try first, peek second)

1. **IDOR** — You logged in as alice (id 1). The URL says `/profile/1`. What
   happens if you change the `1`? There's no check that the profile is *yours*.
   This is the single most common high-payout bug class in real programs.
2. **Access control** — Just visit `/admin`. Nothing stops you. Real apps must
   check your role on every sensitive route, server-side.
3. **XSS** — Put `<script>alert(document.domain)</script>` in the search box.
   The app drops your input straight into the HTML without escaping it.
4. **Broken auth** — Passwords are stored in plaintext and compared directly;
   there's no rate limiting, so an attacker could brute-force forever.

### What to take to a real (authorized) target

The *pattern* is what transfers, not the payload:

- IDOR → "Does changing an identifier let me reach data that isn't mine?"
- Access control → "Is this sensitive action checked server-side, every time?"
- XSS → "Does my input come back into the page unescaped?"

Found it here? Good. Now you know the shape. Go look for that shape on Meta's
scope **using your own test accounts, under their published rules** — see
`../workbook/hunting-checklist.md`.
