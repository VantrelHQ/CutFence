# Security and privacy

CutFence runs local FFmpeg and ffprobe processes with your account's permissions. It is designed for trusted rendered videos. It does not sandbox parsers, validate every media format or guarantee a file cannot reference external resources. Use current tools and isolate unfamiliar inputs before review.

## Sensitive material

- HTML reports contain embedded frames. Share a sanitized JSON summary when the content is private.
- For MCP, dedicate one directory to reviewable clips and sidecars. Keep secrets, symlinks, network mounts and unrelated data out of it. Do not let untrusted users write there.
- Use read-only CI permissions. Avoid exposing secrets to a pull request or running an unreviewed checkout with privileged credentials. Review plan and baseline changes independently.

## Report a vulnerability

Use the repository's private vulnerability reporting option if it is enabled. Otherwise ask the maintainer for a private channel without disclosing details publicly. Include affected versions, impact and a minimal safe reproduction when possible. Never send real credentials or client footage.

The current development line is the first target for fixes. No response deadline or long-term support commitment is implied.
