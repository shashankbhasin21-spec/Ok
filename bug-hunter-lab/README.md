# Bug Hunter Lab

A safe, legal training ground for learning to find real security bugs — the kind
that bug bounty programs (including Meta's) actually pay for.

> **This is a practice lab, not an attack tool.**
> Everything here runs on **your own machine** against a deliberately vulnerable
> app bundled in this repo. There is nothing in here that points at anyone else's
> systems, and you should never aim what you learn here at systems you do not own
> or are not explicitly authorized (in writing) to test.

---

## Why this exists

Everyone who gets paid for bug bounties started the same way: they learned to
*recognize a vulnerability pattern* on targets built for practice, then applied
that recognition to real programs **within the rules**.

There is no tool that "automatically finds all the bugs" in a big company's live
systems. If there were, the company's own security team would run it first. Real
payouts come from one person understanding one flaw deeply enough to prove its
impact. This lab trains exactly that.

## The honest path to a Meta payout

1. **Learn the pattern here.** Run the lab, find each planted bug, understand
   *why* it works and how you'd fix it. (`lab/`)
2. **Practice on public targets built for it.** PortSwigger Web Security Academy
   (free labs), OWASP Juice Shop, HackTheBox.
3. **Read Meta's rules before you touch anything.** `facebook.com/whitehat` and
   `bugbounty.meta.com/payout-guidelines`. Turn on Whitehat Settings. Create
   **test accounts** — never touch a real user's data.
4. **Hunt Meta's scope on your own test accounts only.** Use the checklist in
   `workbook/hunting-checklist.md`.
5. **Write it up so it lands.** Use `workbook/report-template.md`. A clear
   impact statement is worth more than the bug itself.

## What's in here

```
bug-hunter-lab/
├── lab/                     # The deliberately vulnerable app you hunt in
│   ├── app.py               #   runs on 127.0.0.1 only — cannot be reached from outside
│   ├── requirements.txt
│   └── README.md            #   the challenges + full walkthrough
└── workbook/
    ├── hunting-checklist.md # per-bug-class checklist for real (authorized) targets
    └── report-template.md   # the structure Meta wants a report in
```

## Quick start

```bash
cd bug-hunter-lab/lab
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 app.py
# open http://127.0.0.1:5000  and start hunting (see lab/README.md)
```

## Rules of the road (read this)

- **Only test what you own or are authorized to test.** A bounty program is
  authorization *within its stated scope and rules* — nothing more.
- **Never access real users' data.** Use test accounts. Minimize even then.
- **No denial-of-service, no spam, no automated mass scanning.** These are
  banned by every program and are the fastest way to get removed.
- **Don't disclose a bug publicly** until the vendor has fixed it and agreed.
