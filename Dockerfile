FROM nginx:1.30.9-trixie
RUN apt-get update \
    && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends python3 certbot openssl curl \
    && rm -rf /var/lib/apt/lists/*
COPY scripts /opt/proxy
COPY config /opt/config
RUN rm -f /etc/nginx/conf.d/default.conf
ENTRYPOINT ["python3", "/opt/proxy/runtime.py"]
