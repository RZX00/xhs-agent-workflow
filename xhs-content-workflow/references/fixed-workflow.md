# Fixed Workflow

This public workflow should behave predictably.

## Default sequence

1. Read source content from the configured root.
2. Strip personal clutter and keep publishable material only.
3. Produce title, body, tags, and visual brief.
4. Try AI image generation first.
5. Prefer the companion `leaflow-image` skill as the default image path.
6. If the AI image is weak, generate a text-poster fallback.
7. If the publish adapter requires login, capture the login QR image.
8. Send the QR image to the configured channel.
9. Wait for the human to scan and complete login.
10. Publish through the local post-MCP wrapper: prefer API when tags/topics must be attached deterministically; otherwise use the browser creator-page path first and fall back to API when possible.
11. Record post metadata.
12. Run monitoring on schedule.
13. Write a review note.

## Post-MCP publish contract

The public workflow should no longer require MCP for publishing.

Default expectation:

- use local browser / API wrappers or equivalent local adapters
- keep the route decision in the stable wrapper layer
- use API when topic attachment must be deterministic
- use browser publish when the creator page is the better path
- keep QR-login callback in the workflow for browser re-auth cases

If the implementation changes later, keep the **workflow contract** stable even if the concrete adapter or CLI changes.

## Login QR Requirement

This remains mandatory for the public workflow.

If login is required, do not just fail with a terminal message.
Instead:

- capture the QR image
- send it to the configured channel
- tell the user what to do next
- resume after confirmation

Feishu image callback should be the first supported path.

## Current creator-page publish contract

The latest working creator-page flow is:

1. open `https://creator.xiaohongshu.com/publish/publish`
2. switch to `上传图文`
3. upload image assets
4. fill the title input matching `填写标题会有更多赞哦`
5. fill the正文 editor implemented with Tiptap / ProseMirror
6. scroll to the bottom action bar
7. click the final `发布` button
8. treat `published=true` in the resulting URL as a success signal

If the creator-page DOM changes again, update the adapter implementation without changing the workflow contract above.
