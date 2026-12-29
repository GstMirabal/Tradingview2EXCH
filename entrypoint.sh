#!/bin/bash
set -euo pipefail

# Only needed for a manual/local run — docker-compose's `env_file` already
# injects these into the container environment directly, without a .env
# file present in the image (deliberately not COPY'd, see .dockerignore).
if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
fi

cd backend

python -u manage.py migrate

# The Binance client waits up to 10 s for each address it tries to connect to, and
# then 10 s for the answer. Above gunicorn's default of 30 s the worker would be
# killed before it could record what happened to the order.
exec gunicorn config.wsgi:application --bind 0.0.0.0:8000 --timeout 120
