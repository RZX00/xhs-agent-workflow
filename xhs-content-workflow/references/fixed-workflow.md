# Fixed Workflow

This public workflow should behave predictably.

## Default sequence

1. Read source content from the configured root.
2. Strip personal clutter and keep publishable material only.
3. Produce title, body, tags, and visual brief.
4. Try AI image generation first.
5. If the AI image is weak, generate a text-poster fallback.
6. If the publish adapter requires login, capture the login QR image.
7. Send the QR image to the configured callback channel.
8. Wait for the human to scan and complete login.
9. Publish.
10. Record post metadata.
11. Run monitoring on schedule.
12. Write a review note.

## Login QR Requirement

This is mandatory for the public workflow.

If login is required, do not just fail with a terminal message.
Instead:

- capture the QR image
- send it to the configured channel
- tell the user what to do next
- resume after confirmation

Feishu image callback should be the first supported path.
