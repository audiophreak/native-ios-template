# Project rules

This repository is the **native iOS Copier template** (`copier.yml` + `template/`), versioned by git tags. It is an
add-on to `web-core-template`: it renders only `ios/` and its own answers file (`.copier-answers.ios.yml`) into the
directory of a project that the web template generated with `auth` and `native_client`. It is not a generated
application, and it never contains or rewrites a web file.

## Commands

- `uv sync` — create the project-local environment from `uv.lock`
- `uv run pytest -m "not xcode"` — fast tests (rendering, layering, static rules, pins)
- `uv run pytest` — everything, including the generated client, `swift test` and `xcodebuild` for the simulator
  (needs Xcode 26 and an iOS Simulator runtime)
- `uv run python tools/gen_pbxproj.py [--check]` — the Xcode project is generated once by this tool and committed

## Working agreement

- These rules supplement any global agent instructions (personal or organizational). Where both apply, follow the stricter one; nothing here relaxes a broader control unless its owner explicitly approved that.
- Plan first for anything beyond a trivial fix; wait for approval on breaking changes.
- Keep changes small. Do not add, upgrade or remove dependencies without approval; pin exact versions (`pyproject.toml`,
  `uv.lock`, the Swift packages and their `Package.resolved`) and keep the two-week release-age rule (`docs/dependencies.md`).
- Do not commit, push, tag, publish or rewrite history unless explicitly asked. Never move or delete a published tag.
- Work is not done until `uv run pytest` passes. Report actual results, including failures.
- Any change under `template/` or to `copier.yml` needs a matching test. Record user-visible changes in `CHANGELOG.md`.

## Template rules

- Output contains no secrets, credentials, team identifiers, provisioning material, usernames or home-directory paths.
- Only files that need substitution get the `.jinja` suffix. The Xcode project, the Swift sources and the generated client
  are verbatim; names, bundle identifier and API address live in `Config/*.xcconfig`.
- The client in `Sources/APIClient` is generated (`ios/scripts/generate-client.sh`) from `Contract/openapi.json`, which is a
  copy of a **published** `web-core-template` contract (`tools/web_contract.json` records which). Never edit either by hand.
- Release is https only, with no App Transport Security exception; Debug may use `NSAllowsLocalNetworking`. Certificate
  validation is never disabled or pinned. The session token is only ever in the Keychain.
- No `_tasks`, `_migrations` or `_jinja_extensions` in `copier.yml` (they would need `--trust`).
- `ios/AGENTS.md` carries the project workspace rules ("Project workspace and artifacts"), self-contained because a web
  release without them may be paired with this one. The layer shares the project's repository and workspace: never
  render a Git repository, a workspace directory or anything outside `ios/` and `.copier-answers.ios.yml`. The rules
  hold in both layouts, name no generator CLI and no personal directory; a test enforces this. The authoritative
  standard is maintained in the developer-platform repository (`docs/workspace-standard.md`).
- Scripts keep Xcode, Swift Package Manager, simulator, signing and Keychain conventions; build products stay in the
  ignored `ios/.derived-data/`. Log locations are configurable (`PROJECT_ARTIFACTS_DIR` for the end-to-end scenario).

## Destructive commands

Never run recursive or forced removal by hand (`rm -r`, `rm -rf`), `find ... -delete`, `git clean`,
`git reset --hard`, forced pushes or recursive `chmod`/`chown`; a test fails if any appear here. Never hide a
state-changing command's errors.
