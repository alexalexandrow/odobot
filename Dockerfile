FROM docker.io/library/python:3.15-alpine3.25 AS builder
COPY --from=ghcr.io/astral-sh/uv:0.13.12 /uv /bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project --no-build

# Assemble only Python's shared libraries, trust store and timezone data.
RUN set -eu; \
    mkdir -p /runtime/etc/apk /runtime/data /runtime/tmp; \
    cp -r /etc/apk/keys /etc/apk/repositories /runtime/etc/apk/; \
    libs="$(apk info -R .python-rundeps | grep '^so:')"; \
    apk --root /runtime --initdb --no-cache --no-scripts add \
        alpine-release ca-certificates-bundle tzdata $libs; \
    apk --root /runtime info -e 'sqlite-libs>=3.54.1-r1'; \
    rm -f /runtime/etc/apk/repositories; \
    rm -rf /usr/local/lib/python3.15/site-packages/pip* /usr/local/bin/pip*; \
    echo 'app:x:10001:10001:app:/data:/sbin/nologin' > /runtime/etc/passwd; \
    echo 'app:x:10001:' > /runtime/etc/group; \
    chown 10001:10001 /runtime/data; chmod 0700 /runtime/data; chmod 1777 /runtime/tmp

FROM scratch AS runtime
COPY --from=builder /runtime/ /
COPY --from=builder /usr/local/ /usr/local/
LABEL org.opencontainers.image.source="https://github.com/alexalexandrow/odobot" \
      org.opencontainers.image.licenses="AGPL-3.0-only" \
      org.opencontainers.image.title="OdoBot"

WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
COPY bot/ ./bot/
COPY LICENSE THIRD_PARTY_NOTICES.md pyproject.toml uv.lock ./
COPY LICENSES/ ./LICENSES/
ENV PATH="/app/.venv/bin:/usr/local/bin:/usr/bin:/bin" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    BOT_HEALTHCHECK=1

USER 10001:10001
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 CMD ["python", "-m", "bot.health"]
CMD ["python", "-m", "bot.main"]
