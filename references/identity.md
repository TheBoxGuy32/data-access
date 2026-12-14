# Which identity for which sign-up

Pick by the purpose of the project, not by which is easiest. The identities live in the local config (`~/.config/data-access/config.json`), never in the skill.

| Purpose | Identity | Use it when | Never |
|---|---|---|---|
| **academic** | Institutional email (e.g. a university address), real name, affiliation, role | Research, teaching, coursework; wherever academic status opens a door: research access tiers, higher limits, free academic licences, human-reviewed applications that ask for an institutional address | For business or paid work. For a hobby where academic status adds nothing (don't spend the institution's name for nothing) |
| **hobby** | A private alias that forwards to the person (Apple Hide My Email, Firefox Relay, a plus-address) | Personal projects where an academic address opens no door: free API keys, newsletters, community accounts | For academic applications (reviewers expect the institutional address and will refuse an alias) |
| **commercial** | The business's own identity (a role address or the person's business email) | Anything done for a company or for money | Academic emails or academic licences, even if the business work is educational in flavour or the academic tier is cheaper |

## Tie-breakers
- **Teaching material that becomes a product** is commercial from the moment it is sold.
- **A project with two purposes** (a hobby simulator that is also a spec for a university build): use academic only where academic status actually changes what you get; otherwise hobby.
- **One account per person per source.** Don't open a second account under another identity to get a second free quota.
- **Existing accounts:** reuse an account the person already has with the source if its identity fits the purpose; record it rather than making a new one.
- **Personal data stays out of shared places:** the register records the identity label, not the address.
