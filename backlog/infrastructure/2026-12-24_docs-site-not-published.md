---
id: "2026-12-24_docs-site-not-published"
title: "Built documentation is deployed to gh-pages but not served"
status: "Proposed"
priority: "Medium"
created: "2026-12-24"
last_updated: "2026-12-24"
category: "infrastructure"
related_cips: []
no_cip_reason: "Hosting configuration; no design change to VibeSafe itself."
owner: "Neil Lawrence"
dependencies: []
tags:
- backlog
- infrastructure
- documentation
---

# Task: Publish the documentation site

## Description

`.github/workflows/docs.yml` builds the Sphinx docs and, on `main`, pushes them to the `gh-pages` branch. GitHub Pages is not enabled for the repository: the Pages API returns 404. `https://lawrennd.github.io/vibesafe/` redirects to `https://inverseprobability.com/vibesafe/`, which also returns 404 (checked 2026-12-24).

Compression moves CIP knowledge into formal docs, and REQ-0003's guidance lives there too, so readers can currently only reach them as Markdown on GitHub.

## Acceptance Criteria

- [ ] A hosting decision is recorded: GitHub Pages under the existing custom domain, ReadTheDocs, or GitHub Markdown only
- [ ] If hosted, the site serves the latest `main` build, including `patterns/README.html`
- [ ] README and the agent prompts link to the published site, or the workflow's deploy step is removed if not hosting

## Related

- REQ-0003

## Progress Updates

### 2026-12-24
Task created with Proposed status, found while reviewing REQ-0003.
