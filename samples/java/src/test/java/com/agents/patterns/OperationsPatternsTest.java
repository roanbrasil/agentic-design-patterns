package com.agents.patterns;

import com.agents.patterns.operations.AiGateway;
import com.agents.patterns.operations.DeclarativeGenerativeUi;
import com.agents.patterns.operations.DeclarativeGenerativeUi.UiComponent;
import com.agents.patterns.operations.GoalSettingMonitoring;
import com.agents.patterns.operations.GoalSettingMonitoring.Goal;
import com.agents.patterns.operations.GoalSettingMonitoring.GoalStatus;
import com.agents.patterns.operations.HumanInTheLoop;
import com.agents.patterns.operations.HumanInTheLoop.ActionProposal;
import com.agents.patterns.operations.HumanInTheLoop.ApprovalDecision;
import com.agents.patterns.operations.HumanInTheLoop.ApprovalStatus;
import com.agents.patterns.operations.HumanInTheLoop.RiskLevel;
import com.agents.patterns.operations.PolicyAsCodeGovernance;
import com.agents.patterns.operations.PolicyAsCodeGovernance.ActionContext;
import com.agents.patterns.operations.PolicyAsCodeGovernance.AuditEntry;
import com.agents.patterns.operations.PolicyAsCodeGovernance.PolicyRule;
import com.agents.patterns.operations.Prioritization;
import com.agents.patterns.operations.Prioritization.PrioritizedTask;
import com.agents.patterns.operations.ResourceAwareOptimization;
import com.agents.patterns.operations.ResourceAwareOptimization.ModelTier;
import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class OperationsPatternsTest {

    @Test
    void humanInTheLoop_autoApprovesLowRiskAndGatesHighRisk() {
        HumanInTheLoop hitl = new HumanInTheLoop(proposal ->
                proposal.description().contains("delete")
                        ? new ApprovalDecision(false, "sec-ops", "Destructive action denied")
                        : new ApprovalDecision(true, "lead-eng", "Verified safe"));

        var low = hitl.submit(new ActionProposal("a1", "read metrics", RiskLevel.LOW), () -> "ok");
        var highDenied = hitl.submit(new ActionProposal("a2", "delete prod db", RiskLevel.HIGH), () -> "wiped");
        var medApproved = hitl.submit(new ActionProposal("a3", "restart worker", RiskLevel.MEDIUM), () -> "restarted");

        assertThat(low.status()).isEqualTo(ApprovalStatus.AUTO_APPROVED);
        assertThat(highDenied.status()).isEqualTo(ApprovalStatus.REJECTED);
        assertThat(highDenied.result()).isNull();
        assertThat(medApproved.status()).isEqualTo(ApprovalStatus.HUMAN_APPROVED);
        assertThat(hitl.getAuditTrail()).hasSize(3);
    }

    @Test
    void resourceAwareOptimization_picksCheapestCapableTierWithinBudget() {
        ResourceAwareOptimization optimizer = new ResourceAwareOptimization(List.of(
                new ModelTier("nano", 3, 0.01, 80),
                new ModelTier("standard", 7, 0.05, 250),
                new ModelTier("frontier", 10, 0.25, 900)
        ), 0.30);

        assertThat(optimizer.route(2).selectedModel()).isEqualTo("nano");
        assertThat(optimizer.route(9).selectedModel()).isEqualTo("frontier");
        // Remaining budget is 0.04, so complexity 9 degrades to affordable nano tier
        assertThat(optimizer.route(9).selectedModel()).isEqualTo("nano");
    }

    @Test
    void goalSettingMonitoring_tracksProgressDetectsStallAndAchievement() {
        GoalSettingMonitoring monitor = new GoalSettingMonitoring();
        monitor.registerGoal(new Goal("g1", "Resolve 100 tickets", 100.0, 10.0));

        assertThat(monitor.recordProgress("g1", 30.0).status()).isEqualTo(GoalStatus.ON_TRACK);
        assertThat(monitor.recordProgress("g1", 35.0).status()).isEqualTo(GoalStatus.AT_RISK);
        assertThat(monitor.recordProgress("g1", 100.0).status()).isEqualTo(GoalStatus.ACHIEVED);
    }

    @Test
    void prioritization_ranksByWsjfAndAppliesAging() {
        Prioritization scheduler = new Prioritization(2.0);
        scheduler.enqueue(new PrioritizedTask("t-big", "Big refactor", 5, 5, 10, 0));
        scheduler.enqueue(new PrioritizedTask("t-quick", "Hotfix", 8, 8, 2, 0));

        PrioritizedTask first = scheduler.dequeueNext();
        assertThat(first.id()).isEqualTo("t-quick");
        assertThat(scheduler.rankedTasks().get(0).waitCycles()).isEqualTo(1);
    }

    @Test
    void aiGateway_handlesFailoverCachingAndTenantRateLimiting() {
        AiGateway gateway = new AiGateway(2);
        gateway.registerProvider("primary", prompt -> { throw new RuntimeException("503 Unavailable"); });
        gateway.registerProvider("backup", prompt -> "backup-answer:" + prompt);

        AiGateway.GatewayResponse first = gateway.complete("tenant-a", "hello");
        assertThat(first.providerUsed()).isEqualTo("backup");
        assertThat(first.fromCache()).isFalse();

        AiGateway.GatewayResponse second = gateway.complete("tenant-a", "hello");
        assertThat(second.fromCache()).isTrue();
        assertThat(second.content()).isEqualTo("backup-answer:hello");

        assertThatThrownBy(() -> gateway.complete("tenant-a", "another"))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("Rate limit exceeded");
    }

    @Test
    void policyAsCodeGovernance_enforcesRulesAndMaintainsTamperEvidentHashChain() {
        PolicyAsCodeGovernance gov = new PolicyAsCodeGovernance();
        gov.addRule(new PolicyRule("deny-prod-drop", true,
                ctx -> ctx.action().equals("DROP") && ctx.resource().startsWith("prod:")));

        Instant t1 = Instant.parse("2026-01-01T00:00:00Z");
        AuditEntry e1 = gov.evaluate(new ActionContext("agent-1", "SELECT", "prod:users"), t1);
        AuditEntry e2 = gov.evaluate(new ActionContext("agent-1", "DROP", "prod:users"), t1.plusSeconds(5));

        assertThat(e1.allowed()).isTrue();
        assertThat(e2.allowed()).isFalse();
        assertThat(e2.matchedRule()).isEqualTo("deny-prod-drop");
        assertThat(PolicyAsCodeGovernance.verifyAuditChain(gov.getAuditLog())).isTrue();

        // Tamper with an entry and verify chain integrity check fails
        List<AuditEntry> tampered = new ArrayList<>(gov.getAuditLog());
        tampered.set(0, new AuditEntry(
                e1.sequence(), e1.timestamp(), "attacker", e1.action(),
                e1.resource(), e1.allowed(), e1.matchedRule(), e1.previousHash(), e1.entryHash()));
        assertThat(PolicyAsCodeGovernance.verifyAuditChain(tampered)).isFalse();
    }

    @Test
    void declarativeGenerativeUi_validatesSafeTreesAndBlocksScriptsOrUnknownTypes() {
        DeclarativeGenerativeUi ui = new DeclarativeGenerativeUi();
        UiComponent card = ui.createCard("Status", "All systems nominal", "Refresh");
        assertThat(ui.validate(card).valid()).isTrue();

        UiComponent unsafe = new UiComponent("iframe", Map.of("src", "javascript:alert(1)"), List.of());
        DeclarativeGenerativeUi.ValidationResult result = ui.validate(unsafe);
        assertThat(result.valid()).isFalse();
        assertThat(result.errors()).hasSize(2);
    }
}
