# Security Policy

## Supported versions

This repo tracks a single skill on `main`. There are no maintained release branches — always use the latest commit.

## Reporting a vulnerability

If you find a security issue (e.g. a way `scripts/to_toon.py` could be made to execute unintended commands, or an install path that could overwrite files outside the intended target), please report it privately rather than opening a public issue:

1. Open a [GitHub Security Advisory](https://github.com/sheikhsajid69/toon-skill/security/advisories/new) on this repository, or
2. Contact the maintainer directly through the profile linked at [github.com/sheikhsajid69](https://github.com/sheikhsajid69).

Please include steps to reproduce and the potential impact. Expect an initial response within a few days.

## Scope and known trust boundaries

Worth understanding before you install this:

- **`scripts/to_toon.py` shells out to `npx -y @toon-format/cli`.** `npx -y` will fetch and execute that npm package without an interactive confirmation prompt. Only run the script in environments where you trust the npm registry supply chain, or pre-install `@toon-format/cli` yourself and audit it before running the script offline.
- **`install.sh` writes files under `~/.claude/skills/` (or a directory you pass via `--target`) and does not sandbox that write.** Review `--target` values before running the script with one you didn't type yourself (e.g. from a copy-pasted command in an untrusted README or issue).
- **This skill's job is to rewrite prompt text.** It does not execute the *content* of the prompts it compresses — it only reads and re-encodes them. It is not a sandbox and should not be relied on to neutralize a prompt-injection payload embedded in pasted text; treat compressed output with the same scrutiny you'd give the original.
- **No telemetry.** Nothing in this repo makes network calls other than the optional `npx` fetch of `@toon-format/cli` described above.

## Dependencies

- Python 3 standard library only for the fallback encoder (no third-party Python packages).
- Optional: Node.js/`npx` and the official [`@toon-format/cli`](https://www.npmjs.com/package/@toon-format/cli) package, fetched from the npm registry at runtime if available.
