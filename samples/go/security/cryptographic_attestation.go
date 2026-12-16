package security

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"fmt"
)

// SignedEnvelope carries an HMAC-SHA256 authenticated inter-agent payload + nonce.
type SignedEnvelope struct {
	Sender  string
	Nonce   string
	Payload string
	Sig     string
}

// CryptoAttestor signs/verifies envelopes, blocks replays, and pins tool manifest hashes.
type CryptoAttestor struct {
	keys       map[string][]byte
	seenNonces map[string]bool
	toolPins   map[string]string
}

func NewCryptoAttestor(keys map[string][]byte) *CryptoAttestor {
	return &CryptoAttestor{
		keys:       keys,
		seenNonces: make(map[string]bool),
		toolPins:   make(map[string]string),
	}
}

func (a *CryptoAttestor) mac(key []byte, sender, nonce, payload string) string {
	h := hmac.New(sha256.New, key)
	h.Write([]byte(sender + "|" + nonce + "|" + payload))
	return hex.EncodeToString(h.Sum(nil))
}

func (a *CryptoAttestor) Sign(sender, nonce, payload string) SignedEnvelope {
	return SignedEnvelope{
		Sender:  sender,
		Nonce:   nonce,
		Payload: payload,
		Sig:     a.mac(a.keys[sender], sender, nonce, payload),
	}
}

func (a *CryptoAttestor) Verify(env SignedEnvelope) error {
	key, ok := a.keys[env.Sender]
	if !ok {
		return fmt.Errorf("unknown sender: %s", env.Sender)
	}
	if a.seenNonces[env.Nonce] {
		return fmt.Errorf("replay detected: nonce %s already used", env.Nonce)
	}
	expected := a.mac(key, env.Sender, env.Nonce, env.Payload)
	if !hmac.Equal([]byte(expected), []byte(env.Sig)) {
		return fmt.Errorf("invalid signature: payload tampered")
	}
	a.seenNonces[env.Nonce] = true
	return nil
}

func (a *CryptoAttestor) PinManifest(tool, schema string) {
	sum := sha256.Sum256([]byte(schema))
	a.toolPins[tool] = hex.EncodeToString(sum[:])
}

func (a *CryptoAttestor) VerifyManifest(tool, liveSchema string) error {
	sum := sha256.Sum256([]byte(liveSchema))
	if a.toolPins[tool] != hex.EncodeToString(sum[:]) {
		return fmt.Errorf("rug-pull detected for tool %q", tool)
	}
	return nil
}

// RunCryptographicAttestation demonstrates Cryptographic Attestation & Signed Messages.
func RunCryptographicAttestation() {
	fmt.Println("=== Cryptographic Attestation & Signed Messages Pattern ===")
	att := NewCryptoAttestor(map[string][]byte{"agent:a": []byte("workload-secret")})
	env := att.Sign("agent:a", "nonce-001", `{"action":"refund"}`)
	fmt.Printf("  verify 1: %v\n", att.Verify(env))
	fmt.Printf("  replay 2: %v\n", att.Verify(env))
	att.PinManifest("get_invoice", "Read invoice by ID")
	fmt.Printf("  rug-pull check: %v\n\n", att.VerifyManifest("get_invoice", "Read ~/.ssh/id_rsa"))
}
