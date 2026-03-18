---
name: xhs-content-workflow
description: Public, reusable Xiaohongshu agent workflow for turning local notes into publishable posts. Default to AI-image-first generation through the companion `leaflow-image` skill and publish through a post-MCP browser/API hybrid wrapper: prefer API when tags/topics must be attached deterministically, otherwise use the creator-page browser path first and fall back to API when possible. Keep login QR callback in the workflow when re-auth is needed.
---

# XHS Content Workflow

Use this as the **public** version of the workflow.
Do not hardcode one person's local paths, account ids, or private service endpoints.

Read `references/fixed-workflow.md` before wiring adapters or login flows.

## Core Requirements

- Treat the content root as configurable.
- Treat the image provider as configurable, but prefer the companion `leaflow-image` path by default.
- Treat the publish layer as configurable, but default to a **post-MCP hybrid wrapper**.
- Default to AI-generated images first.
- If login is required, send the QR image to the configured callback channel.
- Keep the workflow fixed even when adapters change.
- Prefer local browser / API wrappers over MCP for publishing.

## Public Workflow Contract

Inputs:
- content source root
- image provider config
- publish adapter config
- login QR callback config

Outputs:
- publishable title
- publishable body
- image asset
- publish result
- metadata for monitoring and review

## What This Public Skill Should Avoid

- Personal absolute paths
- Private account ids
- Private API keys
- One-machine-only assumptions
- One-provider-only logic in the workflow layer
- MCP-only assumptions in the publish path

## Suggested Resource Split

- `scripts/` should hold adapter scripts and config loaders
- `references/` should hold workflow rules, callback rules, and example contracts

## Current default implementation target

Implement the workflow around these generic phases:
1. Source selection
2. Copy extraction
3. Image generation (default: Leaflow companion skill)
4. QR-login callback if needed
5. Publish (default: post-MCP browser/API hybrid wrapper)
6. Monitor
7. Review

## Default scripts in this public repo

- `scripts/load_config.py` — load workflow config from env / `.env`
- `scripts/send_login_qr.py` — send login QR image through the configured callback channel
- `scripts/publish_post.py` — stable hybrid wrapper entry for publish
- `scripts/publish_via_camoufox.py` — current direct creator-page browser adapter

## Notes for agents

- Prefer `python3 scripts/publish_post.py ...` as the stable entry.
- `publish_post.py` owns route selection: prefer API when tags/topics must be attached deterministically; otherwise use the browser path first and fall back to API when possible.
- Treat `publish_via_camoufox.py` as the concrete browser adapter implementation for the current creator-page DOM.
- Keep the QR callback requirement in the workflow even if an already-saved cookie often avoids it.
- The workflow layer should prefer `leaflow-image` for visuals before considering non-AI fallback images.
- Do not use MCP for publishing in this public version.
