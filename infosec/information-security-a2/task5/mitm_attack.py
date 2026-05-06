"""
Task 5: Man-in-the-Middle (MITM) Attack Simulation
Simulates a Diffie-Hellman key exchange where Mallory intercepts, decrypts,
modifies, and re-encrypts an actual message payload before forwarding it.
"""

import random

# Public DH parameters (small values for readability; real DH uses 2048+ bit primes)
P = 23  # prime modulus
G = 5   # primitive root of P

class Participant:
    def __init__(self, name):
        self.name        = name
        self.secret_exp  = random.randint(1, P - 1)   # private exponent, never shared
        self.public_val  = (G ** self.secret_exp) % P  # sent over the wire
        self.shared_secret = None

    def derive_shared_secret(self, received_val):
        # both sides land on g^(ab) mod P from opposite directions
        self.shared_secret = (received_val ** self.secret_exp) % P


def xor_encrypt(secret, plaintext):
    """XOR each character with the shared secret byte. Returns a hex string."""
    key_byte = secret % 256
    return bytes([ord(ch) ^ key_byte for ch in plaintext]).hex()


def xor_decrypt(secret, ciphertext_hex):
    """Reverse the XOR operation to recover plaintext."""
    key_byte = secret % 256
    return ''.join(chr(b ^ key_byte) for b in bytes.fromhex(ciphertext_hex))


# ── Baseline: direct exchange, no adversary ──────────────────────────────────
print("=" * 60)
print("  PART 1: Normal Communication (No MITM)")
print("=" * 60)

alice = Participant("Alice")
bob   = Participant("Bob")

print(f"Alice's public value : {alice.public_val}")
print(f"Bob's public value   : {bob.public_val}")

alice.derive_shared_secret(bob.public_val)
bob.derive_shared_secret(alice.public_val)

print(f"Alice computed shared secret: {alice.shared_secret}")
print(f"Bob   computed shared secret: {bob.shared_secret}")
assert alice.shared_secret == bob.shared_secret, "Secrets don't match!"
print("Shared secrets match. Secure channel established.\n")

original_msg = "Transfer $100 to Bob"
ciphertext   = xor_encrypt(alice.shared_secret, original_msg)
received_msg = xor_decrypt(bob.shared_secret, ciphertext)

print(f"Alice sends (plaintext) : \"{original_msg}\"")
print(f"Alice sends (encrypted) : {ciphertext}")
print(f"Bob   decrypts          : \"{received_msg}\"")
print("Message received intact.\n")


# ── MITM attack: Mallory intercepts and modifies ──────────────────────────────
print("=" * 60)
print("  PART 2: MITM Attack by Mallory")
print("=" * 60)

alice_v  = Participant("Alice")
bob_v    = Participant("Bob")
mallory  = Participant("Mallory")

print(f"Alice  sends public value {alice_v.public_val}  → intercepted by Mallory!")
print(f"Bob    sends public value {bob_v.public_val}  → intercepted by Mallory!")
print(f"Mallory forwards her own public value ({mallory.public_val}) to both.\n")

# Alice and Bob each think they're talking to each other, but talk to Mallory
alice_v.derive_shared_secret(mallory.public_val)
bob_v.derive_shared_secret(mallory.public_val)

# Mallory derives a shared secret with each victim independently
mallory_with_alice = (alice_v.public_val ** mallory.secret_exp) % P
mallory_with_bob   = (bob_v.public_val   ** mallory.secret_exp) % P

print(f"Alice  believes shared secret with Bob  : {alice_v.shared_secret}")
print(f"Mallory's actual secret with Alice      : {mallory_with_alice}  ← match")
print(f"Bob    believes shared secret with Alice: {bob_v.shared_secret}")
print(f"Mallory's actual secret with Bob        : {mallory_with_bob}  ← match\n")

# ── Interception and modification of a real payload ──────────────────────────
print("-" * 60)
print("  Active Message Interception")
print("-" * 60)

alice_plaintext    = "Transfer $100 to Bob"
alice_ciphertext   = xor_encrypt(alice_v.shared_secret, alice_plaintext)

print(f"Alice encrypts with her secret ({alice_v.shared_secret})  : \"{alice_plaintext}\"")
print(f"Ciphertext on the wire                           : {alice_ciphertext}")

# Mallory intercepts and decrypts using her shared secret with Alice
mallory_decrypted  = xor_decrypt(mallory_with_alice, alice_ciphertext)
print(f"\nMallory decrypts (secret={mallory_with_alice})             : \"{mallory_decrypted}\"")

# Mallory modifies the message before forwarding
tampered_msg       = mallory_decrypted.replace("$100", "$9000").replace("Bob", "Mallory")
tampered_cipher    = xor_encrypt(mallory_with_bob, tampered_msg)
print(f"Mallory tampers message                          : \"{tampered_msg}\"")
print(f"Mallory re-encrypts with Bob's secret ({mallory_with_bob})   : {tampered_cipher}")

# Bob decrypts what he thinks is Alice's message
bob_received       = xor_decrypt(bob_v.shared_secret, tampered_cipher)
print(f"\nBob decrypts (secret={bob_v.shared_secret})               : \"{bob_received}\"")
print("Bob believes this message came directly from Alice.")
print("Neither Alice nor Bob detected the interception or the modification.")
