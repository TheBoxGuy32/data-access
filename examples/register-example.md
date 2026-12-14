# Sources register (example)

One block per source. `python3 scripts/dakit.py register-check THIS_FILE` checks that every field is filled. Write "none" or "not stated by the provider" rather than leaving a field blank: a blank means nobody looked.

### USGS earthquake feeds
- **Provider:** U.S. Geological Survey, Earthquake Hazards Program
- **What it gives:** Earthquakes worldwide as GeoJSON: past hour, day, week, month; magnitude, depth, time, tsunami flag
- **Used by:** example-globe-project
- **Data URL:** https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php
- **Terms URL:** https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits
- **Access:** none (no account, no key)
- **Identity:** none needed
- **Sign-up steps:** none
- **Automated sign-up:** not applicable
- **Automated use:** allowed; feeds are built for polling. The day feed updates every minute, so polling faster than that is waste
- **Rate limits:** not stated; feeds are cached static files. Poll the day feed every 1-2 minutes at most, the month feed hourly
- **Licence:** US public domain
- **Attribution:** "U.S. Geological Survey" (courtesy credit requested)
- **Bulk or mirror:** the FDSN event web service for history (https://earthquake.usgs.gov/fdsnws/event/1/), ComCat downloads
- **Fit:** good for a live layer; magnitudes are revised for hours after an event
- **Status:** active
- **Key name:** none
- **Checked:** 2026-12-14, terms page read and one sample request (HTTP 200)
