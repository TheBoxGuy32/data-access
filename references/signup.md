# Signing up: who does what

Claude prepares; the person decides and does every step that commits them or proves who they are.

## Before the form
1. The sign-up is on the list the person approved, by name. Nothing else.
2. Identity chosen by purpose (`identity.md`) and shown in the shortlist.
3. Terms read on the provider's own site. Note: is automated sign-up or form-filling forbidden? Any rule on sharing keys, attribution, commercial use, rate limits?

## Claude fills (browser tools)
- **First, make sure the person can see the browser you're driving.** More than one browser or Chrome profile may be connected to Claude (`list_connected_browsers`), and a new window can open in a profile or Space the person isn't looking at. Before filling, say which browser and profile it is, and ask them to confirm they can see the tab. Name it the same way when you hand over ("Chrome, profile X, window titled ..., tab ...").
- Name, the chosen email, affiliation and role (academic identity only), country.
- A truthful stated use: the project, non-commercial or not, expected volume. Never overstate (claiming research when it is a hobby) to get a better tier.

## The person does
- Creates an alias if the identity is a hobby alias (e.g. Apple's Hide My Email). Claude cannot and does not.
- Chooses and types the password; saves the login in their password manager.
- CAPTCHAs and any "are you human" check.
- Email or phone verification codes and links.
- Accepts terms, licences, data agreements. Claude shows the lines that matter first, briefly quoted, with the URL.
- Approves OAuth consent screens.
- Submits applications that a human reviews (academic access forms), after reading what Claude drafted.

## When Claude does not fill the form at all
- The terms forbid automated sign-up or automated form-filling.
- The form is behind a CAPTCHA before any field.
- The browser tools cannot reach the fields: for example another extension's overlay (a password manager's autofill pop-up) sits over the page and the browser tools refuse to act through it. Don't fight it.
- **One miss and hand over.** If the person can't find the tab Claude filled, or a browser step fails once, stop driving the browser for that form. Don't reopen it in another window and try again: the person opens the page and types the values.

Then Claude gives the person the values to type, as a short list in chat, and waits.

## After the form: the key
- If the key is shown on the page or emailed, Claude does not read that part of the page or the email. The person copies it.
- The person runs `scripts/keystore.sh set SOURCE-ID` in Terminal and pastes the key at the hidden prompt.
- Claude confirms with `python3 scripts/dakit.py check-key SOURCE-ID`, which prints only "found, N characters".
- If a key ever appears in the conversation, say so and suggest the person regenerates it.

## Record it
In the register: Status (active), Identity (the label: academic, hobby alias, business; not the address), Key name, Checked (date and how). The website login lives in the person's password manager, not in the register.
