# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Write the protocol page's _metadata.yml from protocol/_quarto.yml.

Keeps the authors, affiliations and citation in one place, and drops the
project, format and logo settings that belong to the standalone render.
"""

import sys

import yaml

KEEP = ["authors", "affiliations", "citation", "google-scholar", "date-format"]
HTML_KEEP = ["number-sections", "reference-location", "tbl-cap-location"]

src, dst = sys.argv[1:3]
with open(src) as f:
    config = yaml.safe_load(f)

meta = {k: config[k] for k in KEEP if k in config}
html = config.get("format", {}).get("html", {})
meta |= {k: html[k] for k in HTML_KEEP if k in html}

with open(dst, "w") as f:
    f.write(f"# Generated from {src} by scripts/protocol_metadata.py\n")
    yaml.safe_dump(meta, f, sort_keys=False, allow_unicode=True)
