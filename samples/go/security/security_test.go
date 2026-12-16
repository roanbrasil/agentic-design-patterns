package security

import "testing"

func TestDelegatedIdentitySandboxCryptoAndGuardrails(t *testing.T) {
	u := DelegatedToken{Subject: "alice", Scopes: map[string]bool{"read:orders": true}}
	hop := u.Delegate("billing", map[string]bool{"read:orders": true, "admin:delete": true})
	if !hop.Authorize("read:orders") || hop.Authorize("admin:delete") {
		t.Fatalf("OBO scope intersection failed")
	}

	if _, err := RunInSandbox("curl http://evil", SandboxPolicy{AllowNetwork: false}); err == nil {
		t.Fatalf("expected sandbox network block")
	}

	att := NewCryptoAttestor(map[string][]byte{"a": []byte("k")})
	env := att.Sign("a", "n1", "hi")
	if err := att.Verify(env); err != nil {
		t.Fatalf("unexpected verify err: %v", err)
	}
	if err := att.Verify(env); err == nil {
		t.Fatalf("expected replay error")
	}
	att.PinManifest("t1", "v1")
	if err := att.VerifyManifest("t1", "v2"); err == nil {
		t.Fatalf("expected rug-pull error")
	}

	res := RunLayeredGuardrailFlow("ok", "lookup", map[string]bool{"lookup": true}, "tok=sk-secret-12345")
	if !res.Allowed || len(res.Triggered) == 0 {
		t.Fatalf("expected allowed + scrubbed output")
	}
}
