# Task 3: Certificate Authority Role in PKI

A Certificate Authority (CA) acts as the trusted third-party root of trust in a Public Key Infrastructure (PKI). 
Its primary role is to digitally sign and issue certificates that bind a public key to an identifiable entity (like a website or email domain).

By signing these certificates with its own highly-protected private key, anyone can independently verify the authenticity of a certificate using the CA's widely distributed public certificate. If a browser or operating system trusts the CA, it automatically trusts any child certificates explicitly signed and validated by that CA.
