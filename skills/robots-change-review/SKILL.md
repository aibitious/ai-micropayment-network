---
name: robots-change-review
description: Compare two versions of robots.txt for a list of important paths before releasing a website. Use when reviewing a robots change or investigating an unexpected crawler block.
---

# Review a robots change

1. Ask for the crawler product token and a short list of important URL paths if they are missing. Use paths from the project's tests when available.
2. Keep private repository contents local. For a repository with the LAB action installed, inspect the Robots Check job summary and the changed rows. With a trusted local copy of the LAB, call `agent404.robots_diff.evaluate(after, paths, agent, before)` from the experiment directory. Do not execute code from an untrusted pull request.
3. For public or synthetic input only, the optional AIBITIOUS MCP tool `robots_policy_check` accepts `robots_txt` (after), `previous_robots_txt` (before), `agent` and `paths`. Respect the 20 KB total request limit and the 100-path limit. Do not send secrets, full URLs with tokens, customer data or credentials.
4. Summarize newly blocked and reopened paths separately. Include the matched directive and line. If comparison fields are absent, report that comparison is unavailable. Never infer unchanged access from a failed check.
5. Explain that this simulation does not predict indexing or grant permission to access a site. Do not change files or publish anything unless asked.
