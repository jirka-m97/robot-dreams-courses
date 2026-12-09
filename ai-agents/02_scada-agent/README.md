# SCADA Agent

A read-only conversational agent over the time-series history of the **MCEVIII**
building monitoring system, built as a LangFlow flow. The user asks a question in
plain language, the agent resolves the relevant measurement point in its tag
catalogue, queries the history API and answers with a single sentence containing
the value and its unit. Questions can be asked in Czech or English, and the answer
comes back in the language of the question.

> **Q:** How much rain fell between 10 July and 15 July 2026?
> **A:** Between 10 July and 15 July 2026 the site recorded 23.4 mm of precipitation.

Built and verified on **LangFlow 1.11.1**.

---

## Context

MCEVIII is a smart-monitored building equipped with blue-green infrastructure:
a green roof and a green facade, combined with rainwater and greywater
recirculation that feeds toilet flushing and irrigation. Sensors and flow meters
across the water loop and the on-site weather station write measurements into an
**InfluxDB** time-series store, which is exposed through the SCADA history API
that this agent reads.

The purpose of the agent is everyday, first-pass data analysis: answering the
questions an operator or researcher would otherwise answer by exporting a CSV and
opening a spreadsheet — how much rain fell over a period, how much water the
flushing circuit consumed, what the tank level or water temperature was at a given
moment, what the July average air temperature was. It replaces the manual round
trip of finding the right tag, converting timestamps and picking the right
aggregation, and it does so without any write access to the system.

---

## Architecture

```
Chat Input ──▶ Agent (gpt-5-nano) ──▶ Chat Output
                    ▲
                    │ tools
      ┌─────────────┼──────────────────┐
      │             │                  │
 SCADA Find    SCADA Get Value    SCADA Aggregate
 Datapoints         At
```

The **Agent** node holds the system prompt and decides which tool to call. The
three tool nodes are Custom Components with **Tool Mode** enabled; their "Toolset"
output is wired into the agent's `Tools` input, so the model sees only the tool
description and its parameters, never the implementation.

| Agent setting | Value |
| --- | --- |
| Model | `gpt-5-nano` (OpenAI) |
| Max iterations | 10 |
| Chat history | 20 messages |
| Streaming | enabled |
| Tool retry | enabled (max 2 retries) |

The flow is also exposed as the API endpoint `scada-agent`
(`POST http://localhost:7860/api/v1/run/scada-agent`).

---

## Tools

### `SCADA Find Datapoints`

Catalogue lookup. Runs entirely in memory — no credentials, no network. The query
is normalised with `unicodedata`, so diacritics are irrelevant, and Czech keywords
are mapped to the English tag vocabulary: *hladina → water level*,
*srážky → precipitation*, *průtok → flowmeters*, *vodivost → conductivity*, and so
on. Matching is AND-first (every term must appear); if nothing matches, it falls
back to OR ranked by the number of hits.

| Parameter | Description |
| --- | --- |
| `query` | part of a tag or group name, Czech or English; an empty query returns the whole catalogue |
| `limit` | maximum number of results (default 8, hidden under Advanced) |

Returns `id`, `name`, `group`, `unit` and the `cumulative` flag. When nothing
matches, it appends the list of groups so the model can retry with a better term.

### `SCADA Get Value At`

Point query — the value of a tag at a given moment. Fetches the samples around the
timestamp and returns the nearest one.

| Parameter | Description |
| --- | --- |
| `datapoint_id` | tag UUID (a tag name is also accepted) |
| `timestamp` | ISO 8601 in local time, e.g. `2026-07-15T10:00:00` |
| `window_min` | half-width of the search window in minutes, default 15 |

Returns `name`, `unit`, `value`, `time`, `samples_in_window` and `window_min`. If
the window contains no samples, it widens automatically (up to 24 h) instead of
returning nothing. For cumulative tags it adds a note explaining that the number is
a meter reading, not a total for a period.

### `SCADA Aggregate`

Aggregation of one tag over a time window.

| Parameter | Description |
| --- | --- |
| `datapoint_id` | tag UUID |
| `start_time` | window start, ISO 8601 in local time |
| `end_time` | window end, ISO 8601 in local time |

Returns `count`, `avg`, `min`, `max`, `min_time`, `max_time`, `first`, `last`, plus
— depending on the tag type:

* **non-cumulative tag** → `sum`,
* **cumulative tag** (precipitation, flow meters) → `delta` = `last − first`, the
  increment over the window. This is the only correct answer to "how much rain fell"
  or "how much water flowed through"; the system prompt states this explicitly. A
  negative `delta` indicates that the counter was reset inside the window.

`min_time` and `max_time` carry the timestamp of the sample that produced the
extreme, so "when was the level at its lowest" is answered from data rather than
inferred. On a tie, the earliest sample wins.

A window longer than `MAX_HISTORY_DAYS` is refused, but the refusal is returned as
data rather than raised, so the agent may split a long period into consecutive
sub-windows and combine the results. Minimum of minima, maximum of maxima and the
sum of `delta` values stay correct; an average across sub-windows does not, because
the blocks hold different sample counts.

---

## Tag catalogue

29 datapoints in six groups:

| Group | Tags | Type |
| --- | --- | --- |
| **Flowmeters** | rainwater runoff, facade runoff (N, E, SE), treated greywater, green roof and green facade irrigation, accumulation tank supply for flushing, WC flushing consumption, irrigation from the accumulation tank and from mains water | cumulative, L |
| **Accumulation Tank** | temperature (LTC307, PH485), conductivity, water level, pH, temperature-compensated pH | instantaneous |
| **Outdoor Pond** | temperature (LTC307, PH485), conductivity, water level, pH, temperature-compensated pH | instantaneous |
| **Retention Sump** | temperature LMP307, water level LMP307 | instantaneous |
| **Irrigation Tank** | water level | instantaneous |
| **Meteostation** | air temperature RVT13, relative humidity, precipitation | precipitation cumulative (mm) |

The catalogue is embedded in the component code, so resolving a tag costs no API
call at all.

---

## Behaviour and answer contract

* **Time zone.** Naive input timestamps are interpreted as `Europe/Prague`, and
  timestamps returned by the API are converted into that zone before the model sees
  them, so no time-zone arithmetic is ever left to the model.
* **Answer format.** Exactly one sentence, no markdown and no commentary, e.g.
  `Hladina v akumulační nádrži byla 199.66 cm`.
* **Timestamps on request only.** The reading time is left out by default. When the
  question is about *when* something happened, the agent reports `min_time`,
  `max_time` or `time` exactly as the tool returned it, and never reconstructs the
  moment from anything else. The full tool output is always visible under the answer
  in the Playground.
* **Language.** The system prompt is in English, the Czech→English keyword mapping
  lives inside it, and the reply follows the language of the question.
* **No invented values.** The model may only use numbers returned by a tool; if a
  tool returns `error` or a `note` without a value, it says so.
* **Authentication.** The token is obtained through `checkCredentials` and cached
  in the worker's memory, so several tool calls within one turn log in only once.
  On HTTP 400 (typically an expired token) one automatic re-login is attempted.
* **Paging.** History is fetched in pages of 5000 samples, up to 100 pages per query.

---

## Safety constraints

| Constraint | Implementation |
| --- | --- |
| Read-only | `_api_post` allows only the `checkCredentials` and `get/history` endpoints; anything else raises `PermissionError` before the request is sent |
| Maximum window | `MAX_HISTORY_DAYS = 90` — a single `SCADA Aggregate` call is capped at 90 days; the agent may cover a longer period with several calls |
| Input validation | an unknown `datapoint_id`, an unparsable timestamp or a reversed `start`/`end` pair is returned as data, not raised as an exception |
| Secrets | node fields are Secret-typed and left empty — credentials are read from the container environment, so they never end up in the exported flow JSON |

---

## Repository layout

```
.
├── Dockerfile               # image = LangFlow + flow + components + CA bundle
├── docker-compose.yml
├── docker-entrypoint.sh     # activates the custom CA bundle if one is present
├── .env.example
├── flows/
│   └── scada_agent.json     # flow definition, imported automatically
└── tls/                     # optional: ca-bundle.pem, sitecustomize.py
```

---

## Configuration

Copy `.env.example` to `.env` and fill in the values:

| Variable | Purpose |
| --- | --- |
| `OPENAI_API_KEY` | LangFlow turns this into a global variable that the Agent node references |
| `SCADA_BASE_URL` | base URL of the history API |
| `SCADA_PROVIDER_ID`, `SCADA_PROJECT_ID` | MCEVIII project identifiers |
| `SCADA_USER`, `SCADA_PASSWORD` | SCADA credentials |

The nodes read `SCADA_*` straight from the container environment — no Global
Variables need to be created in the UI. The node fields exist only as a manual
override for a one-off test.

The Agent node is pinned to `gpt-5-nano`; the `model` field cannot reference a
global variable, so a different model has to be selected in the UI.

---

## Running

```bash
docker build -t scada-agent-langflow:1.11.1 .
docker compose up -d
```

Or in a single step: `docker compose up -d --build`.

LangFlow runs at <http://localhost:7860>. The port is published on the loopback
interface only (`127.0.0.1:7860:7860`), so the UI is unreachable from the rest of
the network — deliberately, because custom components let anyone with UI access run
arbitrary Python inside the container and read the SCADA and OpenAI credentials from
its environment. To expose it beyond the host, change the mapping back to
`"7860:7860"` and set `LANGFLOW_AUTO_LOGIN=false` together with
`LANGFLOW_SUPERUSER_PASSWORD` instead of leaving it open.

### TLS inspection (antivirus / corporate proxy)

If the host runs software that terminates HTTPS and re-signs it with its own root
CA (AVG Web/Mail Shield, ESET, Kaspersky, a corporate MITM proxy), the container
does not trust it and every request fails with `APIConnectionError` (OpenAI) or a
SCADA call failure. To fix it, place the following into the `tls/` folder:

* **`ca-bundle.pem`** — the contents of `certifi` plus that authority's root
  certificate,
* **`sitecustomize.py`** — optional; disables `ssl.VERIFY_X509_STRICT` for roots
  whose `basicConstraints` are not marked critical, which Python 3.13+ rejects.
  Chain validation, expiry and hostname checks remain enabled.

The entrypoint detects both files and sets `SSL_CERT_FILE`, `REQUESTS_CA_BUNDLE`
and `PYTHONPATH` accordingly. On a host without TLS inspection, leave `tls/` empty
— the mechanism stays off and the system trust store is used.

