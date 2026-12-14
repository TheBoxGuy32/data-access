# The sources register: fields

One Markdown file shared by every project. Each source is a `### Name` heading followed by `- **Field:** value` lines, in this order. `python3 scripts/dakit.py register-check` fails if a field is missing or empty. Write "none", "not applicable" or "not stated by the provider" rather than leaving a gap: a gap means nobody looked.

| Field | What to write |
|---|---|
| **Provider** | Who runs it (agency, university, company, community) |
| **What it gives** | The data, resolution, coverage, period, format |
| **Used by** | Projects using or considering it |
| **Data URL** | Where the data or API lives |
| **Terms URL** | The provider's own terms or usage policy |
| **Access** | none / free account / API key / academic programme / paid; what each tier gets. Always say whether an academic tier exists, even if the project doesn't need it |
| **Identity** | Which identity label (academic, hobby alias, business, none) and why. Never the address itself |
| **Sign-up steps** | Fields asked, verification, CAPTCHA, terms to accept, human review, renewal |
| **Automated sign-up** | allowed / forbidden / not stated; quote the clause if any |
| **Automated use** | allowed / limited / forbidden; User-Agent or contact required? polling rules? |
| **Rate limits** | Keyless vs keyed vs academic, with numbers and the source of the numbers |
| **Licence** | e.g. public domain, CC BY 4.0, ODbL, non-commercial only |
| **Attribution** | The exact credit wording required |
| **Bulk or mirror** | Download or mirror alternative and whether it needs any account |
| **Fit** | How well it meets the need, gaps, and the recommendation |
| **Status** | candidate / active / not needed / avoid / blocked (with date) |
| **Key name** | The keystore name (e.g. `usgs-water`) or "none" |
| **Checked** | Date, and how: terms page read, one sample request, by whom |

Keep entries short. Long research goes in the project's own notes, linked from **Fit**.
