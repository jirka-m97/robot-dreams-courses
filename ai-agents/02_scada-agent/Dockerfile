# syntax=docker/dockerfile:1
#
# SCADA Agent — LangFlow image with the flow, the custom components
# and (optionally) a corporate/AV root certificate baked in.
#
#   docker build -t scada-agent-langflow:1.11.1 .
#   docker compose up -d
#
FROM langflowai/langflow:1.11.1

WORKDIR /app

# --- flow definition ---------------------------------------------------------
# Everything in ./flows is imported automatically on first start.
COPY flows/ /app/flows/

# --- optional TLS interception support ---------------------------------------
# Drop ca-bundle.pem (+ sitecustomize.py) into ./tls to trust a corporate proxy
# or antivirus HTTPS scanner. An empty folder disables the whole mechanism.
COPY tls/ /opt/tls/

COPY --chmod=0755 docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh

ENV PATH="/app/.venv/bin:${PATH}" \
    LANGFLOW_LOAD_FLOWS_PATH=/app/flows \
    LANGFLOW_CONFIG_DIR=/app/langflow \
    LANGFLOW_ALLOW_CUSTOM_COMPONENTS=true \
    LANGFLOW_VARIABLES_TO_GET_FROM_ENVIRONMENT=OPENAI_API_KEY \
    LANGFLOW_LOG_ENV=container \
    DO_NOT_TRACK=true

EXPOSE 7860

ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
CMD ["langflow", "run", "--host", "0.0.0.0", "--port", "7860"]
