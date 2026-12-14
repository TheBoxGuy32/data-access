# Finding sources

## Order of search
1. **The shared register.** Already judged? Use it, re-check its terms if the "Checked" date is over a year old.
2. **Official and agency sources.** National mapping and geological surveys (USGS, Ordnance Survey, BGS), met offices, statistics offices, space agencies (NASA Earthdata, ESA Copernicus), the EU and UN data portals. Often public domain or open licence, with bulk downloads.
3. **Academic programmes.** University- or foundation-run facilities with research tiers: OpenTopography, OpenSky Network research access, ACLED, UCDP, ICPSR, UK Data Service, CEDA. Academic status often buys higher limits or historical data, sometimes through an application a human reviews.
4. **Open community sources.** OpenStreetMap and its extracts, community sensor networks, Wikidata.
5. **Directories** to widen the net: public-api-lists (`https://public-api-lists.github.io/public-api-lists/api/all.json`, records whether a key is needed but not rate limits), the AWS Open Data Registry (`registry.opendata.aws`), Microsoft Planetary Computer's catalogue, data.gov, data.europa.eu.

## Bulk before live
For each candidate, look for a download first: S3 buckets (check "Requester Pays": that needs an AWS account and costs money), STAC catalogues, nightly dumps, regional extracts, mirrors. A download filtered locally:
- cannot get you rate-limited or banned;
- works offline and in tests;
- is reproducible (record the file's date).

Use a live API only for data that genuinely changes faster than you could download it (river flow, aircraft positions, earthquakes), and then poll no faster than the source updates.

## Read the provider, not a summary
Terms, limits and licences change. Read them on the provider's own pages and record the URL. If a page will not load for scripts (JavaScript forms, Cloudflare), read it in the browser. If a fact cannot be found, write "not stated by the provider".

## One sample request, at most
To confirm a source works and covers the area: one request, keyless if possible, with an honest User-Agent. Not a loop, not a test suite.

## Worked examples
- **1 m terrain in the US:** USGS 3DEP via The National Map (TNM Access API → direct GeoTIFF tiles on `prd-tnm.s3.amazonaws.com`), no account. OpenTopography serves the same data with an academic-only key; use it for its processing tools, not for the files.
- **OpenStreetMap features in an area:** a Geofabrik regional extract plus `osmium tags-filter`, refreshed daily with its diffs, rather than polling an Overpass server.
- **US river flow:** USGS Water Data OGC API (`api.waterdata.usgs.gov/ogcapi`), keyless at low volume, a free key for more. The legacy `waterservices.usgs.gov` is being retired (2027).
