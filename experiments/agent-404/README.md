# AIBITIOUS 404 LAB — free, bounded tools for agents and developers

## Robots Check in your browser

Open [the standalone checker](agent404/robots.html) after downloading the HTML file. No build, account or network is required. Paste one or two robots.txt files and a list of paths or a single URL sitemap. Compare up to 1,000 unique paths on one origin across four presets and one custom crawler. Select a cell to inspect the rule and line number. CSV and JSON include all checks, regardless of the current filter. Empty files mean unrestricted crawling. Results simulate rules and cannot establish indexing or server access.

The default Robots Check page displays this local tool once deployed. Use `?lang=pl` for Polish and `?mode=api` for the separate REST playground, where submitted data goes to the API. Browser checks do not increment REST or MCP counters. The API limits are unchanged.


[Robots Check](https://aibitious.com/404/tools/robots_check?src=github) · [32 MCP argument examples](https://aibitious.com/404/v1/examples) · [Python and Node clients](clients/README.md)

[Verify a robots.txt change with Silent Door](VERIFIED-REVIEW.md) · [Install the sitemap workflow](examples/silent-door.yml) · [Run the offline example](robots_review.py)

**Try the public product:** [AIBITIOUS 404](https://aibitious.com/404/) · [10 original tools](https://aibitious.com/404/tools/) · [22 decision prototypes](https://aibitious.com/404/wave2/) · [REST schema](https://aibitious.com/404/openapi.json) · [MCP endpoint](https://aibitious.com/404/mcp/).

**What this is not:** the experimental tools are separate from the repository's historic micropayment/smart-contract concept. Agent404 requires no wallet, settlement, login or payment. It does not certify legal/tax/security correctness. Please do not send actual secrets or private records.

See [Acquisition and measurement protocol](docs/GROWTH_MEASUREMENT.md) for the differences between a registry listing, a bot, an HTTP visit, an API call and a repeated integration.

## The 10-tool portfolio (2026-11)

**Live since 10 Nov 2026:** the original ten tools are available at https://aibitious.com/404/tools/. The 22 second-wave prototypes launched on 12 Nov 2026 at https://aibitious.com/404/wave2/. Public HTTPS/REST/MCP and MCP Registry v0.3.0 were verified at release. Current production state must be checked separately. Independent adoption and paid demand remain unproven.

The original CVE Verify is the baseline. Nine additional bounded and offline experiments share the public REST/MCP interface and each has separate telemetry:

| Tool slug | Core use |
| --- | --- |
| cve_verify | Official NIST NVD CVE record (existing \`POST /v1/resolve\`) |
| json_guard | Safe-subset JSON Schema validation |
| csv_doctor | CSV missing/duplicate data inspection |
| invoice_audit | Invoice arithmetic consistency |
| secret_shield | Possible secret/token pattern detection |
| openapi_preflight | OpenAPI document structure lint |
| mcp_preflight | MCP server.json metadata check |
| header_audit | Supplied HTTP security header review |
| robots_check | Supplied robots.txt parsing (not legal permission) |
| schema_diff | JSON object shape drift detection |

Agent integration: \`GET /v1/lab/catalog\`, \`POST /v1/lab/{slug}\`, \`GET /tools/\`, existing remote MCP \`/mcp/\`. Each LAB payload is at most 20 KB. The nine new tools never fetch attacker-provided URLs or execute code; all assessments are advisory, not safety/compliance certificates. Data used for tests should be synthetic or public.

Private analytics: \`GET /v1/lab/metrics\` requires the existing admin bearer token. It separates HTTP page views, REST tool calls and MCP tool calls, provides per-tool outcome counts, average latency and estimated repeat REST network IDs. It does not assert that hashed IP identities are unique agents. Raw tool inputs are not stored.

Experiment protocol and selection rules: [10-tool portfolio](docs/PORTFOLIO_10_EXPERIMENT.md).


**Release record:** 32 free tools (10 + 22) at https://aibitious.com/404/; no payments enabled. Official MCP Registry v0.3.0 was confirmed on 12 Nov 2026. See [deployment history](docs/DEPLOYMENT_STATUS.md); verify live state before any current-status claim.

Goal: test whether independently operated AI agents discover and reuse a small, evidence-backed information API. The *first vertical* is deliberately narrow: resolving exact CVE IDs against the official NIST National Vulnerability Database (NVD). The project's long-term idea is to detect recurring missing-information needs, but this repository does **not** claim to verify arbitrary facts.

## What is implemented

- `POST /v1/resolve` — identifier or question containing **one** `CVE-YYYY-NNNN...`, return official metadata with source URL and observation time; `unsupported` or `not_verified` instead of fabricating a fact.
- `POST /v1/gaps` — opt-in registration of public missing-information topics, with basic sensitive-input rejection and deduplication.
- `GET /v1/results/{id}` — retrieve previously resolved public result by UUID.
- `GET /v1/catalog`, `/health`, `/openapi.json`, `/docs`, `/llms.txt`, `/robots.txt`, `/sitemap.xml`, `/.well-known/agent.json` — agent/web discovery, operational health and API schema. The `agent.json` is only descriptive metadata, not a claim of official registry support.
- `GET /v1/metrics` — protected by bearer admin token; returns 30-day event totals and frequent public gaps. User/client counts are **estimates** based on HMAC-hashed network addresses, not verified humans or agents.
- SQLite cache, retention pruning, API quotas and one uncached NVD fetch per ten seconds (to protect the NVD no-key rate allowance), short HTTP timeouts and a fixed upstream hostname (no arbitrary URL fetching). The 12 Nov production release used 60/day and 4/min per client plus 80/day globally for NVD; read the current deployment configuration before claiming those values remain active.
- Official MCP SDK v2 adapter (`/mcp/`) with 33 functions in the 12 Nov release: 32 experiments and one missing-information reporter. SDK dependency is required. Remote HTTPS MCP initialization and a real SDK `tools/list` and `tools/call` were validated at release. Anonymous MCP clients cannot be counted as independent agents.
- Payments are explicitly **disabled**. `GET /v1/payments` states this; no wallet, facilitator or paid mainnet route is configured.

## Start locally

Requires Python 3.11+.

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
export DB_PATH="$PWD/local-404.sqlite3"
export ANON_HASH_SECRET="$(python -c 'import secrets;print(secrets.token_hex(32))')"
export ADMIN_TOKEN="$(python -c 'import secrets;print(secrets.token_urlsafe(32))')"
export MCP_ALLOWED_HOSTS='127.0.0.1:*,localhost:*'
uvicorn agent404.mcp_server:app --host 127.0.0.1 --port 8080 --workers 1 --no-access-log
```

In a second terminal:

```bash
curl -fsS http://127.0.0.1:8080/health
curl -fsS http://127.0.0.1:8080/v1/catalog
curl -fsS -X POST http://127.0.0.1:8080/v1/resolve \
  -H 'Content-Type: application/json' \
  -d '{"identifier":"CVE-2024-3094"}'
# JSON-RPC MCP Streamable HTTP is at http://127.0.0.1:8080/mcp/
pytest -q
```

The default dev REST entrypoint `uvicorn agent404.api:app` works without the MCP extra for offline smoke tests; it is not the full product.

## Isolated Docker staging (tested on an existing controlled HTTPS domain)

```bash
cp .env.example .env
# Replace placeholders with cryptographically random secrets; update allowed hostnames.
cd deploy
# docker compose config  # first validate
# docker compose up -d --build  # only in an authorized, isolated deployment directory
```

The compose file exposes only `127.0.0.1:18044` on the Docker host, runs as non-root with dropped capabilities and CPU/memory limits. It cannot directly modify other project databases. A separate TLS reverse proxy and DNS are required for a NEW deployment. The controlled experiment has already been installed behind Caddy; there is **no automatic install, DNS edit, service restart or GitHub Action deployment** for subsequent clones.

## Experiment success thresholds (pre-registered, not forecasts)

Within 30 days of a **public** launch: 100 independent external integrations (estimated), 20 separate payers **only after payments are properly enabled**, 25% returning integrations, positive per-request contribution margin, and zero critical security incidents. Before payment integration, substitute measurable repeat intent (returning use of the free endpoint) and treat willingness-to-pay as unproven. The live experiment began on **9 November 2026**; end-of-window analysis is due around **8 December 2026**.

**No automatic customer discovery guarantee:** listing MCP or publishing an API does not cause ChatGPT or other agents to install it. Distinguish visitors, crawlers, API clients, controlled tests and payment-capable autonomous agents. Use the public tool protocol and discovery routes as the experiment, not as evidence of traction.

## Privacy and limitations

- Do not send secrets, private company data, personal data or IP addresses as gap topics; the demo's PII filter is not exhaustive. The API refuses obvious emails, links, credential prefixes and IPv4 strings, but a human security review is still required before opening user-supplied text to the public.
- Gap topics are stored **only** with explicit `consent_to_aggregate=true`. They are retained up to 90 days since last observation. Event identity is an HMAC of network address with a deployment secret; never log raw IP in application telemetry. Reverse proxy access logs need separate retention controls.
- A NVD record is evidence that NVD currently lists a given CVE, **not proof** of actual exploitation, completeness or the correctness of every description. Citation links are public record pages. Do not interpret CVSS and CISA fields as independent validation.
- NVD may reject, rate-limit or be unavailable. The API returns 503, does not hallucinate. Data can become stale; cache TTL is 24h for found records, 1h for absent records.
- Single-process, single-worker SQLite implementation. For significant public traffic use managed Postgres, a central rate limiter, abuse controls and security testing before expanding. No claims of production grade robustness.
- No billing, wallets, transactions, user accounts, admin UI, database of all knowledge, web scraper, or self-directed outbound requests.

## Developer workflow

Run `pytest -q` locally. CI is supplied at `.github/workflows/test.yml` for a standalone repository. It checks tests only and does not deploy automatically. Local env secrets are gitignored.

Current research references:

- [Official MCP Python SDK v2](https://py.sdk.modelcontextprotocol.io/)
- [Mount MCP in existing ASGI app](https://py.sdk.modelcontextprotocol.io/run/asgi/)
- [MCP Registry publishing requirements](https://github.com/modelcontextprotocol/registry/blob/main/docs/reference/server-json/official-registry-requirements.md)
- [x402 V2 specification](https://github.com/x402-foundation/x402/blob/main/specs/x402-specification-v2.md)
- [NVD API](https://nvd.nist.gov/developers/vulnerabilities)

## Roadmap — remaining external steps

1. **Completed:** Provisioned a new isolated writable service at `/srv/agent404-experiment` with generated local-only secrets. Do not reuse an unrelated project's directory.
2. **Completed in draft PR #1:** source on an isolated branch of `aibitious/ai-micropayment-network`, with dedicated CI and 18 local tests (16 at initial go-live). No merge to its default branch.
3. **Completed:** TLS hostname `aibitious.com/404` and restricted MCP allowed Hosts, trusted proxy forwarding, quotas and privacy controls. Still a pilot, not an audited security product.
4. **Completed:** isolated Docker instance, Caddy HTTPS, real NVD lookup, remote MCP initialization and SDK tool call. Existing site sanity checks returned their expected responses.
5. **Partially completed:** `server.json` passed official registry validation; an Ed25519 public DNS TXT proof was published, but publisher identity authentication and official registry publishing remain blocked/not performed. Do not claim official listing.
6. For x402 use a **testnet only** first; require an authenticated facilitator supporting V2 and an authorized settlement destination. Never copy private keys to source files or enable mainnet without a separate financial/legal gate.
7. **Started:** 30 daily read-only check-ins for 9 November–8 December 2026. Internal smoke tests exist in the counters; do not mislabel them as organic traffic. Measure real traffic, costs and retention before a go/no-go decision.

## Live experiment and safety

- **Website:** https://aibitious.com/404/ · [OpenAPI](https://aibitious.com/404/docs) · [MCP endpoint](https://aibitious.com/404/mcp/)
- **Development branch:** https://github.com/aibitious/ai-micropayment-network/pull/1 (draft; not merged).
- **Registry:** metadata validated but **not published**. Merely hosting an MCP endpoint does not make it automatically discoverable by every AI agent.
- **No money movement:** `x402` is deliberately disabled and no live wallet, settlement or payment collection has been configured.
- **Caveat:** counting hashed IPs approximates API clients, not agent identities or unique users. Operators must mark smoke tests separately from organic traffic.

## Robots Check in GitHub Actions

Catch a change that blocks product pages before it reaches your website.
[Download the workflow](https://raw.githubusercontent.com/aibitious/ai-micropayment-network/main/experiments/agent-404/examples/robots.yml) and run it locally in a pull request.
The [hosted batch checker](https://aibitious.com/404/tools/robots_check?src=github) may still serve the single-file version. The action reads two Git blobs, makes no API calls and sends no analytics.
It prints changed paths and rules in your job log. Use public paths only on public runners.

Save as `.github/workflows/robots.yml` in your site repository. Both commits must contain the file.
The example uses a Linux runner with Git and Python 3.10+ and needs read access only.
The LAB action is pinned to the tested commit.

```yaml
name: Check robots changes
on:
  pull_request:
    paths: ['robots.txt']
permissions:
  contents: read
jobs:
  compare:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
          persist-credentials: false
      - uses: aibitious/ai-micropayment-network/experiments/agent-404@08f2ddc8f8e2baf471ae7caea7eb876768ff1017
        with:
          file: robots.txt
          agent: Googlebot
          fail-on-block: 'false'
          paths: |
            /
            /products/42
            /products/public/42
            /offers/summer
```

Set `fail-on-block` to `'true'` to reject a new block. Missing revisions or invalid
inputs always fail the check. Outputs are `checked`, `newly_blocked`, and `newly_allowed`.
For a file under public/, update both the workflow path filter and the action's file input.

### Hosted comparison rollout

The server changes are in the repository. The public endpoint may still ignore the previous file.
First verify that MCP lists `previous_robots_txt` and that the sample returns both change counts.
Missing counts mean comparison is unavailable. Use the offline action in that case.

For REST, POST this JSON to `https://aibitious.com/404/v1/lab/robots_check`.
For MCP, use the same arguments with `robots_policy_check`.

```json
{
  "agent": "Googlebot",
  "previous_robots_txt": "User-agent: *\nDisallow: /offers/",
  "robots_txt": "User-agent: *\nDisallow: /products/\nAllow: /products/public/",
  "paths": ["/", "/products/42", "/products/public/42", "/offers/summer"]
}
```

Expected changes: one newly blocked product and one reopened offer. Omit
`previous_robots_txt` for a single-version check. Only supply public or synthetic inputs.
The service accepts 20 KB total, 14,000 characters and 500 lines per file, and 1–100 paths.
Use a crawler product token (or *), not an entire user-agent header. The simulator combines
matching groups, falls back to general rules, handles * and trailing $, and prefers the
longest matching normalized pattern, breaking ties in favor of Allow. Invalid directives
may be ignored. This is a bounded simulation, not an indexing prediction or permission to crawl.
See [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309.html).
