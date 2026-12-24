#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Generate a local self-signed TLS certificate for development/testing.
set -euo pipefail

OUT_DIR="${1:-./certs}"
mkdir -p "$OUT_DIR"
chmod 700 "$OUT_DIR"

openssl req -x509 -newkey rsa:2048 -sha256 -days 365 -nodes \
  -keyout "$OUT_DIR/server.key" \
  -out "$OUT_DIR/server.crt" \
  -subj "/CN=localhost" \
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"

chmod 600 "$OUT_DIR/server.key"
echo "Generated self-signed cert in $OUT_DIR (NEVER commit *.key or *.crt)."
