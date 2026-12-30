# 🚑 Hotfix: H-003-Backend
**File**: `docs/hotfixes/H-003-Backend.md` (RA-03 emergency naming — sanctioned exception to RA-06)
**Severity**: `HIGH`
**Detected**: 2026-12-26 · **Resolved**: 2026-12-30

---

## 1. Symptom
Some values of `DJANGO_SECRET_KEY` did not reach Django complete, and the process started anyway. In a sample of 200,000 generated keys per generator, 0.50% of the keys from Django's `get_random_secret_key` and 0.21% of the keys from `backend/utils/generate_secrets.py` were affected. The other secrets that the project generates (`POSTGRES_PASSWORD`, the Redis password, `ENCRYPTION_PEPPER`) had no affected value in samples of the same size. `MASTER_KEY` was not sampled. These rates cover a key read from the environment. A key written directly into `config.toml` could also change, more often, because `$` starts an interpolation there.

## 2. Root Cause
`backend/config/settings.py` section 2.1 rejected only an empty key. `envtoml` interprets an interpolated value before returning it, so the value can arrive as something other than the text in the environment. The generators produced characters that this layer interprets.

## 3. Fix Applied
| File | Change |
| :--- | :--- |
| `backend/config/settings.py` | `_require_secret_key` stops the boot when the key is empty, differs from what the process received in the environment, `.env` or `config.toml`, or has fewer than 32 characters. The error never prints the value. |
| `backend/config/settings.py` | The `.env` loader removes only a matching pair of outer quotes. It removed unpaired quotes too, for every variable. |
| `backend/utils/generate_secrets.py` | Keys start with a letter and hold only letters, digits, `-` and `_`. |
| `.github/workflows/ci.yml`, `.github/workflows/django-ci.yml`, `README.md`, `.env.example` | The key command uses `secrets.token_urlsafe(50)`. |

**Operator action**: a deployment that stops after upgrading had a key that loaded altered, or one shorter than 32 characters; the message says which. Generate a new key; do not restore the old one. A key that reaches the environment wrapped in quotes also stops the boot. A `.env` value with an unpaired outer quote now loads with that quote: the key or password changes without stopping the boot, so remove the quote if it is not part of the value. Sessions and signed links issued before the change stop being valid.

**Not covered**: Docker Compose substitutes `$NAME` in `.env` before the process starts, and the process cannot detect it. Replace any existing key that contains `$`; the generators no longer print that character. Also, a hand-written `POSTGRES_PASSWORD` or `EMAIL_HOST_PASSWORD` can still be altered on load. Authentication against that service then fails; no weaker credential is accepted.

Branch/commit: `hotfix/H-003` → recorded in `CHANGELOG.md` under `[Unreleased]`.

## 4. Verification
- QA Gate 1, round 1: `REJECTED` (S2). The first version checked type and length only; the comparison with the written value, the length-limit tests and the operator documentation answer it.
- QA Gate 1, round 2: `REJECTED` (S2). The `.env` loader could alter a key before the comparison, the `${NAME:-default}` form was refused, and the reference forms had no tests. All three are corrected.
- QA Gate 1, round 3: `RECORD` (`testifying`, S2). One reference form had no test; it has one now.
- `SecretKeyLoadingTest` and `SecretKeyGeneratorTest` in `backend/apps/core/tests.py` failed on the previous code and pass with the fix.
- Full suite: 29 passed. `ruff check .`: all checks passed.
- `manage.py check --deploy --fail-level WARNING` with `DEBUG=false` and a key from the new CI command: exit `0`.

## 5. Rule Amendment Check
- [ ] Is this failure class systemic (a process pattern, not a one-off)? **N/A** — one configuration value and its generators.
- [ ] Does the root cause reveal a design decision worth recording? **N/A** — it extends the fail-fast rule of [ADR-0001](../decisions/ADR-0001-strict-boolean-configuration.md) to the signing key.
- [x] Master Ledger entry added under `[Unreleased]`.
