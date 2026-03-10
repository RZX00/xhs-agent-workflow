---
name: xhs-content-workflow
description: Public, reusable Xiaohongshu content workflow for turning local notes into publishable posts. Use when an agent needs a fixed pipeline that: (1) selects content from a configurable source root, (2) extracts title/body/tags, (3) prioritizes AI-generated images, (4) falls back to text posters when needed, (5) captures login QR codes and sends them to a configured channel such as Feishu, and (6) records publish and review metadata without relying on one user's private local setup.
---

# XHS Content Workflow

Use this as the **public** version of the workflow.
Do not hardcode one person's local paths, account ids, or private service endpoints.

Read `references/fixed-workflow.md` before wiring adapters or login flows.

## Core Requirements

- Treat the content root as configurable.
- Treat the image provider as configurable.
- Treat the publish adapter as configurable.
- Default to AI-generated images first.
- If login is required, send the QR image to the configured callback channel.
- Keep the workflow fixed even when adapters change.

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

## Suggested Resource Split

- `scripts/` should hold adapter scripts and config loaders
- `references/` should hold workflow rules, callback rules, and example contracts

## First implementation target

Implement the workflow around these generic phases:
1. Source selection
2. Copy extraction
3. Image generation
4. QR-login callback if needed
5. Publish
6. Monitor
7. Review
