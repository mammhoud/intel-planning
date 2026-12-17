FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/structa-main/backend:/app/structa-main/backend/apps \
    PATH=/app/projects/.venv/bin:$PATH \
    DJANGO_SETTINGS_MODULE=settings

WORKDIR /app

RUN apt-get update \
    && apt-get install --no-install-recommends -y \
        build-essential ca-certificates curl gettext git libpq-dev \
        zsh fonts-powerline graphviz \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir uv \
    && sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)" "" --unattended \
    && sed -i 's/^ZSH_THEME=.*/ZSH_THEME="af-magic"/' /root/.zshrc \
    && echo 'plugins=(git python pip django)' >> /root/.zshrc

COPY pyproject.toml uv.lock /app/projects/
COPY libs /app/libs
RUN uv sync --project /app/projects --no-install-project

COPY assets /app/assets
COPY Clients/structa.cloud/backend /app/structa-main/backend
COPY Clients/structa.cloud/templates /app/structa-main/templates
# Compiled design system + favicon (produced by `make css` into
# assets/static/). STATICFILES_DIRS points at BASE_DIR/assets/static, so
# collectstatic needs this tree present in the image.
COPY Clients/structa.cloud/assets /app/structa-main/assets
# Site-level Env overrides (kept in parity with the other Custom Platforms sites).
COPY Clients/structa.cloud/Env /app/structa-main/Env
# Project-level config cascade (YAML defaults: site identity, admin, CSS panel,
# static-files reference) — the backend sources env-read defaults from these.
COPY Clients/structa.cloud/configs /app/structa-main/configs

WORKDIR /app/structa-main/backend
RUN mkdir -p assets/static assets/staticfiles assets/media \
    && python manage.py collectstatic --noinput

EXPOSE 8074

CMD ["gunicorn", "wsgi:application", "--bind", "0.0.0.0:8074", "--workers", "2", "--timeout", "120", "--access-logfile", "-", "--error-logfile", "-"]
