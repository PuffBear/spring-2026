# Task 1: Asymmetric Encryption Confidentiality

Asymmetric encryption ensures confidentiality by utilizing a mathematically linked pair of keys: a public key and a private key. 

The public key can be freely distributed and used by anyone to encrypt a message. Because of the mathematical properties of the RSA algorithm, the resulting encrypted ciphertext can **only** be decrypted using the corresponding private key. 

Since the private key is kept completely secret and not shared with anyone, only the intended recipient (the owner of the private key) can read the message. This guarantees that even if an attacker intercepts the encrypted communication, they cannot decipher it without the private key, thus preserving the confidentiality of the data.
