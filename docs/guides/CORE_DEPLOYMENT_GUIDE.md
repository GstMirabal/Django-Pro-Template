# 🧭 How-to: Deploy the containerized backend
**File**: `docs/guides/CORE_DEPLOYMENT_GUIDE.md` (RA-06 Option B naming)
**Module**: CORE

---

## 1. Goal
Run the production `Dockerfile` image (locally or on a real host) instead of the day-to-day `venv`-based development flow. See `docs/architecture/CORE_BLUEPRINT.md` for why the image is shaped this way (multi-stage, non-root, whitenoise, entrypoint order).

## 2. Prerequisites
- Docker and Docker Compose installed.
- PostgreSQL 15 or later. Django 6.1 does not support PostgreSQL 14. The bundled `db` service runs 15.10.
- `.env` and `config.toml` created from their `.example` templates (see the main [README](../../README.md#3-toml-configuration)) — this guide does not repeat that setup.
- Every variable in the README's [Environment Variable Descriptions](../../README.md#11-environment-variable-descriptions) set via whatever secret-management mechanism your target actually uses — never baked into the image (`config.toml` only ever contains `$VARIABLE_NAME` placeholders, see `Dockerfile`).

## 3. Steps

1. Run everything containerized, locally:
   ```bash
   docker-compose up -d
   ```
   This starts both `db` (Postgres) and `backend` (this Django app, built from the repo's `Dockerfile`). The backend container runs `manage.py migrate` and `manage.py collectstatic` automatically on every start (see `docker-entrypoint.sh`) before starting `gunicorn`.

   This is different from the day-to-day development flow documented in the main README, which runs Django outside Docker (via `venv`) against just the `db` service (`docker-compose up -d db`) for faster iteration — that flow is unaffected and still the recommended one for active development.

2. Build the image for a registry:
   ```bash
   docker build -t <your-registry>/<your-image>:<tag> .
   docker push <your-registry>/<your-image>:<tag>
   ```

3. Before setting `DEBUG=false`: `SECURE_SSL_REDIRECT=True` and the rest of the production-hardening block (`backend/config/settings.py`, Section 3) assume a TLS-terminating reverse proxy sits in front of this container — nginx, Caddy, Traefik, or your cloud provider's load balancer. `gunicorn` itself does not terminate TLS. Without a proxy in front, plain HTTP requests get redirected to HTTPS, which nothing is listening on — the app becomes unreachable.
   - **If your proxy terminates TLS and forwards over plain HTTP internally**: set `TRUST_PROXY_SSL_HEADER="true"` in `config.toml`/`.env`, but *only* if you control that proxy and it strips/overwrites any client-supplied `X-Forwarded-Proto` header — see the warning already in `.env.example`.

4. Choose the cache backend (`CACHES` in `backend/config/settings.py`, Section 6.5; rationale in [ADR-0005](../decisions/ADR-0005-shared-cache-backend.md)):

   | `REDIS_URL` | Backend | Use it when |
   | :--- | :--- | :--- |
   | Unset | `LocMemCache`, one separate cache per process | No installed app shares state through the cache. This is the case for the template as shipped |
   | Set | `RedisCache`, shared by every worker and replica | An installed app keeps single-use tokens, rate-limit counters or step-up grants in the cache |

   The image runs three gunicorn workers, so with `LocMemCache` even a single container has three separate caches. To use Redis:
   1. If your project was created before the template included the `redis` Python package, add it to `requirements.txt` and rebuild the image. Without it, every cache call fails.
   2. Set `REDIS_URL`. With the bundled service, start it with `docker-compose --profile cache up -d`. The `backend` container reaches it at `redis://redis:6379/0`; Django running outside Docker reaches it at `redis://localhost:6379/0`.

5. Point your platform's HTTP probe at `GET /health/`. It checks the database and the cache and answers `200` or `503` (shape in the [contract](../contracts/CORE_CONTRACT.md)). The healthcheck in the `Dockerfile` and in `docker-compose.yml` only opens a TCP connection to port 8000, so `healthy` in `docker ps` does not prove that the database or the cache responds.

   With `DEBUG=false`, a probe that connects straight to the container needs two headers:

   | Header | Without it |
   | :--- | :--- |
   | `Host`, with a value listed in `ALLOWED_HOSTS` | `400`. Kubernetes sends the pod IP by default |
   | `X-Forwarded-Proto: https`, with `TRUST_PROXY_SSL_HEADER="true"` | `301` to `https://`, and nothing is checked. Kubernetes counts a `3xx` as a success |

   Kubernetes example. Replace `example.com` with one of your allowed hosts:
   ```yaml
   readinessProbe:
     httpGet:
       path: /health/
       port: 8000
       httpHeaders:
         - name: Host
           value: example.com
         - name: X-Forwarded-Proto
           value: https
   livenessProbe:
     tcpSocket:
       port: 8000
   ```
   `/health/` is the readiness probe here, not the liveness one: a database outage makes it answer `503`, and restarting the container would not fix that.

- **If deploying to a VPS / any generic Docker host**: `docker-compose up -d` (adjust `.env` for the real domain, set `DEBUG=false`, put a reverse proxy in front for TLS).
- **If deploying to Railway / Render / Fly.io**: point the platform at this repo's `Dockerfile` (all three support "deploy from Dockerfile" natively), set the required env vars via the platform's secret manager, and add a Postgres addon/service — the app reads `POSTGRES_*` the same way regardless of who's running Postgres. All three terminate TLS for you, so `TRUST_PROXY_SSL_HEADER="true"` is typically correct.
- **If deploying to Kubernetes**: build and push the image, run it as a `Deployment` with a `Service` on port 8000, use a `Secret` for the env vars, and either an `Ingress` (with your own TLS/cert-manager setup) or a cloud load balancer in front. For more than one replica, move `migrate` out of the entrypoint into a `Job`/init step run once per release (see the tech-debt note below).

## 4. Verify it worked
```bash
docker ps   # backend and db both show a "healthy" status
curl -I -H "Host: <allowed-host>" -H "X-Forwarded-Proto: https" http://localhost:8000/admin/login/
```
Expected output: `200 OK` from the `curl`, and both containers report `healthy` in `docker ps`.

Then check the dependencies:
```bash
curl -i -H "Host: <allowed-host>" -H "X-Forwarded-Proto: https" http://localhost:8000/health/
```
Expected output: `200 OK` with `"system": "HEALTHY"`. With `DEBUG=false`, both `curl` commands need `TRUST_PROXY_SSL_HEADER="true"`. Without it they get a `301`, so check through your proxy's `https://` address instead.

## 5. If something goes wrong
| Symptom | Likely cause | Fix |
| :--- | :--- | :--- |
| `backend` container restarts in a loop, log shows `ImproperlyConfigured` | A required env var (`DJANGO_SECRET_KEY`, `POSTGRES_*`, etc.) isn't set, or a boolean field isn't exactly `"true"`/`"false"` | Check `docker logs <container>` for the exact variable named in the traceback |
| Log says `DJANGO_SECRET_KEY did not load exactly as written` or `is shorter than 32 characters` | The key holds characters that the configuration layer interprets, it reaches the environment wrapped in quotes (`docker run --env-file` keeps them), or it is too short | Generate a new key with `python backend/utils/generate_secrets.py` and set it without quotes. Existing sessions and signed links stop being valid |
| The key works outside Docker but sessions are not valid between both environments | Docker Compose substitutes `$NAME` in `.env` before the process starts, so a key that contains `$` can reach the container altered. The app cannot detect this | Replace any key that contains `$` with a new one from `python backend/utils/generate_secrets.py`, which never prints that character |
| `backend` can't reach the database | `POSTGRES_HOST`/`POSTGRES_PORT` pointing at the host-mapped values instead of the container-internal ones | `docker-compose.yml` already overrides these for the `backend` service (`POSTGRES_HOST: db`, `POSTGRES_PORT: "5432"`) — if running the image outside this compose file, set them yourself to the DB's actual internal host/port |
| App unreachable after setting `DEBUG=false` | No TLS-terminating proxy in front, so `SECURE_SSL_REDIRECT` redirects to a port nothing is listening on | Put a reverse proxy in front, or don't flip `DEBUG` until one exists |
| `/health/` returns `400` or `301` to the probe | Missing `Host` or `X-Forwarded-Proto` header, or `TRUST_PROXY_SSL_HEADER` is not `"true"` | Configure the probe as in step 5 |
| `/health/` returns `503` with `"cache": "DOWN"` | `REDIS_URL` is set but Redis is unreachable, or the project was created before the template included the `redis` Python package (`No module named 'redis'` in the log) | Check the host in `REDIS_URL`, or add the package as in step 4 |
| Migrations race / partial schema when scaled to multiple replicas | `docker-entrypoint.sh` runs `migrate --noinput` on every start — fine for one replica, not for several starting in parallel | Move `migrate` out of the entrypoint into a separate one-off release step (most platforms — Railway, Render, Fly.io, Kubernetes Jobs — have a mechanism for this) |
| Uploaded files disappear after a redeploy | `MEDIA_ROOT` (`backend/mediafiles/`) isn't a persisted volume by default — `apps.core` has no upload model yet, so this isn't wired up speculatively | Mount a volume for `backend/mediafiles/`, or use external object storage (S3-compatible) for anything beyond a single host |

---
*See also: `docs/architecture/CORE_BLUEPRINT.md` (Reference) · related guides in `docs/guides/`.*
