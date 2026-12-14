#!/usr/bin/env python3
"""Example: read live river flow politely, with an optional API key.

Reads the latest discharge for a Colorado Division of Water Resources
telemetry station (default PLACHECO, South Platte River below Cheesman
Reservoir). Shows the whole data-access pattern in a few lines:

- an honest User-Agent with a contact (from the local config),
- a cache: run it twice within 15 minutes and the second run sends nothing,
- stop on refusal: a 403 or 429 stops every request to the host until a person resumes,
- an optional key read from the Keychain / env / .env, sent as a header, never printed.

    python3 examples/river_flow.py [STATION]

Data: Colorado Division of Water Resources. Shown here for demonstration;
see https://dwr.state.co.us/Tools/TermsOfUse.htm for the required disclaimer.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from dakit import PoliteClient, get_key, KeyNotFound  # noqa: E402

station = sys.argv[1] if len(sys.argv) > 1 else "PLACHECO"
web = PoliteClient("data-access-example", "0.1", min_interval=2)

headers = {}
try:
    headers["Token"] = get_key("cdwr")          # optional: anonymous use allows 1,000 calls a day
except KeyNotFound:
    pass

url = ("https://dwr.state.co.us/Rest/GET/api/v2/telemetrystations/telemetrystation/"
       f"?format=json&abbrev={station}")
data = web.get_json(url, ttl=900, headers=headers)   # 15 minutes: plenty for a river; about 100 calls a day
for r in data.get("ResultList", []):
    print(f"{r['stationName']}: {r['measValue']} {r['units']} at {r['measDateTime']} ({r['stationStatus']})")
