# Task 5: Countermeasures against MITM Attacks

The Man-In-The-Middle (MITM) attack depicted in the simulation occurs because Alice and Bob have no way to **authenticate** the public keys they receive. They simply trust the key sent over the channel.

To counter MITM attacks, entities must establish **Authenticated Key Exchange**. Common mitigation techniques include:

1. **Digital Certificates (Public Key Infrastructure):**
   Relying on a trusted Certificate Authority (CA) to sign entities' public keys. When Alice receives Bob's public key, it is bundled in a certificate signed by the CA. Alice verifies the CA's signature before trusting Bob's public key. Mallory cannot forge a certificate for Bob without the CA's private key.

2. **Pre-Shared Keys (PSK) / Passwords:**
   Using a previously established and authenticated shared secret to authenticate the key exchange messages (e.g., using HMAC).

3. **Mutual TLS (mTLS):**
   Both parties present certificates during the TLS handshake, not just the server. This forces both sides to prove their identity to a CA before communication begins.

4. **Certificate Pinning:**
   The client hard-codes the expected certificate or public key hash of the server. Even if Mallory presents a CA-signed certificate, if it doesn't match the pinned value, the connection is rejected. Common in mobile apps.

5. **Key Fingerprint Verification (Out-of-Band):**
   Before trusting a key, the parties verify its fingerprint through a separate channel (e.g., a phone call, QR code). SSH does this on first connection. If the fingerprint changes unexpectedly, it's a red flag.
