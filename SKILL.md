---
name: "data-access"
description: "Gets proper, lasting access to data for a project: finds candidate sources (official and agency first, then academic programmes, then open community sources; bulk downloads before live APIs), judges each one (terms, automated-use rules, rate limits, licence, attribution, identity needed, academic access, mirrors, fit), records them in a shared sources register, prepares sign-ups with the right identity for the purpose (academic, hobby alias or business; never an academic licence for commercial work) while the person does passwords, verification, terms and CAPTCHAs, stores API keys in the macOS Keychain without the key ever entering the conversation, and sets the project up to use sources politely (caching, throttling, an honest User-Agent, stop on refusal, no live calls in tests). Use when asked to \"find data for…\", \"get access to…\", \"sign me up for…\", \"where can I get… data\", \"we're blocked by…\", \"store this API key\", or when a project keeps hitting 403s, bans or rate limits."
---

# data-access

Gets a project proper access to the data it needs, and keeps it. Most blocks from free data sources are self-inflicted (polling, test runs hitting live servers, no identity in requests), not caused by missing accounts. So this skill looks for the polite route first and signs up only where an account genuinely helps.

Paths below are relative to this skill's folder. `scripts/dakit.py` is the toolkit (standard-library Python); `scripts/keystore.sh` is the Keychain wrapper (macOS).

## Hard rules (these are not options)

1. **The person approves each account creation.** Present one batched shortlist and act on a yes for exactly the accounts named (format in step 4). That is the only routine question.
2. **The person does the steps Claude must not do:** choosing and typing passwords, CAPTCHAs, email or phone verification codes, accepting terms or licences, approving OAuth. Before they accept terms, show them the lines that matter (automated use, rate limits, licence, attribution, anything unusual), quoted briefly with the URL.
3. **No bot evasion and no mass account creation.** One account per person per source. Never get past a block, a CAPTCHA, a Cloudflare challenge, or an IP ban by changing identity, address or User-Agent. If the terms forbid automated sign-up, Claude does not fill the form: it prepares the values in chat and the person types them.
4. **Keys never enter the conversation.** Claude never reads, prints, logs or writes a key. If a page shows a key after sign-up, Claude does not read that part of the page (no screenshot or page-text read of it); the person copies it into `keystore.sh set NAME` in Terminal. If a key appears in chat anyway, say so and suggest the person regenerates it.
5. **Identity follows purpose** (step 3). Never use an academic identity or licence for commercial work.
6. **Test runs never touch live sources.** dakit refuses live requests inside a test run.

## Local config (personal, never in the repo)

Identities, contact and register path live in `~/.config/data-access/config.json` (template: `config.example.json`). Check it first:

```
python3 scripts/dakit.py config
```

If it is missing, copy the template there and ask the person for the values, once. Personal details go only in that file, never in this skill's folder.

## Workflow

### 1. Understand the need
From the project's own notes, establish: what data (variables, resolution, area, period), live or one-off, how often, and the purpose (academic research or teaching, hobby, or commercial). **Read the shared register first** (path in the config); a source already judged needs no new search. Also grep the project's files for sources already in use.

### 2. Find candidates
Search in this order, and stop when the need is met:
1. **Official and agency sources** (national mapping, geological, met and statistics agencies; the EU, UN, NASA, ESA).
2. **Academic programmes** (university-run archives, research access tiers, data facilities such as OpenTopography, OpenSky research access).
3. **Open community sources** (OpenStreetMap, community networks), and directories such as the public-api-lists JSON (`https://public-api-lists.github.io/public-api-lists/api/all.json`).

For each, **check for a bulk download or mirror before a live API**: a file you download once and filter locally cannot get you banned (for example OpenStreetMap extracts from Geofabrik filtered with osmium instead of Overpass; AWS Open Data buckets; Planetary Computer). See `references/finding-sources.md`.

### 3. Judge each candidate and pick the identity
Read the provider's own terms, usage policy and API docs (not a third-party summary). Fill every register field (`references/register-fields.md`); write "not stated by the provider" rather than guess. **Check every source for an academic tier**, even when the obvious route needs no account: many providers give academics free upgrades, higher limits, restricted datasets or historical archives that the public pages don't advertise (search the provider's site for "academic", "research", "education", "edu"). Record what it adds in **Access**. Then the identity, by purpose (`references/identity.md`):
- **academic**: research, teaching or academic programmes → the institutional email. Use it where academic status opens a door (higher limits, research access, free licences).
- **hobby**: personal projects where academic status opens no door → a private alias (e.g. Apple's Hide My Email). The person creates the alias; Claude never does.
- **commercial**: business work → the business identity. Never the academic email, never an academic licence, even if cheaper.

Write or update the entries in the shared register and run `python3 scripts/dakit.py register-check` until it passes.

### 4. Shortlist and one question
Show a short table (source, what it gives, needs an account?, identity, why) and ask once, batched:

> Sign up for: **A** (academic email: higher limits for research), **B** (hobby alias: key needed for the river-flow API)? No account needed for C, D. Yes / no / change?

Act only on the accounts named in the yes. Anything else that needs the person is a genuine source decision or a manual step; keep those rare.

### 5. Sign up (only those approved)
Follow `references/signup.md`. In short: open the form in the browser tools; fill only non-secret fields (name, email, affiliation, a truthful stated use); stop and hand over for password, CAPTCHA, verification and terms (quote the key terms lines first). If the provider's terms forbid automated sign-up, do not fill the form: give the person the values to type. Before filling, confirm the person can see the browser and profile you are driving (several may be connected). After one miss (they can't find the tab, or a browser step fails), stop driving the browser: they open the page and type the values you give them. The person saves the website login in their password manager when they set the password.

### 6. Store the key
Ask the person to run, in Terminal:

```
/path/to/data-access/scripts/keystore.sh set SOURCE-ID
```

and paste the key at the hidden prompt. Then confirm without seeing it:

```
python3 scripts/dakit.py check-key SOURCE-ID     # "found, N characters (from keychain)"
```

Record the key name (not the key) in the register. Projects read it at run time with `dakit.get_key("SOURCE-ID")`: environment variable first (for servers), then Keychain, then `.env` (`references/keys.md`).

### 7. Set the project up to be a good citizen
Use `dakit.PoliteClient` or follow `references/good-citizen.md`: honest User-Agent with a contact, cache, throttle to the published limit with margin, stop on the first refusal until a person resumes, no live requests in tests, bulk over polling. Add the source's attribution where the project shows its data.

### 8. Report
To the person: what was found, what was signed up (and with which identity), which keys are stored (names only), what is left for them, and the register entries changed.

## When something is blocked
A 403, 429 or ban is a signal to stop, not to work around. `dakit.py status` shows stopped hosts. Find out why (polling too fast? test runs? no User-Agent?), fix the cause, then the person runs `dakit.py resume HOST`. If the provider has an appeal or contact route, draft the message for the person to send.

## What this skill does not do
- It does not evade blocks, solve CAPTCHAs, accept terms, verify emails or type passwords.
- It does not create accounts in bulk or for anyone but the person in front of it.
- It does not put keys, emails or other personal details in project files, the register or this skill's folder.
