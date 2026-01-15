package main

import (
	"crypto"
	"crypto/rand"
	"crypto/rsa"
	"crypto/sha256"
	"crypto/x509"
	"encoding/base64"
	"encoding/pem"
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

// baseDir is the directory where user keys are stored
const baseDir = "keys"

// rsaKeySize is the RSA key size in bits
const rsaKeySize = 2048

// main is the entry point of the application.
// It parses command-line arguments and routes to the appropriate handler function.
func main() {
	if len(os.Args) < 2 {
		usage()
		return
	}

	switch os.Args[1] {
	case "create-user":
		if len(os.Args) < 3 {
			fmt.Println("Usage: siggy create-user <user>")
			return
		}
		createUser(os.Args[2])

	case "delete-user":
		if len(os.Args) < 3 {
			fmt.Println("Usage: siggy delete-user <user>")
			return
		}
		deleteUser(os.Args[2])

	case "list-users":
		listUsers()

	case "sign":
		signCmd(os.Args[2:])

	case "verify":
		verifyCmd(os.Args[2:])

	default:
		usage()
	}
}

// usage prints the help message with command usage and features.
func usage() {
	fmt.Println(`Usage:
  siggy create-user <user>
  siggy delete-user <user>
  siggy list-users

  siggy sign --user <user> <file>
  siggy verify --user <user> <file> <signature>

Features:
  - RSA (2048-bit)
  - Private key stored in PEM format
  - Base64 signatures`)
}

// createUser creates a new user with an RSA keypair.
// It generates a 2048-bit RSA keypair and stores both keys in the user's directory.
//
// Parameters:
//   - user: The username to create
//
// The function:
//  1. Generates a new RSA 2048-bit keypair
//  2. Saves the private key to keys/<user>/private.pem (mode 0600)
//  3. Saves the public key to keys/<user>/public.pem (mode 0644)
func createUser(user string) {
	userDir := filepath.Join(baseDir, user)
	if err := os.MkdirAll(userDir, 0755); err != nil {
		panic(fmt.Sprintf("Failed to create user directory: %v", err))
	}

	// Generate RSA 2048-bit keypair
	privateKey, err := rsa.GenerateKey(rand.Reader, rsaKeySize)
	if err != nil {
		panic(fmt.Sprintf("Failed to generate keypair: %v", err))
	}

	// Marshal private key to PKCS#8 DER format
	der, err := x509.MarshalPKCS8PrivateKey(privateKey)
	if err != nil {
		panic(fmt.Sprintf("Failed to marshal private key: %v", err))
	}

	// Encode private key to PEM format (unencrypted)
	privPem := pem.EncodeToMemory(&pem.Block{
		Type:  "PRIVATE KEY",
		Bytes: der,
	})
	privPath := filepath.Join(userDir, "private.pem")
	if err := os.WriteFile(privPath, privPem, 0600); err != nil {
		panic(fmt.Sprintf("Failed to write private key: %v", err))
	}

	// Export public key in PKIX format
	pubDer, err := x509.MarshalPKIXPublicKey(&privateKey.PublicKey)
	if err != nil {
		panic(fmt.Sprintf("Failed to marshal public key: %v", err))
	}

	// Encode public key to PEM format
	pubPem := pem.EncodeToMemory(&pem.Block{
		Type:  "PUBLIC KEY",
		Bytes: pubDer,
	})
	pubPath := filepath.Join(userDir, "public.pem")
	if err := os.WriteFile(pubPath, pubPem, 0644); err != nil {
		panic(fmt.Sprintf("Failed to write public key: %v", err))
	}

	fmt.Println("Created RSA keys for user:", user)
}

// deleteUser removes a user and all associated key files.
//
// Parameters:
//   - user: The username to delete
func deleteUser(user string) {
	userDir := filepath.Join(baseDir, user)
	if err := os.RemoveAll(userDir); err != nil {
		panic(fmt.Sprintf("Failed to delete user: %v", err))
	}
	fmt.Println("Deleted user:", user)
}

// listUsers displays all registered users by scanning the keys directory.
// Each subdirectory in the keys folder represents a user.
func listUsers() {
	if err := os.MkdirAll(baseDir, 0755); err != nil {
		panic(fmt.Sprintf("Failed to create base directory: %v", err))
	}

	entries, err := os.ReadDir(baseDir)
	if err != nil {
		panic(fmt.Sprintf("Failed to read directory: %v", err))
	}

	fmt.Println("Users:")
	found := false
	for _, e := range entries {
		if e.IsDir() {
			fmt.Println(" -", e.Name())
			found = true
		}
	}

	if !found {
		fmt.Println("  (no users found)")
	}
}

// loadPrivateKey loads a user's private key from disk.
//
// Parameters:
//   - user: The username whose private key to load
//
// Returns:
//   - A pointer to the RSA private key
//
// Panics if:
//   - The key file cannot be read
//   - The PEM format is invalid
//   - The key cannot be parsed
func loadPrivateKey(user string) *rsa.PrivateKey {
	privPath := filepath.Join(baseDir, user, "private.pem")
	privPem, err := os.ReadFile(privPath)
	if err != nil {
		panic(fmt.Sprintf("Failed to read private key file: %v", err))
	}

	block, _ := pem.Decode(privPem)
	if block == nil {
		panic("Invalid PEM format")
	}

	// Parse the DER-encoded private key
	key, err := x509.ParsePKCS8PrivateKey(block.Bytes)
	if err != nil {
		panic(fmt.Sprintf("Failed to parse private key: %v", err))
	}

	// Type assert to RSA private key
	priv, ok := key.(*rsa.PrivateKey)
	if !ok {
		panic("Private key is not an RSA key")
	}

	return priv
}

// loadPublicKey loads a user's public key from disk.
// Public keys are stored unencrypted in PEM format.
//
// Parameters:
//   - user: The username whose public key to load
//
// Returns:
//   - A pointer to the RSA public key
//
// Panics if:
//   - The key file cannot be read
//   - The PEM format is invalid
//   - The key is not an RSA public key
func loadPublicKey(user string) *rsa.PublicKey {
	pubPath := filepath.Join(baseDir, user, "public.pem")
	pubPem, err := os.ReadFile(pubPath)
	if err != nil {
		panic(fmt.Sprintf("Failed to read public key file: %v", err))
	}

	block, _ := pem.Decode(pubPem)
	if block == nil {
		panic("Invalid PEM format")
	}

	// Parse the PKIX-encoded public key
	pubAny, err := x509.ParsePKIXPublicKey(block.Bytes)
	if err != nil {
		panic(fmt.Sprintf("Failed to parse public key: %v", err))
	}

	// Type assert to RSA public key
	pub, ok := pubAny.(*rsa.PublicKey)
	if !ok {
		panic("Public key is not an RSA key")
	}

	return pub
}

// signCmd parses command-line arguments for the sign command.
// It extracts the user (optional, defaults to "default") and the file to sign.
//
// Usage: siggy sign [--user <user>] <file>
func signCmd(args []string) {
	user := "default"
	file := ""

	for i := 0; i < len(args); i++ {
		if args[i] == "--user" {
			// Check for index out of bounds
			if i+1 >= len(args) {
				fmt.Println("Error: --user requires a username")
				fmt.Println("Usage: siggy sign --user <user> <file>")
				return
			}
			user = args[i+1]
			i++ // Skip the next argument as it's the username
		} else {
			file = args[i]
		}
	}

	if file == "" {
		fmt.Println("Usage: siggy sign --user <user> <file>")
		return
	}

	signFile(user, file)
}

// verifyCmd parses command-line arguments for the verify command.
// It extracts the user (optional, defaults to "default"), the file to verify,
// and the signature file.
//
// Usage: siggy verify [--user <user>] <file> <signature>
func verifyCmd(args []string) {
	user := "default"
	file := ""
	sigfile := ""

	for i := 0; i < len(args); i++ {
		if args[i] == "--user" {
			// Check for index out of bounds
			if i+1 >= len(args) {
				fmt.Println("Error: --user requires a username")
				fmt.Println("Usage: siggy verify --user <user> <file> <signature>")
				return
			}
			user = args[i+1]
			i++ // Skip the next argument as it's the username
		} else if file == "" {
			file = args[i]
		} else {
			sigfile = args[i]
		}
	}

	if file == "" || sigfile == "" {
		fmt.Println("Usage: siggy verify --user <user> <file> <signature>")
		return
	}

	verifyFile(user, file, sigfile)
}

// signFile signs a file using RSA with PSS padding and saves the signature in Base64 format.
// The signature is Base64-encoded for storage.
//
// Parameters:
//   - user: The username whose private key to use for signing
//   - filename: The path to the file to sign
//
// The signature file is saved as <filename>.<user>.sig
func signFile(user, filename string) {
	// Read the file to be signed
	data, err := os.ReadFile(filename)
	if err != nil {
		panic(fmt.Sprintf("Failed to read file: %v", err))
	}

	// Load the user's private key (will prompt for password)
	priv := loadPrivateKey(user)

	// Compute SHA-256 hash of the file
	hash := sha256.Sum256(data)

	// Sign the hash using RSA with PSS padding (more secure than PKCS#1 v1.5)
	sigBytes, err := rsa.SignPSS(rand.Reader, priv, crypto.SHA256, hash[:], nil)
	if err != nil {
		panic(fmt.Sprintf("Failed to sign: %v", err))
	}

	// Base64-encode the signature for storage
	b64 := base64.StdEncoding.EncodeToString(sigBytes)
	outfile := filename + "." + user + ".sig"

	// Write the signature file
	if err := os.WriteFile(outfile, []byte(b64), 0644); err != nil {
		panic(fmt.Sprintf("Failed to write signature file: %v", err))
	}

	fmt.Println("Signed:", outfile)
}

// verifyFile verifies an RSA signature for a file.
// It reads the file and signature, decodes the Base64 signature,
// and verifies it against the file's hash using RSA PSS padding.
//
// Parameters:
//   - user: The username whose public key to use for verification
//   - filename: The path to the file that was signed
//   - sigfile: The path to the signature file
//
// Prints whether the signature is VALID or INVALID.
func verifyFile(user, filename, sigfile string) {
	// Read the original file
	data, err := os.ReadFile(filename)
	if err != nil {
		panic(fmt.Sprintf("Failed to read file: %v", err))
	}

	// Read the signature file
	b64, err := os.ReadFile(sigfile)
	if err != nil {
		panic(fmt.Sprintf("Failed to read signature file: %v", err))
	}

	// Decode Base64 signature
	sigBytes, err := base64.StdEncoding.DecodeString(strings.TrimSpace(string(b64)))
	if err != nil {
		panic("Invalid Base64 signature")
	}

	// Load the user's public key
	pub := loadPublicKey(user)

	// Compute SHA-256 hash of the file
	hash := sha256.Sum256(data)

	// Verify the signature using RSA with PSS padding
	err = rsa.VerifyPSS(pub, crypto.SHA256, hash[:], sigBytes, nil)
	if err == nil {
		fmt.Println("VALID signature for user:", user)
	} else {
		fmt.Println("INVALID signature")
	}
}
