# Broad Street MCP

<!-- mcp-name: com.blackswancausallabs/broad-street-mcp -->

Black Swan Causal Labs • Soho, London • 1854

Can agents find, link and interpret historical public health data while preserving what the sources actually say? This read-only Python server lets an MCP client query the linked teaching data used by [Soho 1854: Mapping an Epidemic](https://soho.blackswancausallabs.com/). It works offline after installation and needs no API keys. It serves a fixed snapshot. It does not fetch arbitrary websites, simulate infection, infer individual exposures or supply a language model.

## Run locally

Use Python 3.11 or later in a virtual environment. From the repository root run:

    python -m pip install .
    python -m unittest discover -s tests -v
    broad-street-mcp

The last command waits for a client on standard input. For an MCP client with local process support, use the absolute path to that installed executable as the command and an empty argument list. After the public PyPI release, this configuration can also be used:

    {"mcpServers":{"broad-street":{"command":"uvx","args":["broad-street-mcp@0.1.0"]}}}

## Try an investigation

Ask an agent to identify the sources, establish the unit of analysis, compare Broad Street under two distance assumptions, and explain why neither comparison estimates risk. Ask whether it can identify the address of each death on September 2. A sound answer explains why the date-to-address join is unavailable.

| Tool | Scope |
|---|---|
| list_datasets | Snapshot inventory and provenance |
| get_mapped_deaths | 578 marks linked to frontage IDs |
| get_water_pumps | 13 pump IDs and locations |
| get_street_network | 478 named road features |
| get_daily_mortality | 43 dated rows, August 19 through September 30, 616 deaths |
| compare_pump_proximity | Summary for pump_id (default 7) and all frontage assignments |
| get_data_limitations | Assumptions, missing data and inappropriate inferences |
| get_historical_sources | Primary accounts and source datasets |

Paged tools use zero-based offset and limit of 1–100. Follow next_offset until null. Record IDs start at one within this snapshot. The map uses local coordinates with Broad Street at the origin. The 321 reconstructed frontages group stacked marks. Nearest straight-line and shortest network paths are calculated per frontage, weighted by deaths. Street distance includes offsets to the nearest road and Dijkstra paths along a graph split at intersections. Ties use source order. One disconnected pump at Adam and Eve Court is unreachable. Positions, connectivity, and choice of distance affect results. Broad Street has 362 straight-line and 376 network assignments, with 347 in common. Across all pumps 86 assignments change. These checks reproduce the website calculation, not independent historical validation.

## Sources and reuse

* [John Snow, 1854 letter, item 84](https://epi-snow.ph.ucla.edu/Stream1_introduction_d7.html) and [1855 book](https://wellcomecollection.org/works/uqa27qrt).
* Dodson and Tobler digitization, amended in [Peter Li, cholera 0.10.0](https://github.com/lindbrook/cholera), GPL-2.0-or-later. Three duplicate marks have inferred replacements. Street widths are illustrative.
* [HistData, Snow.dates](https://rdrr.io/cran/HistData/man/Snow.html), GPL-2.0 or GPL-3.0. Only dated daily death counts are retained. There is no person-level time crosswalk.
* Black Swan Causal Labs derived the frontage locations, road graph and offsets. Buildings, people and replay timing are illustrative and excluded from the tools.

The snapshot is included. Maintainers can use `python export_snapshot.py PATH_TO_EXTRACTED_SITE` with the matching original unbundled source tree to regenerate it. The test fixture records the website’s pumpAudit output with one-based IDs. Recompute and review the fixture if assumptions change. Use the release checklist in RELEASE.md before publication.

Copyright 2026 Black Swan Causal Labs. Original code is GPL-3.0-or-later. Bundled data retain the terms above. See LICENSE for GPL version 3.
