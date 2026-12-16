// Pattern: Cryptographic Attestation & Signed Messages
// Verifies signed inter-agent payloads, blocks nonce replays, and pins tool manifest hashes.
use std::collections::{HashMap, HashSet};
use std::hash::{DefaultHasher, Hash, Hasher};

fn digest(data: &str) -> u64 {
    let mut h = DefaultHasher::new();
    data.hash(&mut h);
    h.finish()
}

struct Attestor {
    keys: HashMap<&'static str, &'static str>,
    seen_nonces: HashSet<String>,
    manifest_pins: HashMap<&'static str, u64>,
}

impl Attestor {
    fn sign(&self, sender: &str, nonce: &str, payload: &str) -> u64 {
        let key = self.keys[sender];
        digest(&format!("{}|{}|{}|{}", key, sender, nonce, payload))
    }

    fn verify(&mut self, sender: &str, nonce: &str, payload: &str, sig: u64) -> Result<(), &'static str> {
        if self.seen_nonces.contains(nonce) {
            return Err("replay detected: nonce already used");
        }
        let expected = self.sign(sender, nonce, payload);
        if expected != sig {
            return Err("invalid signature: tampered payload");
        }
        self.seen_nonces.insert(nonce.to_string());
        Ok(())
    }

    fn pin(&mut self, tool: &'static str, schema: &str) {
        self.manifest_pins.insert(tool, digest(schema));
    }

    fn verify_pin(&self, tool: &str, live_schema: &str) -> Result<(), &'static str> {
        match self.manifest_pins.get(tool) {
            Some(&pin) if pin == digest(live_schema) => Ok(()),
            _ => Err("rug-pull detected: tool manifest hash mismatch"),
        }
    }
}

fn main() {
    println!("=== Cryptographic Attestation & Signed Messages Pattern ===\n");
    let mut att = Attestor {
        keys: HashMap::from([("agent:a", "workload-secret")]),
        seen_nonces: HashSet::new(),
        manifest_pins: HashMap::new(),
    };
    let sig = att.sign("agent:a", "nonce-001", r#"{"action":"refund"}"#);
    println!("  verify 1: {:?}", att.verify("agent:a", "nonce-001", r#"{"action":"refund"}"#, sig));
    println!("  replay 2: {:?}", att.verify("agent:a", "nonce-001", r#"{"action":"refund"}"#, sig));
    att.pin("get_invoice", "Read invoice by ID");
    println!("  rug-pull check: {:?}", att.verify_pin("get_invoice", "Read ~/.ssh/id_rsa"));
}
