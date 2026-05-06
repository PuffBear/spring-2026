#!/bin/bash
set -e

echo "1. Generating CA private key (ca_key.pem)"
openssl genpkey -algorithm RSA -out ca_key.pem -pkeyopt rsa_keygen_bits:2048 2>/dev/null

echo "2. Generating self-signed CA certificate (ca_cert.pem)"
openssl req -new -x509 -key ca_key.pem -out ca_cert.pem -days 3650 -subj "/C=US/ST=State/L=City/O=SecurityCA/CN=Secure Root CA" 2>/dev/null

echo "3. Generating server private key and Certificate Signing Request (server_key.pem, server.csr)"
openssl genpkey -algorithm RSA -out server_key.pem -pkeyopt rsa_keygen_bits:2048 2>/dev/null
openssl req -new -key server_key.pem -out server.csr -subj "/C=US/ST=State/L=City/O=MyServer/CN=www.myserver.com" 2>/dev/null

echo "4. CA signs the CSR to issue a certificate (server_cert.pem)"
openssl x509 -req -in server.csr -CA ca_cert.pem -CAkey ca_key.pem -CAcreateserial -out server_cert.pem -days 365 -sha256 2>/dev/null

echo "5. Verifying the issued certificate against the CA"
openssl verify -CAfile ca_cert.pem server_cert.pem

echo "Task 3 complete."
