#!/bin/bash
set -e

echo "1. Generating a new application private key (app_key.pem)"
openssl genpkey -algorithm RSA -out app_key.pem -pkeyopt rsa_keygen_bits:2048 2>/dev/null

echo "2. Submitting a public key (via CSR) to the CA"
openssl req -new -key app_key.pem -out app.csr -subj "/C=IN/O=App/CN=UserAppKey" 2>/dev/null

echo "3. CA signs and returns a certificate"
openssl x509 -req -in app.csr -CA ../task3/ca_cert.pem -CAkey ../task3/ca_key.pem -CAcreateserial -out app_cert.pem -days 365 2>/dev/null

echo "4. Validating the signed certificate using OpenSSL"
openssl verify -CAfile ../task3/ca_cert.pem app_cert.pem

echo "Task 4 complete."
