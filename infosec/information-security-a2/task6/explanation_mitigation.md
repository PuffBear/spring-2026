# Task 6: Denning-Sacco Attack on Needham-Schroeder

The classic Needham-Schroeder symmetric key protocol has a critical vulnerability that was identified by Denning and Sacco. 

### Mechanism of the Attack
The message sent to Bob `(Msg 3: {K_ab, Alice}_K_bs)` contains a session key and an identifier for Alice, encrypted using Bob's master key with the KDC. However, there is no **timestamp**, **nonce**, or freshness indicator inside this ticket.

If an adversary (Mallory) manages to compromise a past, expired session key (`K_ab_old`), she can simply replay the eavesdropped ticket to Bob. Bob has no way of knowing this ticket was from a past session. He accepts it and initiates the challenge-response (Nonce B). Because Mallory possesses the compromised session key, she can answer the challenge correctly, fooling Bob into believing he is securely communicating with Alice right now.

### Mitigation Techniques
To mitigate this attack, the protocol requires a notion of freshness for the ticket sent to Bob. Two primary techniques are:

1. **Timestamps (The Denning-Sacco Mitigation):**
   The KDC includes a timestamp in the ticket `{K_ab, Alice, Timestamp}_K_bs`. Bob will verify that the timestamp is within an acceptable window, immediately rejecting old replays. (This relies on synchronized clocks between KDC and Bob, like in Kerberos).

2. **Additional Nonce (Needham-Schroeder with Bob's Nonce):**
   Before the KDC generates a session key, Bob generates a nonce and sends it to Alice, who forwards it to the KDC. The KDC can then include Bob's nonce inside the ticket. Upon decrypting the ticket, Bob verifies his nonce, guaranteeing freshness.
