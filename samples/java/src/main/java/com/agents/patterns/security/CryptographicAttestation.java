package com.agents.patterns.security;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.Base64;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Pattern: Cryptographic Attestation
 * Signs agent outputs and tool-call claims with HMAC-SHA256 and verifies
 * authenticity using constant-time comparison plus nonce replay protection.
 */
public class CryptographicAttestation {

    private static final String HMAC_ALGORITHM = "HmacSHA256";

    public record Attestation(
            String agentId,
            String payload,
            String nonce,
            Instant issuedAt,
            String signatureBase64) {}

    private final byte[] secretKey;
    private final Set<String> seenNonces = ConcurrentHashMap.newKeySet();

    public CryptographicAttestation(String secret) {
        if (secret == null || secret.isBlank()) {
            throw new IllegalArgumentException("secret must not be blank");
        }
        this.secretKey = secret.getBytes(StandardCharsets.UTF_8);
    }

    public Attestation attest(String agentId, String payload, String nonce, Instant issuedAt) {
        String canonical = canonicalize(agentId, payload, nonce, issuedAt);
        String signature = computeHmacBase64(canonical);
        return new Attestation(agentId, payload, nonce, issuedAt, signature);
    }

    /**
     * Verifies signature integrity using constant-time comparison and rejects replayed nonces.
     */
    public boolean verify(Attestation attestation) {
        if (!seenNonces.add(attestation.nonce())) {
            return false;
        }
        String canonical = canonicalize(
                attestation.agentId(),
                attestation.payload(),
                attestation.nonce(),
                attestation.issuedAt());
        byte[] expected = computeHmacBytes(canonical);
        byte[] actual;
        try {
            actual = Base64.getDecoder().decode(attestation.signatureBase64());
        } catch (IllegalArgumentException e) {
            return false;
        }
        return MessageDigest.isEqual(expected, actual);
    }

    private String canonicalize(String agentId, String payload, String nonce, Instant issuedAt) {
        return agentId + "|" + nonce + "|" + issuedAt.toEpochMilli() + "|" + payload;
    }

    private String computeHmacBase64(String data) {
        return Base64.getEncoder().encodeToString(computeHmacBytes(data));
    }

    private byte[] computeHmacBytes(String data) {
        try {
            Mac mac = Mac.getInstance(HMAC_ALGORITHM);
            mac.init(new SecretKeySpec(secretKey, HMAC_ALGORITHM));
            return mac.doFinal(data.getBytes(StandardCharsets.UTF_8));
        } catch (GeneralSecurityException e) {
            throw new IllegalStateException("Failed to compute HMAC-SHA256", e);
        }
    }
}
