#!/bin/sh
# Wires up the optional custom CA bundle, then hands over to LangFlow.
set -e

CA_BUNDLE=/opt/tls/ca-bundle.pem

if [ -f "$CA_BUNDLE" ]; then
    export SSL_CERT_FILE="$CA_BUNDLE"     # python ssl / httpx
    export REQUESTS_CA_BUNDLE="$CA_BUNDLE" # requests (SCADA tools)
    export CURL_CA_BUNDLE="$CA_BUNDLE"
    echo "[entrypoint] using custom CA bundle: $CA_BUNDLE"

    # sitecustomize.py is imported automatically from any sys.path entry.
    if [ -f /opt/tls/sitecustomize.py ]; then
        export PYTHONPATH="/opt/tls${PYTHONPATH:+:$PYTHONPATH}"
        echo "[entrypoint] sitecustomize.py from /opt/tls is active"
    fi
else
    echo "[entrypoint] no custom CA bundle found, using system trust store"
fi

exec "$@"
