# 🗺️ Global Roadmap: Django Pro Template
**Last Audit Sprint**: #004
**Last Audit Date**: 2026-12-30

---

Backlog derived from `docs/audits/AUDIT_001_BACKEND.md`. Items added later name their own evidence. Every item traces to a verified finding — nothing here is speculative.

## ✅ Closed in Sprint #001

| # | Item |
| :--- | :--- |
| F-001 | Application loggers reach a handler (`apps`, `config`, `utils` prefixes registered) |
| F-002 | Optional boolean keys fall back to their default when interpolated empty |
| F-003 | `.env` loads for every entrypoint, not only `manage.py` |
| F-004 | `/health/` endpoint probing database and cache independently |
| F-005 | Explicit `CACHES` block with optional Redis |
| F-006 | `.gitignore` covers the log directory the application actually creates |
| F-007 | Workflows declare `permissions: contents: read` |
| — | pytest harness, Django 6.0.7, four retroactive ADRs, reusable CI workflow |
| R-002 | The shared-cache requirement is now asserted by the installing app rather than assumed here: `django-users-app` states it under *Host requirements* in its `USERS_CONTRACT.md`, which is where a consumer looks. This template keeps its `LocMemCache` default deliberately |
| I-001 | `AXES_USERNAME_FORM_FIELD` pinned to `'username'`. Raised by the integration run: install a user model keyed on email and axes 8 records every `/admin/login/` failure as `username=None`, degrading lockout from per-account to per-IP while `AXES_RESET_ON_SUCCESS` stops matching — silently, with nothing raised. Root cause is an axes default that changed between 6.5.1 (literal `"username"`) and 8.3.1 (derived from `USERNAME_FIELD`), both read from the installed packages. Guarded by `AxesLockoutTest.test_username_form_field_is_pinned_rather_than_derived`, checked to fail without the pin |

## ✅ Closed in Sprint #003

| # | Item |
| :--- | :--- |
| F-008 | `dependabot.yml` groups minor and patch updates per ecosystem, with a limit of five open pull requests |
| R-001 | `docs/guides/CORE_DEPLOYMENT_GUIDE.md` documents the `/health/` probe and the cache backend |
| R-005 | `apps.core` has a `migrations/` package, so `makemigrations --check` covers it. `LocalAppsHaveMigrationsTest` fails for any installed app under `backend/apps/` that lacks one |

## ✅ Closed in Sprint #004

| # | Item |
| :--- | :--- |
| R-006 | `requirements.txt` includes the `redis` package. `RedisClientInstalledTest` fails without it |
| R-007 | `docker-compose.yml` and `docker-entrypoint.sh` name `docs/guides/CORE_DEPLOYMENT_GUIDE.md` |

## Open

| # | Item | Severity |
| :--- | :--- | :--- |
| R-003 | C4 Level 3 stays advisory while `backend/apps/` holds a single container. It becomes required as soon as a second app is installed. | Informational |
| R-004 | sqlparse 0.6.1 is the final release of that package: its maintainer announced that no further versions, security fixes included, are planned. Django requires sqlparse, so a replacement depends on Django. Check each Django release for a change to this dependency. Checked on 2026-12-30: Django 6.1.4 requires `sqlparse>=0.5.0`. | Medium |
| R-008 | The image and CI stay on Python 3.13. On 3.14 the error responses that gunicorn writes itself are malformed: their headers end with `\r\n\n`, because `textwrap.dedent` changed, and Node rejects them. gunicorn 27.0.1 has no fix. Before accepting a Dependabot update of the image, call `gunicorn.util.write_error` on the new Python version and check that the headers end with `\r\n\r\n`; CI does not check it. | Medium |
| R-009 | Django 6.1 deprecates the `EMAIL_*` settings in favor of `MAILERS`. They work until the release that removes them: the warning asks to migrate before Django 2028, and Python hides it unless it runs with `-W default`. The change affects the configuration of every derived project. | Medium |
| R-010 | `LOGGING` in `settings.py` uses `pythonjsonlogger.jsonlogger`, which python-json-logger deprecates in favor of `pythonjsonlogger.json`. It works, and Python hides the warning unless it runs with `-W default`. | Low |

## Deferred by design

- `models.py` and `admin.py` in `apps.core` remain stubs. This is a template; the first domain app is the consumer's decision, not a gap.
- No `AUTH_USER_MODEL` is set. Swapping in a custom user model is a decision each fork makes for itself.

---
*Updated at every Sprint Closeout (RA-05).*
