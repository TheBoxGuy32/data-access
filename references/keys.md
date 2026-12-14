# Keys: storing and reading them

## Store (macOS)
The person runs, in Terminal:

```
scripts/keystore.sh set SOURCE-ID
```

and pastes the key at a hidden prompt. The key goes to the macOS `security` tool on standard input, so it never appears on screen, in shell history, in the process list or in any file. It is saved in the login Keychain as a generic password: service `data-access.SOURCE-ID`, account `data-access`. Re-running `set` replaces it.

```
scripts/keystore.sh check SOURCE-ID     # found, N characters
scripts/keystore.sh list                # names only
scripts/keystore.sh delete SOURCE-ID    # asks first
```

`SOURCE-ID` is short and lower-case: `opentopography`, `usgs-water`, `opensky`.

The website login (username and password) belongs in the person's password manager (Apple Passwords, 1Password...), saved when they set the password. API keys are separate because programs read them; people don't.

## Read (in a project)
Python:

```python
import sys; sys.path.insert(0, "/path/to/data-access/scripts")
from dakit import get_key
key = get_key("usgs-water")
```

`get_key` looks in this order and raises `KeyNotFound` with instructions if none has it:
1. **Environment variable** `SOURCE_ID_API_KEY` (e.g. `USGS_WATER_API_KEY`): for servers, containers, CI and other machines.
2. **macOS Keychain** item `data-access.SOURCE-ID`.
3. **`.env` file** in the working folder (`USGS_WATER_API_KEY=...`): the fallback for Linux and Windows. Keep it out of git (`.gitignore`) and readable only by you (`chmod 600 .env`).

Shell:

```
KEY=$(security find-generic-password -s data-access.usgs-water -a data-access -w)
```

The first time a program other than `security` reads the item, macOS may ask the person to allow it; "Always Allow" is fine for their own scripts.

## Never
- Print, log or write a key, including in error messages and test output. Confirm with `check-key`, which prints only the length.
- Put a key in a URL query string if the API accepts a header.
- Commit `.env` or put a key in the register, a skill, a zip or a chat.
- Share a key between people: most providers' terms forbid it.
