# Being a good citizen of a data source

Free data sources block people for the same few reasons, and almost all of them are self-inflicted. These rules come from a real project that was blocked by four sources in one month (a permanent Overpass ban, a Cloudflare 403 from a flight-tracking API, two CelesTrak blocks, timeouts from a hydrography service). In each case the cause was our own behaviour, not a missing account.

`scripts/dakit.py` (`PoliteClient`) does the first five for you.

## 1. Say who you are
Send a User-Agent naming the project, its version, its purpose and a contact (a URL or email):

```
CheesmanSim/0.1 (non-commercial research and teaching; https://github.com/yourname) dakit/0.1.0
```

Many providers ask for this outright (OpenStreetMap services, Nominatim, Planespotters, NASA and USGS APIs, Crossref's "polite pool"). An anonymous default like `python-requests/2.31` is the first thing a firewall rule blocks. Never fake a browser User-Agent to get past a block.

## 2. Cache, and fetch only what changed
Keep every response on disk and reuse it until it is old enough to matter. Match the cache age to how often the source really updates: satellite orbits every few hours, earthquake feeds every minute, terrain never. A request that returns data you already have is pure cost to the provider. Where the source supports it, send `If-Modified-Since` or `ETag`.

## 3. Throttle to the published limit, with margin
Read the limit in the provider's own docs and stay well under it (half is a good default). One process per source per address: two machines at home share one IP address and one budget. Space requests out instead of bursting.

## 4. Stop at the first refusal; a person resumes
A 401, 403, 418, 429 or 451, or a run of network errors or 5xx, means stop every request to that host, save the stop to disk so a restart does not undo it, and wait for a person. No automatic retry, ever: an automatic retry during a block is what turns a 2-hour timeout into an endless one. Keep the first few hundred characters of the refusal so a person can tell an ordinary "nothing new since your last download" 403 from a real block. Serve the last good copy meanwhile.

## 5. Test runs never touch live sources
Tests use fixtures, a local server or a cached copy. dakit refuses live requests when `unittest` or `pytest` is loaded, unless `DATA_ACCESS_LIVE_TESTS=1` is set for a test that is meant to touch the source once. In one project the test suite contacted three live services on every run for an afternoon; the second block followed within hours.

## 6. Bulk before polling
If the provider offers a download (an extract, a dump, an S3 bucket, a mirror), take the file and filter it locally. You cannot be banned for reading your own copy. Examples: OpenStreetMap extracts from Geofabrik filtered with `osmium tags-filter` instead of the Overpass API; USGS 3DEP tiles straight from the National Map bucket; NAIP imagery from Microsoft Planetary Computer.

## 7. Read the terms before the first request
Especially: whether automated use is allowed, required attribution, whether keys may be shared, and the stop-on-error expectations (CelesTrak's policy asks automated software to stop at any non-200 and tell a person).

## 8. Keep secrets out of URLs
Put keys in headers (`X-Api-Key`, `Authorization`), not query strings: URLs end up in logs, caches and error messages. dakit strips query strings from its stop files, and leaves credential parameters (by name, or any value `get_key` handed out) out of cache file names, for this reason.

## 9. Give back where the price of data is contribution
Some communities trade access for contribution (an ADS-B receiver feeding a flight-tracking network doubles your OpenSky allowance). Credit every source where its data is shown.

## 10. When you are blocked
Stop. Find the cause (check `dakit.py status` and the saved first words). Fix it. If the provider has a contact or appeal route, write a short honest note: who you are, what went wrong, what you changed. Then resume by hand. Never change address, identity or User-Agent to get round a block.
