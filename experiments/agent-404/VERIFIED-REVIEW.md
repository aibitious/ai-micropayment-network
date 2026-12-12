# Verified robots review

[Silent Door](https://silent.aibitious.com/) helps a reviewer work on the exact inputs used by the author. Robots Check compares crawler rules for every path in a supplied sitemap. The reviewer can stop a release if a path becomes blocked or the inputs change in transit.

## Try it offline

From a trusted checkout of this repository, with Python 3.10 or later, run

```sh
python -I experiments/agent-404/robots_review.py --demo
```

The synthetic shop has four paths. Googlebot loses access to `/products/42` because of line 2. The public exception remains open. Access to `/offers/summer` reopens. The report includes the directives and a SHA-256 receipt covering the three original files, crawler token and full comparison. No network request or account is required.

## Review a real change

1. Put the old rules in `before.txt`, the candidate in `after.txt` and the candidate URL set in `sitemap.xml` in a dedicated directory. Use actual file bytes. An absent baseline needs investigation. Do not silently substitute empty rules.
2. Run the first command below. Retain the producer's `receipt_sha256` independently of the files.
3. For an authorized handoff with Silent Door local 0.6.1, call `capture_local_handoff` on those three relative paths. Keep the returned manifest digest separately. Call `receive_local_handoff` into a fresh accessible directory. At the receiver, call `verify_received_handoff` with the original bundle and manifest digest. Require READY, then run the second command against that directory using the **review receipt** from step 2. A shared, stable directory also works directly.
4. Use the same trusted version of the reviewer on both sides. Inspect changes and decide whether the new blocks were intentional. Rerun after corrections. The two hashes have different purposes. Neither authenticates the author or certifies content safety.

```sh
python -I experiments/agent-404/robots_review.py --folder ./candidate --agent Googlebot
python -I experiments/agent-404/robots_review.py --folder ./received --agent Googlebot --expect ORIGINAL_RECEIPT_SHA256 --fail-on-block
```

Exit 1 means invalid input or a mismatch. Exit 2 flags a new block when `--fail-on-block` is set. Exit 0 means the configured check passed. Inspect `blocked_after` for pre-existing blocks. A match proves reproducibility only. This offline simulation does not forecast indexing or authorize crawling.

Use a UTF-8 URL set with 1–100 unique paths on one HTTP(S) origin, without credentials, queries or fragments. Sitemap indexes and DTDs are unsupported. The sitemap limit is 512 KiB. Each rules file is limited to 14,000 characters, 500 lines and 56,000 bytes. Keep reports private if they contain sensitive paths.

## Optional MCP planning

Only with permission to disclose filenames, call `prepare_repository_handoff` at [Silent Door MCP](https://silent.aibitious.com/mcp) with these example arguments.

```json
{"entries":[{"path":"before.txt","kind":"file"},{"path":"after.txt","kind":"file"},{"path":"sitemap.xml","kind":"file"}]}
```

Inspect all decisions locally. Public MCP only plans filenames. It does not deliver files, run the comparison or approve sharing. Never send contents, repository URLs or credentials to the planner. The CLI works independently. Local runs send no usage telemetry.
