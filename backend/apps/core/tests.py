# backend/apps/core/tests.py

"""Configuration and Sanity Tests for the Core App.

This file contains tests to verify that the project's foundational
configuration is correct and robust.
"""

import logging
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

from django.apps import apps
from django.contrib import admin
from django.contrib.auth.models import Group
from django.test import SimpleTestCase, TestCase, override_settings

from apps.core.checks import check_admin_forms_are_constructible
from django.contrib.auth import get_user_model
from django.conf import settings
from django.core.cache.backends.redis import RedisCache
from django.core.exceptions import ImproperlyConfigured

from config.settings import _parse_strict_bool
from utils.generate_secrets import django_secret_key

User = get_user_model()


class ConfigurationSmokeTest(TestCase):
    """A simple smoke test to ensure the project can start and tests can run."""

    def test_settings_load_correctly(self) -> None:
        """Verify that settings are loaded without raising errors."""
        self.assertTrue(expr=True)


def _required_user_fields(model: type) -> dict[str, str]:
    """Build the identifying fields the active user model requires.

    Derived from `USERNAME_FIELD` and `REQUIRED_FIELDS` so the caller works
    against any `AUTH_USER_MODEL`, not just Django's default.

    Args:
        model (type): The active user model.

    Returns:
        dict[str, str]: Field name to a plausible value, suitable for
            `create_user()`.
    """
    samples = {
        'email': 'testuser@example.test',
        'username': 'testuser',
    }
    names = [model.USERNAME_FIELD, *getattr(model, 'REQUIRED_FIELDS', [])]
    return {name: samples.get(name, f'test-{name}') for name in names}


class DatabaseConnectionTest(TestCase):
    """Verifies the database configuration and active user model interaction."""

    def test_database_connection_and_user_model(self) -> None:
        """Verify database connectivity and the active user model integration.

        `AUTH_USER_MODEL` is intentionally left unset in this base template
        (see `settings.py` Section 8.1) — swapping in a custom user model is
        a decision each fork makes for itself, not something imposed here.

        The required fields are derived from the active model's own
        `USERNAME_FIELD` and `REQUIRED_FIELDS` rather than hardcoded.
        `get_user_model()` alone is not enough: it resolves the class, but a
        custom model's `create_user()` signature differs, and an earlier
        version of this test called it with Django's default arguments — so it
        claimed to be model-agnostic while breaking on the first fork that
        installed one.
        """
        try:
            field_values = _required_user_fields(User)
            user = User.objects.create_user(
                password='TestPassword123!', **field_values
            )
            self.assertIsNotNone(user)
        except Exception as e:  # noqa: BLE001
            self.fail(
                'User creation failed, indicating a problem with the DB '
                f'connection or the active user model setup. Original error: {e}'
            )


class SecurityHeadersRegressionTest(TestCase):
    """Regression guard for the security headers Django sets by default.

    `X-Frame-Options` and `X-Content-Type-Options` are Django's own global
    defaults (`django/conf/global_settings.py`), active in every environment
    regardless of this project's `if not DEBUG:` production-hardening block
    (`settings.py` Section 3) — so this test cannot meaningfully verify that
    block. The real verification of the production-only settings (SSL
    redirect, HSTS, CSP, secure cookies) runs in CI via
    `manage.py check --deploy` under a simulated `DEBUG=false` environment,
    which is the only way to honestly exercise settings computed once at
    module import time.
    """

    def test_default_security_headers_are_present(self) -> None:
        """Ensure Django's baseline security headers stay present."""
        response = self.client.get('/admin/login/', follow=True)

        self.assertIn('X-Frame-Options', response.headers)
        self.assertEqual(response.headers['X-Frame-Options'], 'DENY')

        self.assertIn('X-Content-Type-Options', response.headers)
        self.assertEqual(response.headers['X-Content-Type-Options'], 'nosniff')


class ParseStrictBoolTest(TestCase):
    """Covers `_parse_strict_bool`, the guard behind the DEBUG boolean fix.

    `envtoml`/`toml` only cast a string to a TOML boolean when it is exactly
    `true`/`false` in lowercase; any other casing silently falls back to a
    non-empty (truthy) string. This helper is what stands between that
    footgun and `DEBUG`/`EMAIL_USE_TLS`/every other strict-boolean setting.
    """

    def test_accepts_true_case_insensitive(self) -> None:
        """Any casing of "true" parses to Python True."""
        for value in ('true', 'True', 'TRUE', 'tRuE'):
            with self.subTest(value=value):
                self.assertTrue(_parse_strict_bool(value, 'TEST_KEY'))

    def test_accepts_false_case_insensitive(self) -> None:
        """Any casing of "false" parses to Python False.

        This is the exact case that caused the original bug: envtoml turning
        a config value of "False" into a truthy Python string.
        """
        for value in ('false', 'False', 'FALSE', 'fAlSe'):
            with self.subTest(value=value):
                self.assertFalse(_parse_strict_bool(value, 'TEST_KEY'))

    def test_passes_through_an_already_resolved_bool(self) -> None:
        """A value envtoml already resolved to a real bool is returned as-is."""
        self.assertTrue(_parse_strict_bool(True, 'TEST_KEY'))  # noqa: FBT003
        self.assertFalse(_parse_strict_bool(False, 'TEST_KEY'))  # noqa: FBT003

    def test_rejects_unrecognized_values(self) -> None:
        """An unrecognized value fails loudly instead of guessing a default."""
        for value in ('nope', 'yes', '1', '', None):
            with self.subTest(value=value), self.assertRaises(ImproperlyConfigured):
                _parse_strict_bool(value, 'TEST_KEY')


class CrossOriginAuthConfigTest(TestCase):
    """Verifies the settings a decoupled frontend needs to authenticate.

    Session-based cross-origin authentication needs both of these — CORS
    alone does not imply either.
    """

    def test_csrf_trusted_origins_mirrors_cors_allowed_origins(self) -> None:
        """CSRF_TRUSTED_ORIGINS must match CORS_ALLOWED_ORIGINS.

        Otherwise a session-authenticated POST from an allowed frontend
        origin is rejected with a 403 regardless of CORS.
        """
        self.assertEqual(settings.CSRF_TRUSTED_ORIGINS, settings.CORS_ALLOWED_ORIGINS)

    def test_cors_allow_credentials_is_enabled(self) -> None:
        """CORS_ALLOW_CREDENTIALS must be enabled.

        Without it, the browser never sends/accepts the session cookie
        cross-origin in the first place, even with CSRF_TRUSTED_ORIGINS set.
        """
        self.assertTrue(settings.CORS_ALLOW_CREDENTIALS)


class AxesLockoutTest(TestCase):
    """Functional test of the django-axes brute-force protection.

    Exercises the real login flow rather than just asserting a setting's
    value, so it would have caught AXES_LOCKOUT_PARAMETERS/
    AXES_RESET_ON_SUCCESS mistakes.
    """

    def test_admin_login_locks_out_after_failure_limit(self) -> None:
        """The (username, IP) pair locks out after AXES_FAILURE_LIMIT fails.

        The response becomes 429 instead of re-rendering the login form.
        """
        login_url = '/admin/login/'
        bad_credentials = {'username': 'nonexistent-user', 'password': 'wrong-password'}

        for attempt in range(settings.AXES_FAILURE_LIMIT - 1):
            response = self.client.post(login_url, bad_credentials)
            with self.subTest(attempt=attempt):
                self.assertEqual(response.status_code, 200)

        # The attempt that reaches AXES_FAILURE_LIMIT, and any after it, lock out.
        for attempt in range(2):
            response = self.client.post(login_url, bad_credentials)
            with self.subTest(post_limit_attempt=attempt):
                self.assertEqual(response.status_code, 429)

    def test_lockout_resets_after_successful_login(self) -> None:
        """AXES_RESET_ON_SUCCESS clears the failure count on a good login.

        Otherwise the count would linger for that (username, IP) pair.
        """
        # Derived from the active model, so this holds for any AUTH_USER_MODEL.
        field_values = _required_user_fields(User)
        login_id = field_values[User.USERNAME_FIELD]
        User.objects.create_user(
            password='CorrectPassword123!', is_staff=True, **field_values
        )
        bad_credentials = {'username': login_id, 'password': 'wrong-password'}

        # A few failures, well under the limit.
        for _ in range(settings.AXES_FAILURE_LIMIT - 2):
            self.client.post('/admin/login/', bad_credentials)

        good_response = self.client.post(
            '/admin/login/',
            {'username': login_id, 'password': 'CorrectPassword123!'},
        )
        self.assertNotEqual(good_response.status_code, 429)

        # Fresh failures after the successful login should not inherit the
        # earlier count — none of these alone should trip the lockout.
        for _ in range(settings.AXES_FAILURE_LIMIT - 1):
            response = self.client.post('/admin/login/', bad_credentials)
            self.assertNotEqual(response.status_code, 429)

    def test_username_form_field_is_pinned_rather_than_derived(self) -> None:
        """AXES_USERNAME_FORM_FIELD must be the literal login form field name.

        Left unset, django-axes derives it lazily from
        `get_user_model().USERNAME_FIELD`. Django's own `AuthenticationForm` —
        behind /admin/login/ and `LoginView` — names its field `username`
        whatever the model says, so a custom user model keyed on email makes
        axes look up a key the credentials never carry. Every failed attempt is
        then recorded with `username=None`: lockout degrades from per-account to
        per-IP and AXES_RESET_ON_SUCCESS stops matching, with nothing raised.

        The lazy default proxies both `==` and `isinstance`, so only its
        concrete type tells it apart from a pinned value.
        """
        self.assertEqual(settings.AXES_USERNAME_FORM_FIELD, 'username')
        self.assertIs(
            type(settings.AXES_USERNAME_FORM_FIELD),
            str,
            'AXES_USERNAME_FORM_FIELD is tracking USERNAME_FIELD instead of '
            'being pinned — see the comment beside it in config/settings.py.',
        )


class SecurityMiddlewareHeaderRegressionTest(TestCase):
    """Regression guard for two previously-silent settings-format bugs.

    django-csp's 4.0 config migration and PERMISSIONS_POLICY (vs the made-up
    SECURE_PERMISSIONS_POLICY) both failed silently — Django ignores setting
    keys it doesn't recognize, and the old CSP format only broke at process
    boot with DEBUG=false, which unit tests don't normally exercise.
    `override_settings` here tests the middleware/setting integration
    directly, independent of the `if not DEBUG:` branch in settings.py
    (which CI's `deploy-check` job verifies separately by actually booting
    with DEBUG=false).
    """

    @override_settings(
        CONTENT_SECURITY_POLICY={'DIRECTIVES': {'default-src': ["'self'"]}}
    )
    def test_csp_middleware_sends_the_configured_header(self) -> None:
        """Would have caught the django-csp 3.x/4.x format mismatch."""
        response = self.client.get('/admin/login/')
        self.assertIn('Content-Security-Policy', response.headers)
        self.assertEqual(
            response.headers['Content-Security-Policy'], "default-src 'self'"
        )

    @override_settings(PERMISSIONS_POLICY={'geolocation': []})
    def test_permissions_policy_middleware_sends_the_configured_header(self) -> None:
        """Would have caught the SECURE_PERMISSIONS_POLICY dead-config bug.

        That setting name was never read by any installed package.
        """
        response = self.client.get('/admin/login/')
        self.assertIn('Permissions-Policy', response.headers)
        self.assertEqual(response.headers['Permissions-Policy'], 'geolocation=()')


class HealthCheckTest(TestCase):
    """The readiness probe must report per-dependency state, not just 200/500."""

    def test_reports_healthy_when_dependencies_are_reachable(self) -> None:
        """Verify a fully reachable stack yields 200 and a HEALTHY verdict."""
        response = self.client.get('/health/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {'database': 'OK', 'cache': 'OK', 'system': 'HEALTHY'},
        )

    def test_reports_degraded_when_cache_round_trip_fails(self) -> None:
        """Verify an unreachable cache degrades the verdict and returns 503.

        Only the view's own reference is replaced: patching the shared cache
        would also break unrelated machinery that reads the same object.
        """

        class _DeadCache:
            """Cache double whose round-trip always fails."""

            def set(self, *args: object, **kwargs: object) -> None:  # noqa: ARG002
                """Raise as an unreachable backend would."""
                msg = 'cache backend unreachable'
                raise ConnectionError(msg)

            def get(self, *args: object, **kwargs: object) -> None:  # noqa: ARG002
                """Return nothing, as a missing entry would."""
                return None

        with patch('apps.core.views.cache', _DeadCache()):
            response = self.client.get('/health/')

        self.assertEqual(response.status_code, 503)
        body = response.json()
        self.assertEqual(body['cache'], 'DOWN')
        self.assertEqual(body['database'], 'OK')
        self.assertEqual(body['system'], 'DEGRADED')

    def test_rejects_non_get(self) -> None:
        """Verify the probe is read-only."""
        self.assertEqual(self.client.post('/health/').status_code, 405)


class ApplicationLoggingTest(TestCase):
    """Application loggers must reach a handler.

    LOGGING previously declared only 'django' and 'project', while every module
    calls getLogger(__name__) — yielding 'apps.*', 'config.*' and 'utils.*'.
    Those records matched no logger and were discarded in silence.
    """

    def _resolved_handlers(self, name: str) -> list[logging.Handler]:
        """Walk the logger hierarchy the way logging dispatches a record.

        Args:
            name (str): Dotted logger name.

        Returns:
            list[logging.Handler]: Every handler the record would reach.
        """
        handlers: list[logging.Handler] = []
        current: logging.Logger | None = logging.getLogger(name)
        while current:
            handlers.extend(current.handlers)
            current = current.parent if current.propagate else None
        return handlers

    def test_application_loggers_reach_a_handler(self) -> None:
        """Verify no application logger resolves to an empty handler list."""
        for name in ('apps.core.views', 'apps.core.validators', 'config.settings'):
            with self.subTest(logger=name):
                self.assertTrue(
                    self._resolved_handlers(name),
                    f'{name!r} resolves to no handler; its records are discarded',
                )


class AdminIntegrityCheckTest(TestCase):
    """core.E001 must catch a field declared on the wrong model.

    Django's own checks do not validate inline `fields`, so this class of
    defect reaches production as a 500 on the change page.
    """

    def test_registered_admins_build_cleanly(self) -> None:
        """Verify every registered admin form and inline formset constructs."""
        self.assertEqual(check_admin_forms_are_constructible(), [])

    def test_detects_a_field_that_does_not_exist(self) -> None:
        """Verify a field naming no model attribute produces core.E001."""

        class BrokenGroupAdmin(admin.ModelAdmin):
            """Admin declaring a field the model does not have."""

            fields = ('name', 'field_that_does_not_exist')

        original = admin.site._registry[Group]  # noqa: SLF001
        admin.site._registry[Group] = BrokenGroupAdmin(Group, admin.site)  # noqa: SLF001
        try:
            messages = check_admin_forms_are_constructible()
        finally:
            admin.site._registry[Group] = original  # noqa: SLF001

        self.assertTrue(any(m.id == 'core.E001' for m in messages))


class LocalAppsHaveMigrationsTest(SimpleTestCase):
    """Every app under `backend/apps/` must own a migrations package.

    `makemigrations --check` skips an app without one and exits 0, so a new
    model would reach a deploy with no migration and no failing check. A
    `migrations/` directory without `__init__.py` is skipped the same way.
    """

    def test_every_local_app_has_a_migrations_package(self) -> None:
        """Verify no installed local app lacks its migrations package."""
        local_root = Path(__file__).resolve().parents[1]
        local_apps = [
            app
            for app in apps.get_app_configs()
            if Path(app.path).resolve().is_relative_to(local_root)
        ]
        missing = [
            app.name
            for app in local_apps
            if not (Path(app.path) / 'migrations' / '__init__.py').is_file()
        ]

        self.assertTrue(local_apps, 'no installed app found under backend/apps/')
        self.assertEqual(missing, [])


class RedisClientInstalledTest(SimpleTestCase):
    """`REDIS_URL` selects `RedisCache`, which needs the `redis` package."""

    def test_redis_client_can_be_created(self) -> None:
        """Django imports `redis` when it creates the client, not at startup.

        Creating the client opens no connection, so no server is needed.
        """
        cache = RedisCache('redis://localhost:6379/0', {})
        self.assertIsNotNone(cache._cache)


class SecretKeyLoadingTest(SimpleTestCase):
    """`DJANGO_SECRET_KEY` loads as the process receives it, or the boot stops.

    Each case imports the settings in a child process, because the key is read
    once, at import time.
    """

    ALTERED = 'did not load exactly as written'

    def _boot(
        self,
        secret_key: str,
        *,
        entry: str = 'DJANGO_SECRET_KEY = "$DJANGO_SECRET_KEY"',
        table: str = 'django_settings',
        env: dict[str, str] | None = None,
        env_file: str | None = None,
    ) -> subprocess.CompletedProcess[str]:
        """Import the settings in a child process with the given key.

        Args:
            secret_key (str): The key that `SECRET_KEY` must equal.
            entry (str): Line that declares the key in `config.toml`.
            table (str): Name given to the `[django_settings]` table.
            env (dict[str, str] | None): Variables to set. Defaults to
                `DJANGO_SECRET_KEY` holding `secret_key`.
            env_file (str | None): Content of the `.env` file, if any.

        Returns:
            subprocess.CompletedProcess[str]: The finished child process, which
                fails unless `SECRET_KEY` equals `secret_key`.
        """
        code = (
            'import os; from config import settings; '
            'assert settings.SECRET_KEY == os.environ["EXPECTED_KEY"]'
        )
        config = (settings.BASE_DIR / 'config.toml').read_text(encoding='utf-8')
        config = re.sub(r'(?m)^DJANGO_SECRET_KEY = .*$', lambda _: entry, config)
        config = config.replace('[django_settings]', f'[{table}]')
        inherited = {k: v for k, v in os.environ.items() if k != 'DJANGO_SECRET_KEY'}
        variables = {'DJANGO_SECRET_KEY': secret_key} if env is None else env
        with tempfile.TemporaryDirectory() as base_dir:
            (Path(base_dir) / 'config.toml').write_text(config, encoding='utf-8')
            if env_file is not None:
                (Path(base_dir) / '.env').write_text(env_file, encoding='utf-8')
            return subprocess.run(
                [sys.executable, '-c', code],
                cwd=Path(__file__).resolve().parents[2],
                env={
                    **inherited,
                    **variables,
                    'BASE_DIR': base_dir,
                    'EXPECTED_KEY': secret_key,
                },
                capture_output=True,
                text=True,
                check=False,
            )

    def _assert_refused(
        self, result: subprocess.CompletedProcess[str], reason: str, hidden: str
    ) -> None:
        """Assert the boot stopped for `reason` without printing the key.

        Args:
            result (subprocess.CompletedProcess[str]): The finished process.
            reason (str): Text the error must contain.
            hidden (str): Part of the key that must not be printed.
        """
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('ImproperlyConfigured', result.stderr)
        self.assertIn(reason, result.stderr)
        self.assertNotIn(hidden, result.stderr)

    def test_rejects_an_environment_key_that_loads_altered(self) -> None:
        """A key that changes type or loses characters must stop the boot."""
        tail = 'x' * 48
        for secret_key in (
            f'7#{tail}', f'0#{tail}', f'1.5#{tail}', f'true#{tail}',
            f'[]#{tail}', f'"{tail}"', f"'{tail}'#y",
        ):
            with self.subTest(secret_key=secret_key):
                self._assert_refused(self._boot(secret_key), self.ALTERED, tail)

    def test_rejects_a_literal_key_that_loads_altered(self) -> None:
        """A literal that is substituted, or is not text, must stop the boot."""
        tail = 'x' * 48
        number = '7' * 48
        for literal, hidden in (
            (f'"{tail}$ABC"', tail), (f'"{tail}$$y"', tail), (number, number),
        ):
            with self.subTest(literal=literal):
                result = self._boot(tail, entry=f'DJANGO_SECRET_KEY = {literal}')
                self._assert_refused(result, self.ALTERED, hidden)

    def test_rejects_an_empty_or_undeclared_key(self) -> None:
        """No value, no entry and no table must all say the key is missing."""
        for case, options in {
            'empty': {'env': {'DJANGO_SECRET_KEY': ''}},
            'unset': {'env': {}},
            'no entry': {'entry': ''},
            'no table': {'table': 'other'},
        }.items():
            with self.subTest(case=case):
                result = self._boot('k' * 48, **options)
                self._assert_refused(result, 'missing or empty', 'k' * 48)

    def test_minimum_length_is_32_characters(self) -> None:
        """31 characters stop the boot and 32 do not."""
        self._assert_refused(
            self._boot('k' * 31), 'shorter than 32 characters', 'k' * 31
        )
        result = self._boot('k' * 32)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_accepts_every_way_to_declare_a_key(self) -> None:
        """A literal and each reference form `envtoml` supports must load."""
        key = django_secret_key()
        for value, env in (
            (key, {}),
            ('$DJANGO_SECRET_KEY', None),
            ('${DJANGO_SECRET_KEY}', None),
            ('${DJANGO_SECRET_KEY:-unused}', None),
            (f'${{DJANGO_SECRET_KEY:-{key}}}', {}),
            (f'${{DJANGO_SECRET_KEY:-{key}}}', {'DJANGO_SECRET_KEY': ''}),
            ('$OTHER_KEY', {'OTHER_KEY': key}),
        ):
            with self.subTest(value=value):
                result = self._boot(
                    key, entry=f'DJANGO_SECRET_KEY = "{value}"', env=env
                )
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_env_file_removes_only_a_matching_pair_of_quotes(self) -> None:
        """Quotes delimit a value in `.env` only when they enclose it."""
        body = 'x' * 48
        for written, expected in (
            (body, body), (f'"{body}"', body), (f"'{body}'", body),
            (f'"{body}', f'"{body}'), (f'{body}"', f'{body}"'),
            (f"{body}'", f"{body}'"), (f"\"{body}'", f"\"{body}'"),
        ):
            with self.subTest(written=written):
                result = self._boot(
                    expected, env={}, env_file=f'DJANGO_SECRET_KEY={written}\n'
                )
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_the_environment_wins_over_the_env_file(self) -> None:
        """A key already in the environment is not replaced by `.env`."""
        result = self._boot(
            'e' * 48, env_file=f'DJANGO_SECRET_KEY={"f" * 48}\n'
        )
        self.assertEqual(result.returncode, 0, result.stderr)


class SecretKeyGeneratorTest(SimpleTestCase):
    """The generator prints only keys the configuration layer cannot alter."""

    def test_keys_start_with_a_letter_and_hold_no_special_characters(self) -> None:
        """`#` starts a TOML comment and `$` starts an interpolation."""
        for _ in range(2000):
            self.assertRegex(django_secret_key(), r'\A[A-Za-z][A-Za-z0-9_-]{49}\Z')
