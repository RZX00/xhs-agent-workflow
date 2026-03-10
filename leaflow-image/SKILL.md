---
name: leaflow-image
description: Generate images through a Leaflow/OpenAI-compatible image endpoint, especially when the user has a custom base URL, API key, and model id such as Gemini image-preview models exposed behind `/v1/chat/completions`. Use when Gemini-native SDK skills fail because the provider is chat-completions compatible rather than `generateContent` compatible.
---

# Leaflow Image

Use this skill when the user has a custom image-generation endpoint that looks OpenAI-compatible.

## When to Use

- The user provides a custom `base URL`, `API key`, and `model id`
- A Gemini SDK-based image skill fails because the endpoint does not support `/v1beta/models/...:generateContent`
- The provider returns image results through `chat/completions`
- You need a local wrapper that fits into a broader content or social-media automation workflow

Read `references/api-notes.md` if you need the exact response behavior.

## Commands

### Initialize config

```bash
python3 scripts/leaflow_image.py init \
  --api-key '<key>' \
  --base-url 'https://your-provider.example.com/v1/chat/completions' \
  --model-id 'your-image-model'
```

Writes config to `~/.leaflow-image/.env`.

### Check config

```bash
python3 scripts/leaflow_image.py check
```

### Generate an image

```bash
python3 scripts/leaflow_image.py generate 'A red apple on a white background' \
  --output-dir /tmp/leaflow-images \
  --output-name apple
```

The script will:
1. call the configured chat-completions endpoint
2. parse the returned Markdown
3. extract the first image URL
4. download it locally unless `--no-download` is passed

## Notes

- This skill is intentionally local-first and provider-configurable.
- Keep secrets out of chat responses.
- Prefer validating the API path with a tiny prompt before integrating into bigger workflows.
- Treat provider URL, model id, and API key as configuration rather than code defaults.
- Once stable, this can be wired into broader social-media or content workflows for AI-generated cover art or support images.
