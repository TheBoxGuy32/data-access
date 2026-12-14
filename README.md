# data-access

A Claude skill that gets you proper, lasting access to data for a project, and keeps you from being blocked.

Tell Claude *"find data for 1 m terrain and river flow in this canyon"*, *"get access to OpenSky research data"* or *"sign me up for the USGS water API"*, and it:

1. **Finds** candidate sources: official and agency sources first, then academic programmes, then open community sources. It looks for a bulk download before it reaches for a live API.
2. **Judges** each one from the provider's own pages: terms, whether automated sign-up or automated use is allowed, rate limits, licence, attribution wording, the identity needed, academic access, mirrors, and fit. It writes all of this to a **sources register** that every project can share.
3. **Signs up, with judgement and your approval.** It picks the identity by purpose: your institutional email where academic status opens a door, a private alias for hobby sign-ups, and your business identity for business work (never an academic licence for commercial work). You approve a batched shortlist once. Claude fills in only the non-secret fields. You do the password, CAPTCHA, email verification and terms.
4. **Stores keys** in the macOS Keychain through a hidden Terminal prompt. The key never appears in the chat, in logs or in files. Projects read keys at run time.
5. **Makes projects good citizens**: an honest User-Agent with a contact, caching, throttling, a stop at the first refusal (no automatic retry), and no live requests from test runs.

Why this matters: in our experience, most blocks from free data sources are self-inflicted. Polling too often, test suites hitting live servers and anonymous requests cause them, not a missing account. Often the right answer is *no* account at all, just a better route. In the pilot, a whole drone-simulator project turned out to need no sign-up: terrain, lidar and imagery come straight from public buckets, and the "obvious" river-flow API had stopped publishing that gauge years ago.

## What Claude will never do with this skill

- Type passwords, solve CAPTCHAs, enter verification codes, accept terms or approve OAuth. Those are your steps.
- Create accounts you didn't approve by name, or more than one account per source.
- Get round a block by changing identity, address or User-Agent.
- Read, print or store a key. If a key is shown on a page, Claude doesn't look; you paste it into the Keychain prompt.

## Install

1. Build the zip with `./build_zip.sh`, or download `data-access.zip` from the latest release.
2. In the Claude desktop app: Cowork → Customize → + → Skills → upload the zip. (On claude.ai: Settings → Capabilities → Skills.) Sign-ups and Keychain storage need Claude Code or Cowork on a Mac with the Claude in Chrome extension. Finding and judging sources works anywhere.
3. Make your local config. It's personal, so it lives outside the skill:

```
mkdir -p ~/.config/data-access && chmod 700 ~/.config/data-access
cp config.example.json ~/.config/data-access/config.json
chmod 600 ~/.config/data-access/config.json
```

Fill in your identities (academic, hobby and commercial emails; leave out any you don't have), a contact URL or email for User-Agents, and the path of your sources register (any Markdown file; `examples/register-example.md` shows the format). Check it with:

```
python3 scripts/dakit.py config
```

4. Ask Claude: *"find data for …"*.

## The pieces

| File | What it is |
|---|---|
| `SKILL.md` | The instructions Claude follows |
| `scripts/dakit.py` | A toolkit for your projects, standard-library Python 3.8+: `get_key`, `PoliteClient`, a register checker, a stop-and-resume command line |
| `scripts/keystore.sh` | Stores, checks, lists and deletes keys in the macOS login Keychain |
| `references/` | How sources are found, the register fields, identity rules, the sign-up division of labour, keys, good-citizen rules |
| `examples/` | A complete register entry and a small script that reads live river flow politely |
| `config.example.json` | The template for your personal config |

### Keys

```
scripts/keystore.sh set usgs-water     # paste at the hidden prompt
scripts/keystore.sh check usgs-water   # found, 40 characters
```

In a project:

```python
import sys; sys.path.insert(0, "/path/to/data-access/scripts")
from dakit import get_key
key = get_key("usgs-water")   # env var USGS_WATER_API_KEY, then Keychain, then ./.env
```

On Linux or Windows, use the environment variable or a `.env` file (keep it out of git, `chmod 600`). See `references/keys.md`.

### Polite requests

```python
from dakit import PoliteClient
web = PoliteClient("MyProject", "0.1")           # User-Agent: MyProject/0.1 (purpose; contact)
data = web.get_json(url, ttl=900, headers={"X-Api-Key": key})
```

- A 401, 403, 418, 429 or 451, or three failures in a row, stops every request to that host. The stop is saved to disk and survives restarts. Meanwhile the last good copy is served.
- `python3 scripts/dakit.py status` shows stopped hosts. After you've fixed the cause, `python3 scripts/dakit.py resume HOST` lets requests go again.
- Inside a test run (pytest or unittest loaded), live requests are refused unless `DATA_ACCESS_LIVE_TESTS=1`. `DATA_ACCESS_OFFLINE=1` turns them off everywhere. Requests to localhost always go through.

### The register

```
python3 scripts/dakit.py register-check "path/to/Sources register.md"
```

This passes only when every source has all 18 fields filled. "not stated by the provider" counts as filled; a blank doesn't. See `references/register-fields.md`.

## Tests

```
python3 tests/test_dakit.py
```

There are 19 tests. They run against a small local HTTP server and never contact the internet. Among other things, they check that a refusal stops all requests until a resume, that keys stay out of stop files, and that a test run can't reach a real host. One real-Keychain check is manual, because it needs a key: `scripts/keystore.sh check NAME`.

## Privacy

Nothing personal ships in the skill. Your identities and register live in files you control (`~/.config/data-access/` and wherever you keep the register). Keys live only in your Keychain, or in your own environment or `.env`. The only data that leaves your machine is what you send to the data providers themselves.

## Licence

Apache 2.0. See `LICENSE`.
