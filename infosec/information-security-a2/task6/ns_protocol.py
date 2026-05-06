"""
Task 6: Needham-Schroeder Symmetric Key Protocol & Denning-Sacco Attack
Includes: normal execution, replay attack, and timestamp-based mitigation.
"""

import time

# ── Symbolic crypto helpers ───────────────────────────────────────────────────

def encrypt(key, plaintext):
    """Wraps data in ENC[key](...) to simulate symmetric encryption."""
    return f"ENC[{key}]({plaintext})"

def decrypt(key, ciphertext):
    """Strips the ENC[key](...) wrapper; returns DECRYPT_ERROR on key mismatch."""
    expected_prefix = f"ENC[{key}]("
    if ciphertext.startswith(expected_prefix) and ciphertext.endswith(")"):
        return ciphertext[len(expected_prefix):-1]
    return "DECRYPT_ERROR"


# ── KDC (original, no timestamp) ─────────────────────────────────────────────

class KDC:
    def __init__(self):
        # each principal shares a long-term key with the KDC only
        self.long_term_keys = {'Alice': 'K_A', 'Bob': 'K_B'}

    def request_session_key(self, sender, target, nonce):
        print(f"KDC: Received request from {sender} to talk to {target} (Nonce: {nonce})")
        session_key = f"K_AB_SESSION_{nonce}"

        # ticket for Bob: encrypted under Bob's key so only Bob can open it;
        # crucially this ticket has NO timestamp -- this is the vulnerability
        bob_ticket = encrypt(self.long_term_keys[target],
                             f"{session_key},{sender}")

        # response to Alice includes her nonce (freshness proof) + the opaque ticket
        response = f"{nonce},{target},{session_key},{bob_ticket}"
        return encrypt(self.long_term_keys[sender], response), session_key


# ── KDC with timestamp mitigation (Denning-Sacco fix) ─────────────────────────

class KDC_Secure:
    def __init__(self):
        self.long_term_keys = {'Alice': 'K_A', 'Bob': 'K_B'}

    def request_session_key(self, sender, target, nonce):
        print(f"KDC_Secure: Issuing session key for {sender} -> {target} (Nonce: {nonce})")
        session_key = f"K_AB_SESSION_{nonce}_SECURE"

        # embed the current UNIX timestamp inside the ticket so Bob can
        # check freshness; without this, old tickets are indistinguishable
        issue_time = int(time.time())

        bob_ticket = encrypt(self.long_term_keys[target],
                             f"{session_key},{sender},{issue_time}")

        response = f"{nonce},{target},{session_key},{bob_ticket}"
        return encrypt(self.long_term_keys[sender], response), session_key, issue_time


def bob_accept_ticket_secure(bob_key, ticket, max_age_seconds=300):
    """
    Bob's secure ticket-acceptance logic.
    Extracts the timestamp from the ticket and rejects it if too old.
    max_age_seconds: clock-skew window (Kerberos uses 5 minutes = 300s).
    """
    dec = decrypt(bob_key, ticket)
    if dec == "DECRYPT_ERROR":
        return None, None, "DECRYPT_ERROR"

    parts = dec.split(',', 2)   # session_key, sender, timestamp
    session_key, sender, issue_time = parts[0], parts[1], int(parts[2])
    age = int(time.time()) - issue_time

    if age > max_age_seconds:
        return None, None, f"REJECTED — ticket is {age}s old (max {max_age_seconds}s)"
    return session_key, sender, "ACCEPTED"


# ═════════════════════════════════════════════════════════════════════════════
print("=" * 65)
print("  PART 1: Normal Needham-Schroeder Execution (no timestamp)")
print("=" * 65)

kdc      = KDC()
alice_lk = 'K_A'
bob_lk   = 'K_B'

N_a = "NonceA_123"
print(f"\nMsg 1 (A -> KDC): Alice, Bob, {N_a}")

kdc_reply, _ = kdc.request_session_key("Alice", "Bob", N_a)
print(f"Msg 2 (KDC -> A): {kdc_reply}")

decrypted_reply             = decrypt(alice_lk, kdc_reply)
ret_nonce, target, k_ab, bob_ticket = decrypted_reply.split(',', 3)
print(f"Alice decrypts Msg 2 — session key: {k_ab}")

print(f"\nMsg 3 (A -> B): {bob_ticket}")
dec_ticket                  = decrypt(bob_lk, bob_ticket)
bob_session_key, alice_id   = dec_ticket.split(',')
print(f"Bob decrypts ticket — session key: {bob_session_key}  sender: {alice_id}")

N_b  = "NonceB_888"
msg4 = encrypt(bob_session_key, N_b)
print(f"\nMsg 4 (B -> A): {msg4}")

dec_nb = decrypt(k_ab, msg4)
msg5   = encrypt(k_ab, dec_nb + "-minus-1")
print(f"Msg 5 (A -> B): {msg5}")
print("Handshake complete. Alice and Bob share a fresh session key.\n")


# ═════════════════════════════════════════════════════════════════════════════
print("=" * 65)
print("  PART 2: Denning-Sacco Attack (original protocol, no timestamp)")
print("=" * 65)

print("\nMallory has obtained an OLD session key: K_AB_SESSION_NonceA_123")
stale_key      = "K_AB_SESSION_NonceA_123"

# Mallory replays the original ticket -- Bob has no way to detect it is stale
replayed_ticket = encrypt(bob_lk, f"{stale_key},Alice")
print(f"Mallory replays Msg 3 to Bob: {replayed_ticket}")

dec_replay      = decrypt(bob_lk, replayed_ticket)
b_sess, a_id    = dec_replay.split(',')
print(f"Bob accepts ticket. Session key: {b_sess}  sender: {a_id}")

N_b2        = "NonceB_999"
msg4_attack = encrypt(b_sess, N_b2)
print(f"\nMsg 4 (B -> Mallory, thinking it's Alice): {msg4_attack}")

mallory_dec = decrypt(stale_key, msg4_attack)
msg5_attack = encrypt(stale_key, mallory_dec + "-minus-1")
print(f"Msg 5 (Mallory -> B): {msg5_attack}")
print("Attack successful! Bob believes he is in a live session with Alice.")
print("Root cause: the ticket contains no timestamp — Bob cannot tell it is from a past session.\n")


# ═════════════════════════════════════════════════════════════════════════════
print("=" * 65)
print("  PART 3: Denning-Sacco Mitigation (KDC_Secure with timestamps)")
print("=" * 65)

kdc_secure = KDC_Secure()

# ── Legitimate session ────────────────────────────────────────────────────────
print("\n[Legitimate session]")
N_a2 = "NonceA_456"
secure_reply, _, issue_ts = kdc_secure.request_session_key("Alice", "Bob", N_a2)

dec_secure      = decrypt(alice_lk, secure_reply)
_, _, k_ab2, secure_bob_ticket = dec_secure.split(',', 3)

sess_key, sender, verdict = bob_accept_ticket_secure(bob_lk, secure_bob_ticket)
print(f"Bob checks ticket timestamp (issued {int(time.time()) - issue_ts}s ago): {verdict}")
print(f"Session key established: {sess_key}  sender: {sender}\n")

# ── Mallory attempts to replay a ticket with an expired timestamp ─────────────
print("[Mallory's replay attack against KDC_Secure]")

# Simulate a ticket that was issued 600 seconds ago (outside the 300s window)
expired_ts     = int(time.time()) - 600
stale_secure_key = "K_AB_SESSION_NonceA_OLD_SECURE"
forged_ticket  = encrypt(bob_lk, f"{stale_secure_key},Alice,{expired_ts}")

print(f"Mallory replays ticket with timestamp {600}s in the past.")
sess_key, sender, verdict = bob_accept_ticket_secure(bob_lk, forged_ticket)
print(f"Bob checks ticket timestamp: {verdict}")
print("Replay attack blocked. Bob discards the ticket and the session is never established.")
