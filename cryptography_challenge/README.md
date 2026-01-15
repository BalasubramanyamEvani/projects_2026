# Siggy - RSA Signature Tool

A simple command-line tool for creating RSA keypairs, signing files, and verifying signatures.

## Quick Start

```bash
# Build
make build

# Create a user
./siggy create-user alice

# Sign a file (creates testdata/document.txt.alice.sig)
./siggy sign --user alice testdata/document.txt

# Verify the signature (use the .sig file created above)
./siggy verify --user alice testdata/document.txt testdata/document.txt.alice.sig
```

**Note:** When you sign a file, the signature is saved as `<filename>.<user>.sig`. For example, signing `document.txt` with user `alice` creates `document.txt.alice.sig`.

## Commands

- `create-user <user>` - Generate RSA keypair for a user
- `delete-user <user>` - Remove a user and their keys
- `list-users` - List all registered users
- `sign --user <user> <file>` - Sign a file
- `verify --user <user> <file> <signature>` - Verify a file signature

## Features

- RSA 2048-bit keys
- SHA-256 hashing
- PSS padding for signatures
- Base64-encoded signatures

## Test Data

Try it out with the sample files in `testdata/`:

```bash
# Create a test user
./siggy create-user testuser

# Sign the test document (this creates testdata/document.txt.testuser.sig)
./siggy sign --user testuser testdata/document.txt

# Verify the signature (use the .sig file that was just created)
./siggy verify --user testuser testdata/document.txt testdata/document.txt.testuser.sig
```

**How it works:**

1. `sign` creates a signature file: `testdata/document.txt` → `testdata/document.txt.testuser.sig`
2. `verify` needs both the original file AND the signature file you just created

**Example Output:**

```bash
➜  cryptography_challenge git:(main) ✗ ./siggy create-user testuser
Created RSA keys for user: testuser
➜  cryptography_challenge git:(main) ✗ ./siggy sign --user testuser testdata/document.txt
Signed: testdata/document.txt.testuser.sig
➜  cryptography_challenge git:(main) ✗ ./siggy verify --user testuser testdata/document.txt testdata/document.txt.testuser.sig
VALID signature for user: testuser
➜  cryptography_challenge git:(main) ✗ ./siggy create-user testuser2
Created RSA keys for user: testuser2
➜  cryptography_challenge git:(main) ✗ ./siggy sign --user testuser2 testdata/document.txt
Signed: testdata/document.txt.testuser2.sig
➜  cryptography_challenge git:(main) ✗ ./siggy verify --user testuser2 testdata/document.txt testdata/document.txt.testuser.sig
INVALID signature
➜  cryptography_challenge git:(main) ✗ ./siggy verify --user testuser2 testdata/document.txt testdata/document.txt.testuser2.sig
VALID signature for user: testuser2
```
