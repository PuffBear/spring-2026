#!/bin/bash
set -e

echo "Creating message to encrypt..."
echo "This is a secret message secured by a symmetric key for Task 2." > message.txt

echo "1. Generating random symmetric key and storing in sym_key.bin"
openssl rand -out sym_key.bin 32

echo "Generating Bob's keypair for self-containment..."
openssl genpkey -algorithm RSA -out bob_private_key.pem -pkeyopt rsa_keygen_bits:2048 2>/dev/null
openssl rsa -pubout -in bob_private_key.pem -out bob_public_key.pem 2>/dev/null

echo "2. Encrypting the symmetric key using Bob's public key"
openssl pkeyutl -encrypt -pubin -inkey bob_public_key.pem -in sym_key.bin -out sym_key.enc

echo "3. Bob decrypts it using his private key"
openssl pkeyutl -decrypt -inkey bob_private_key.pem -in sym_key.enc -out sym_key_decrypted.bin

# Verify they match
if cmp -s sym_key.bin sym_key_decrypted.bin; then
    echo "Symmetric keys match successfully!"
else
    echo "Error: Symmetric keys do not match."
    exit 1
fi

echo "4. Use the shared key to encrypt/decrypt a message"
# Using -pass file:... for simpler symmetric encryption via OpenSSL
openssl enc -aes-256-cbc -salt -pbkdf2 -pass file:sym_key.bin -in message.txt -out message.enc
openssl enc -d -aes-256-cbc -salt -pbkdf2 -pass file:sym_key_decrypted.bin -in message.enc -out message_dec.txt

echo "=================="
echo "Original Message:"
cat message.txt
echo "Decrypted Message:"
cat message_dec.txt
echo "=================="
echo "Task 2 complete."
