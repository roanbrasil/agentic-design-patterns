package com.agents.patterns;

import com.agents.patterns.security.CryptographicAttestation;
import com.agents.patterns.security.CryptographicAttestation.Attestation;
import com.agents.patterns.security.DelegatedIdentity;
import com.agents.patterns.security.DelegatedIdentity.DelegatedToken;
import com.agents.patterns.security.ExecutionSandbox;
import com.agents.patterns.security.ExecutionSandbox.SandboxPolicy;
import com.agents.patterns.security.LayeredGuardrails;
import com.agents.patterns.security.LayeredGuardrails.LayerDecision;
import org.junit.jupiter.api.Test;

import java.time.Duration;
import java.time.Instant;
import java.util.Set;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class SecurityExtendedPatternsTest {

    @Test
    void delegatedIdentity_attenuatesScopesAndPreventsEscalation() {
        DelegatedIdentity identity = new DelegatedIdentity(2);
        Instant now = Instant.parse("2026-01-01T00:00:00Z");
        DelegatedToken root = identity.issueRootToken(
                "user-alice", Set.of("read:docs", "write:docs"), now.plusSeconds(300));

        DelegatedToken child = identity.delegate(
                root, "sub-agent-1", Set.of("read:docs", "admin:delete"), now.plusSeconds(600), now);

        assertThat(child.scopes()).containsExactly("read:docs");
        assertThat(child.hasScope("admin:delete", now)).isFalse();
        assertThat(child.expiresAt()).isEqualTo(root.expiresAt());
        assertThat(child.delegationChain()).containsExactly("user-alice", "sub-agent-1");

        assertThatThrownBy(() -> identity.delegate(
                root, "sub-agent-2", Set.of("read:docs"), now.plusSeconds(10), now.plusSeconds(400)))
                .isInstanceOf(SecurityException.class)
                .hasMessageContaining("expired");
    }

    @Test
    void executionSandbox_blocksDisallowedCommandsAndEnforcesOutputLimitAndTimeout() {
        ExecutionSandbox sandbox = new ExecutionSandbox(
                new SandboxPolicy(Set.of("echo", "slow"), Duration.ofMillis(100), 10));

        ExecutionSandbox.SandboxResult denied = sandbox.run("rm", () -> "deleted");
        assertThat(denied.allowed()).isFalse();
        assertThat(denied.denialReason()).contains("not permitted");

        ExecutionSandbox.SandboxResult truncated = sandbox.run("echo", () -> "0123456789ABCDEF");
        assertThat(truncated.allowed()).isTrue();
        assertThat(truncated.output()).isEqualTo("0123456789...[TRUNCATED]");

        ExecutionSandbox.SandboxResult timedOut = sandbox.run("slow", () -> {
            Thread.sleep(500);
            return "done";
        });
        assertThat(timedOut.timedOut()).isTrue();
    }

    @Test
    void cryptographicAttestation_verifiesValidSignatureAndRejectsTamperingOrReplay() {
        CryptographicAttestation attester = new CryptographicAttestation("super-secret-signing-key");
        Instant now = Instant.parse("2026-01-01T12:00:00Z");

        Attestation valid = attester.attest("billing-agent", "transfer:100", "nonce-1", now);
        assertThat(attester.verify(valid)).isTrue();
        // Replay with same nonce must fail
        assertThat(attester.verify(valid)).isFalse();

        Attestation tampered = new Attestation(
                valid.agentId(), "transfer:999999", "nonce-2", valid.issuedAt(), valid.signatureBase64());
        assertThat(attester.verify(tampered)).isFalse();
    }

    @Test
    void layeredGuardrails_shortCircuitsOnBlockingLayerAndRecordsTrace() {
        LayeredGuardrails guardrails = new LayeredGuardrails()
                .addLayer("length-check", s -> s.length() <= 100
                        ? LayerDecision.allow() : LayerDecision.block("Too long"))
                .addLayer("pii-check", s -> s.contains("SSN:")
                        ? LayerDecision.block("PII detected") : LayerDecision.allow())
                .addLayer("policy-check", s -> LayerDecision.allow());

        LayeredGuardrails.GuardrailResult blocked = guardrails.evaluate("Customer SSN: 123-45-6789");
        assertThat(blocked.allowed()).isFalse();
        assertThat(blocked.blockedByLayer()).isEqualTo("pii-check");
        assertThat(blocked.evaluatedLayers()).containsExactly("length-check", "pii-check");

        LayeredGuardrails.GuardrailResult allowed = guardrails.evaluate("Safe customer request");
        assertThat(allowed.allowed()).isTrue();
        assertThat(allowed.evaluatedLayers()).containsExactly("length-check", "pii-check", "policy-check");
    }
}
