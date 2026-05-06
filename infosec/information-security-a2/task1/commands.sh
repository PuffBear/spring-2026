#!/bin/bash
set -e

echo "Creating message..."
echo "This is a highly confidential message for Task 1." > message.txt

echo "1. Generating 2048-bit RSA private key (private_key.pem)"
openssl genpkey -algorithm RSA -out private_key.pem -pkeyopt rsa_keygen_bits:2048 2>/dev/null

echo "2. Extracting corresponding public key (public_key.pem)"
openssl rsa -pubout -in private_key.pem -out public_key.pem 2>/dev/null

echo "3. Encrypting message.txt with public_key.pem..."
openssl pkeyutl -encrypt -pubin -inkey public_key.pem -in message.txt -out message.enc

echo "4. Decrypting message.enc with private_key.pem..."
openssl pkeyutl -decrypt -inkey private_key.pem -in message.enc -out message_dec.txt

echo "=================="
echo "Original Message:"
cat message.txt
echo "Decrypted Message:"
cat message_dec.txt
echo "=================="
echo "Task 1 complete."
