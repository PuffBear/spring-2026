# Task 2: Secure Symmetric Key Exchange

Symmetric encryption is much faster and suited for large amounts of data, but it requires both parties to share the same key securely. 

In this secure symmetric key exchange:

1. **Creation:** A strong, random symmetric key (used for AES) is generated locally by the sender (Alice).
2. **Secure Transmission:** Alice encrypts this newly generated symmetric key using Bob's **public key** (asymmetric encryption). Because it's encrypted with his public key, only Bob can decrypt it securely.
3. **Receipt and Decryption:** Bob receives the encrypted symmetric key and decrypts it with his private key, successfully obtaining the shared secret.
4. **Communication:** Now, Alice and Bob can securely encrypt their actual messages using this shared symmetric key (e.g., via AES), achieving both high speed and confidentiality.

This process ensures that a middleman cannot intercept the symmetric key during transit because they do not have the recipient's private key.
