# des3d — DynEarthSol user documentation site

Docusaurus site for [GeoFLAC/DynEarthSol](https://github.com/GeoFLAC/DynEarthSol) (DES3D), published at https://geoflac.github.io/DynEarthSol/. Its homepage (`src/pages/index.tsx`) is also the DynEarthSol project landing page.

## Deployment

`.github/workflows/deploy.yml` builds the site on every push to `main` and then:

- pushes `build/` to the `gh-pages` branch of GeoFLAC/DynEarthSol, which GitHub Pages serves at `/DynEarthSol/` (a Pages site is always served under its own repository's name). It authenticates with the write deploy key whose private half is the `DYNEARTHSOL_DEPLOY_KEY` secret here;
- deploys a redirect-only site, made by `scripts/make_redirect_site.py`, to this repository's own Pages, so every old `https://geoflac.github.io/des3d/...` URL forwards to the same path under `/DynEarthSol/`. `downloads/` and `tutorial/` are copied there verbatim so direct file links keep working.

Never edit DynEarthSol's `gh-pages` branch by hand: each deploy replaces its contents.

## Recurring task: sync docs with upstream DynEarthSol PRs

When asked to catch up the docs with recent DynEarthSol changes ("what's new", "sync the docs", "catch up with recent PRs"), run this procedure without being walked through it step by step:

1. **Find the last sync point.** Check the maintainer sync comment in `docusaurus.config.ts` for the baseline and separately covered PRs, and/or `git log --oneline -- docs/`. If you're here because an automated triage issue (see below) already named a specific PR, skip straight to step 4 with that PR number instead of re-scanning.
2. **List what's merged since then:**
   ```
   gh pr list --repo GeoFLAC/DynEarthSol --state merged --limit 100 \
     --json number,title,mergedAt --jq '.[] | select(.mergedAt > "<last-sync-date>") | "\(.mergedAt[:10])  #\(.number)  \(.title)"' | sort
   ```
3. **Drop CI/workflow-only PRs** (titles like `ci:`, GitHub Actions/token/workflow refactors) — no doc surface.
4. **For each remaining PR**, `gh pr view <N> --repo GeoFLAC/DynEarthSol --json title,body,files` and judge whether it's user-facing (new parameter, build flag, output format, breaking change) vs. an invisible internal fix. Only document the former.
5. **Map user-facing changes to the right page.** The manual has seven sections (Getting started, Tutorials, User guide, Theory, Benchmarks, Reference, Developer guide); see "Section layout" below.
   - build options / dependencies → `docs/getting-started/installation.md`
   - basic running and progress output → `docs/getting-started/run.md`
   - checkpointing / restart behavior → `docs/user-guide/running/restart.md`
   - provenance, run-time warnings, exit codes → `docs/user-guide/running/diagnostics.md`
   - output / visualization format → `docs/getting-started/visualize.md`
   - point monitors → `docs/user-guide/running/point-monitors.md`
   - geometry, meshes, initial and boundary conditions, weak zones → `docs/user-guide/model-setup/`
   - PT solver controls → `docs/user-guide/numerical-controls/solver.md`; MMG options → `docs/user-guide/numerical-controls/mmg.md`
   - meshing/remeshing theory → `docs/theory/remeshing.md`; solution-scheme theory → `docs/theory/solution-scheme/`; RSF → `docs/theory/rsf/index.md`
   - worked scientific examples → `docs/tutorial/` (`fundamentals/`, `tectonics/`, `tectonics/rsf/`, `advanced/`)
   - comparisons with analytical, theoretical or independent solutions → `docs/benchmarks/`, grouped by field (`geodynamics/`, `faults-friction/`, `mechanics/`, `heat/`, ...); list each one in `docs/benchmarks/index.md`
   - new or renamed parameters also belong in the parameter tables of the relevant User guide or Theory page; `docs/reference/configuration.md` lists the sections and where each feature is documented.
   - any change to DynEarthSol's options (`input.cxx`): rebuild both executables at that revision and regenerate `docs/reference/parameters.md` with `scripts/generate_parameter_reference.py --exe2d … --exe3d … --source <rev>`. Never edit that page by hand; `--check` reports a stale page.
   Keep the top-level structure. Preserve published URLs when reorganizing pages: every moved page keeps its old URL through `slug:`, and a renamed category page needs a redirect in the `@docusaurus/plugin-client-redirects` entry of `docusaurus.config.ts`.
6. **Use the DynEarthSol README as source of truth** for build/dependency wording — it's usually updated in the same PR:
   ```
   gh api repos/GeoFLAC/DynEarthSol/contents/README.md --jq '.content' | base64 -d
   ```
   Condense its language into the docs rather than re-deriving it from source.
7. **Update the maintainer sync comment** in `docusaurus.config.ts`. Keep PR numbers, merge dates and sync history out of the published manual. Record source versions needed to reproduce tutorial figures in the downloadable bundle's README.
8. **Verify before committing:** `yarn build`, then grep the generated HTML under `build/` for the new content to confirm it rendered (not just that the build didn't crash). Clean up `build/` and `.docusaurus/` afterward — they're not committed.
9. **Commit** with a message naming which upstream PR numbers were covered. Ask before pushing.

### Node version note

Docusaurus 3.x requires Node ≥20. If the system Node is older (check `node --version`), fetch a portable Node 20 binary into the scratchpad directory rather than touching the system install:
```
curl -fsSL https://nodejs.org/dist/v20.18.1/node-v20.18.1-linux-x64.tar.xz -o node20.tar.xz
tar -xJf node20.tar.xz -C node20 --strip-components=1
export PATH="$(pwd)/node20/bin:$PATH"
```
`yarn --ignore-engines install` bypasses the `package.json` engines check for install, but the Docusaurus CLI itself hard-checks the Node version at build time regardless — the actual binary must be ≥20.

## Section layout

| Section | Folder | Contents |
| --- | --- | --- |
| Getting started | `docs/getting-started/` | overview (`/intro`), quickstart, installation, running, visualizing, troubleshooting |
| Tutorials | `docs/tutorial/` | reproducible worked examples that build a model for a geoscience problem, grouped by topic |
| User guide | `docs/user-guide/` | one feature per page: `model-setup/`, `numerical-controls/`, `running/` |
| Theory | `docs/theory/` | formulation and numerical methods |
| Benchmarks | `docs/benchmarks/` | DES compared with analytical, theoretical or independent solutions, grouped by field; overview in `index.md` |
| Reference | `docs/reference/` | configuration file and look-up material |
| Developer guide | `docs/developer/` | source layout, testing, adding parameters, contributing, maintaining this manual |

The build fails on broken links, anchors, Markdown links and images
(`onBrokenLinks: 'throw'`). Link to other docs by relative file path
(`../user-guide/running/restart.md`), not by URL, so the check can follow
them.

## Versioned docs

This site uses Docusaurus's built-in versioned-docs feature (`versions.json`,
`versioned_docs/`, `versioned_sidebars/`, plus the `docsVersionDropdown`
navbar item). There's no magic propagation between them: each version is a
plain, independent copy of files, nothing is derived from `docs/` at build
time except the unversioned "Latest" version itself.

- **`docs/` and `sidebars.ts`** are the unversioned source, rendered as
  "Latest" at the default route (`lastVersion: 'current'`, `path: ''` in
  `docusaurus.config.ts`). The recurring sync procedure above targets these,
  as always, since it documents DynEarthSol's current/upcoming state.
- **`versioned_docs/version-X.Y.Z/` and
  `versioned_sidebars/version-X.Y.Z-sidebars.json`** are frozen copies for an
  already-tagged release. Edit them directly, independently of `docs/`.
- **A brand-new page or section for a feature that didn't exist at an older
  version's tag** should *not* be added to that version's `versioned_docs/`
  copy. Its absence there is correct, not a gap to fill. Most sync work only
  touches `docs/` for exactly this reason.
- **Judgment call: check the upstream PR's merge date against the nearest
  already-cut version's tag date.** If a PR merged *before* that tag but
  wasn't documented in `docs/` until *after* it (this happens: doc-sync
  lags behind code), the content describes real behavior of that tagged
  release and belongs in its `versioned_docs/` copy too, not just Latest.
  Also backport a pure correction (fixing something that was simply wrong,
  not a behavior change) to every version it's wrong in.
- **When DynEarthSol actually tags a new release**, once `docs/` is caught
  up to that release's state via the normal sync procedure, freeze it:
  ```
  yarn docusaurus docs:version vX.Y.Z
  ```
  This snapshots the current `docs/` + `sidebars.ts` into a new
  `versioned_docs/version-vX.Y.Z/` and `versioned_sidebars/`, and registers
  it in `versions.json`. Do this going forward for each real tagged release;
  it's a one-command snapshot, not the retroactive reconstruction v2.0.0 and
  v2.0.2 needed (those predated this versioning setup, so their snapshots
  were manually extracted from the des3d commit closest to each tag's date).
- Verify with `yarn build` as usual, and grep the generated HTML under each
  version's route (e.g. `build/docs/vX.Y.Z/...`) for the new content, same as
  the existing step 8, applied once per affected version.

## Doc scope discipline

Only document changes with a visible parameter, flag, workflow, or breaking-change surface. Skip internal-only correctness/perf fixes, refactors, and CI changes that don't change what a user of the engine sees or configures.

## Writing style

Occasional em-dashes in prose are fine, used sparingly for a genuine parenthetical break. Don't default to one in every other sentence, and prefer ordinary punctuation (commas, colons, semicolons, parentheses) when it reads just as naturally, but there's no need to hunt down and eliminate every em-dash as a matter of policy.

## Automated notification pipeline

Merges to DynEarthSol no longer require manually running the `gh pr list` scan above to notice them — a cross-repo GitHub Actions pipeline does it automatically:

1. **`GeoFLAC/DynEarthSol/.github/workflows/notify-des3d.yml`** (a different repo, not checked out here) fires on every PR merged to `master`/`main`. It mints a token from the org's `notify-des-inputgen` GitHub App (scoped via `repositories: des3d`; this app's installation was extended to include `des3d` alongside its original `des-inputgen` target) and sends a `repository_dispatch` event (`dynearthsol-pr-merged`) carrying the PR number.
2. **`.github/workflows/dynearthsol-pr-notify.yml`** (in this repo) receives it, fetches the PR's changed files from the DynEarthSol API, and skips it if every changed file is under `.github/` (CI-only, no doc surface) — note this checks files, not the title, so a `ci:`-titled PR that also touches non-workflow files (e.g. `docker/Dockerfile.cuda`) still gets flagged. Otherwise it opens a GitHub issue here titled `Review DynEarthSol #<N> for doc updates: <title>`.
3. When one of those issues shows up, that's the trigger to run the sync procedure above for that specific PR — start at step 4 with the PR number the issue already gives you.
4. Both workflows can also be run manually via `workflow_dispatch` (`gh workflow run <file> --repo <owner/repo> -f number=<N>` / `-f pr_number=<N>`) for testing. **Gotcha:** `workflow_dispatch` can't be fired on a workflow that exists only on a non-default branch — GitHub only indexes dispatchable workflows from the default branch, so a newly-added or newly-edited workflow must be merged before it can be triggered this way, even with `--ref <branch>` pointing at where the code actually lives.

## Dependency security updates

Dependabot alerts on this repo are handled by a mix of GitHub-native automation and manual fixes — see `.github/workflows/README.md` for the full picture. In short: Dependabot security updates + repo auto-merge + a branch protection rule requiring the `Test deployment` check are enabled, and `dependabot-auto-merge.yml` auto-merges patch/minor Dependabot PRs once that check passes. This covers most alerts with no intervention needed.

What it *won't* catch: alerts on deep transitive dependencies where different consumers in the tree genuinely need different major versions of the same package (a semver-invisible runtime conflict, not something Dependabot can resolve with a single-version bump). The `js-yaml`/`gray-matter` case is the concrete example — `gray-matter` calls the since-removed `yaml.safeLoad`, so it needs to stay on js-yaml 3.x while everything else uses 4.x. Fixing these requires scoped `resolutions` entries in `package.json` using anchored paths (e.g. `"@docusaurus/core/**/gray-matter/js-yaml": "3.15.1"`), not a single bare `"js-yaml"` override — a bare override collapses both tracks onto one version and silently breaks whichever side needed the other major version. If you add a bare resolution key for a package that also has an anchored one, the bare key seems to win over the more specific one in practice (contrary to what Yarn's docs imply about specificity) — don't mix the two for the same package. Alerts with no upstream fix at all (check via `npm view <pkg> versions` / the GHSA advisory's `first_patched_version`) are left open with a note; don't force a downgrade to dodge them without checking whether the vulnerable code path is even reachable here (e.g. `image-size`'s DoS parsers only run at build time against this repo's own trusted images, never untrusted input).
