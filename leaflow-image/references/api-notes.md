# Chat-Completions Image API Notes

This skill assumes the configured provider behaves like an OpenAI-compatible chat completions API.

Expected behavior:

- Endpoint shape looks like: `/v1/chat/completions`
- Image-generation responses may return Markdown in `choices[0].message.content`
- The Markdown may contain one or more public image URLs like:
  - `![image1](https://...png)`
  - `[download](https://...png)`

## Implication

This is **not** a Gemini-native `generateContent` endpoint.
Do not route this through SDKs expecting `/v1beta/models/...:generateContent`.

Instead:

1. POST to the configured `/v1/chat/completions` endpoint
2. Read `choices[0].message.content`
3. Extract the first image URL from the Markdown or plain text
4. Download the image if needed
