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

const baseDir = "keys"
const rsaKeySize = 2048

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

func createUser(user string) {
	userDir := filepath.Join(baseDir, user)

	if _, err := os.Stat(userDir); err == nil {
		fmt.Println("User already exists")
		return
	}

	if err := os.MkdirAll(userDir, 0755); err != nil {
		panic(fmt.Sprintf("Failed to create user directory: %v", err))
	}

	privateKey, err := rsa.GenerateKey(rand.Reader, rsaKeySize)
	if err != nil {
		panic(fmt.Sprintf("Failed to generate keypair: %v", err))
	}

	der, err := x509.MarshalPKCS8PrivateKey(privateKey)
	if err != nil {
		panic(fmt.Sprintf("Failed to marshal private key: %v", err))
	}

	privPem := pem.EncodeToMemory(&pem.Block{
		Type:  "PRIVATE KEY",
		Bytes: der,
	})
	privPath := filepath.Join(userDir, "private.pem")
	if err := os.WriteFile(privPath, privPem, 0600); err != nil {
		panic(fmt.Sprintf("Failed to write private key: %v", err))
	}

	pubDer, err := x509.MarshalPKIXPublicKey(&privateKey.PublicKey)
	if err != nil {
		panic(fmt.Sprintf("Failed to marshal public key: %v", err))
	}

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

func deleteUser(user string) {
	userDir := filepath.Join(baseDir, user)
	if err := os.RemoveAll(userDir); err != nil {
		panic(fmt.Sprintf("Failed to delete user: %v", err))
	}
	fmt.Println("Deleted user:", user)
}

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

	key, err := x509.ParsePKCS8PrivateKey(block.Bytes)
	if err != nil {
		panic(fmt.Sprintf("Failed to parse private key: %v", err))
	}

	priv, ok := key.(*rsa.PrivateKey)
	if !ok {
		panic("Private key is not an RSA key")
	}

	return priv
}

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

	pubAny, err := x509.ParsePKIXPublicKey(block.Bytes)
	if err != nil {
		panic(fmt.Sprintf("Failed to parse public key: %v", err))
	}

	pub, ok := pubAny.(*rsa.PublicKey)
	if !ok {
		panic("Public key is not an RSA key")
	}

	return pub
}

func signCmd(args []string) {
	user := "default"
	file := ""

	for i := 0; i < len(args); i++ {
		if args[i] == "--user" {
			if i+1 >= len(args) {
				fmt.Println("Error: --user requires a username")
				fmt.Println("Usage: siggy sign --user <user> <file>")
				return
			}
			user = args[i+1]
			i++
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

func verifyCmd(args []string) {
	user := "default"
	file := ""
	sigfile := ""

	for i := 0; i < len(args); i++ {
		if args[i] == "--user" {
			if i+1 >= len(args) {
				fmt.Println("Error: --user requires a username")
				fmt.Println("Usage: siggy verify --user <user> <file> <signature>")
				return
			}
			user = args[i+1]
			i++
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

func signFile(user, filename string) {
	data, err := os.ReadFile(filename)
	if err != nil {
		panic(fmt.Sprintf("Failed to read file: %v", err))
	}

	priv := loadPrivateKey(user)
	hash := sha256.Sum256(data)
	sigBytes, err := rsa.SignPSS(rand.Reader, priv, crypto.SHA256, hash[:], nil)
	if err != nil {
		panic(fmt.Sprintf("Failed to sign: %v", err))
	}

	b64 := base64.StdEncoding.EncodeToString(sigBytes)
	outfile := filename + "." + user + ".sig"

	if err := os.WriteFile(outfile, []byte(b64), 0644); err != nil {
		panic(fmt.Sprintf("Failed to write signature file: %v", err))
	}

	fmt.Println("Signed:", outfile)
}

func verifyFile(user, filename, sigfile string) {
	data, err := os.ReadFile(filename)
	if err != nil {
		panic(fmt.Sprintf("Failed to read file: %v", err))
	}

	b64, err := os.ReadFile(sigfile)
	if err != nil {
		panic(fmt.Sprintf("Failed to read signature file: %v", err))
	}

	sigBytes, err := base64.StdEncoding.DecodeString(strings.TrimSpace(string(b64)))
	if err != nil {
		panic("Invalid Base64 signature")
	}

	pub := loadPublicKey(user)
	hash := sha256.Sum256(data)
	err = rsa.VerifyPSS(pub, crypto.SHA256, hash[:], sigBytes, nil)
	if err == nil {
		fmt.Println("VALID signature for user:", user)
	} else {
		fmt.Println("INVALID signature")
	}
}
