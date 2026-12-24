# TLS Reverse Proxy Setup for QuantumShield-Core Bridge

> **SECURITY WARNING:** NEVER expose plain HTTP + `X-API-Key` to the public internet. Keep `bridge/pqc_service.vss` bound to `127.0.0.1` and terminate TLS in front of it.

## 1. Generate a Local Development Certificate
```sh
bash examples/tls/scripts/generate_selfsigned.sh ./certs
```
For production, use a CA-issued certificate (e.g. Let's Encrypt / internal PKI).

## 2. Run Nginx Reverse Proxy
Copy `examples/tls/nginx.conf` to your nginx config directory (adjust cert paths and upstream port `18444` to match your bridge config) and start nginx:
```sh
nginx -t -c /path/to/examples/tls/nginx.conf
nginx -c /path/to/examples/tls/nginx.conf
```

## 3. Test HTTPS Endpoint
```sh
curl --cacert ./certs/server.crt https://127.0.0.1:18443/health
```
