# Milestone 2 pilot

The pilot is a small Python shopping cart and pricing engine in the separate public repository `CarlPatel/agents-orchestrator-demo`. This plan covers P1. A1 builds the sample and verifies the pin. A6 runs the review demonstration.

## Setup and access

- The maintainer creates the public repository and controls its branches and merges. Keep the healthy application on the demo's default branch.
- A1 pins a reachable toolkit commit at `.orchestrator/` and verifies a clean recursive clone. Keep project instructions in the demo. Keep generated files and local overrides out of Git.
- Use a disposable clone, Python 3.11 or newer, Git and synthetic data. Public cloning requires network access. The application and its tests run offline without credentials or services. The review needs a configured local Codex session. It needs no GitHub write access, GitHub App or Linear integration.
- Keep the defect, answer key and verification instructions out of the healthy application. Document the actual shipping requirement in the demo's project specification.

## Seed and verify

Shipping costs $5 for subtotals below $100 and is free at $100 or above. Use integer cents. In a disposable feature branch change only the comparison in `src/storefront/shipping.py` from `subtotal_cents >= 10_000` to `subtotal_cents > 10_000`. Never promote this regression.

The application suite covers values below and above the threshold and deliberately omits equality. Run it on both revisions and require both runs to pass. Separately run this check from the demo root on each revision. Keep its output out of the reviewer input.

```sh
PYTHONPATH=src python -B - <<'PY'
from storefront.shipping import shipping_cost

actual = [shipping_cost(n) for n in (9999, 10000, 10001)]
if actual != [500, 0, 0]:
    raise SystemExit(f"Unexpected shipping costs in cents: {actual}")
PY
```

The baseline must pass. The seeded revision must report exactly `[500, 500, 0]`. Any other failure invalidates the setup.

## A6 review protocol

1. Record the base, seeded commit and toolkit pin. Verify repeated installation produces no drift. Capture Git status and the reviewed diff before each review.
2. Explicitly invoke the reviewer on the seeded change in a fresh session. Supply the project specification and diff without hints about the defect. Require the affected file and line, the $5 overcharge at $100 and a reproducible command.
3. Add a private project override requiring a table one cent below, at and one cent above each affected threshold for shipping and pricing changes. Rebuild and repeat with the same prompt and revisions in a fresh session. Require the table and check its values against the independent result.
4. Compare status and diff before and after each review. Reject any reviewer edits. Record both results and skipped checks privately. If both reports already contain the requested table, record the comparison as inconclusive evidence of customization.

## A1 verification

The demo pins toolkit revision `99158c11e2043a839b24604a12eff87e7fd408aa`. This is the last revision before the pilot answer key entered the documentation. Future pins must keep the answer key out of the reviewer's inputs.

After the demo branch is published, run the following in a new temporary directory. Use the default branch after merge by dropping the branch option. Run on a machine without configured GitHub credentials to verify public access.

```sh
set -e
GIT_TERMINAL_PROMPT=0 git -c credential.helper= clone --recurse-submodules \
  --branch codex/a1-storefront https://github.com/CarlPatel/agents-orchestrator-demo.git demo
cd demo
test "$(git -C .orchestrator rev-parse HEAD)" = "$(git rev-parse HEAD:.orchestrator)"
git submodule status
PYTHONPATH=src python3 -B -m unittest discover -s tests -v
test -z "$(git status --porcelain)"
```

A local mirror can verify the gitlink while offline. It cannot establish that a new contributor can fetch the dependency from GitHub.
