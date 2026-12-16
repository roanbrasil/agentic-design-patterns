package main

import (
	"aip-samples/cognitive"
	"aip-samples/context"
	"aip-samples/coordination"
	"aip-samples/discovery"
	"aip-samples/evaluation"
	"aip-samples/implementation"
	"aip-samples/messaging"
	"aip-samples/operations"
	"aip-samples/resilience"
	"aip-samples/routing"
	"aip-samples/security"
	"fmt"
)

func sep() {
	fmt.Println("---")
}

func main() {
	fmt.Println("Agents Integration Patterns — Go Samples")
	fmt.Println("=========================================")
	fmt.Println()

	// Messaging
	messaging.RunDirectMessage()
	sep()
	messaging.RunBroadcastMessage()
	sep()
	messaging.RunBlackboard()
	sep()

	// Discovery
	discovery.RunAgentCardRegistry()
	sep()
	discovery.RunAgentProxy()
	sep()
	discovery.RunBroker()
	sep()

	// Context
	context.RunContextInjection()
	sep()
	context.RunToolProvider()
	sep()
	context.RunContextCompaction()
	sep()
	context.RunProgressiveSkillDisclosure()
	sep()

	// Routing
	routing.RunContentBasedRouter()
	sep()
	routing.RunScatterGather()
	sep()
	routing.RunPipeline()
	sep()

	// Coordination
	coordination.RunOrchestrator()
	sep()
	coordination.RunSupervisedDelegation()
	sep()
	coordination.RunChoreography()
	sep()
	coordination.RunPeerToPeerDelegation()
	sep()
	coordination.RunMediator()
	sep()
	coordination.RunGroupChat()
	sep()
	coordination.RunSaga()
	sep()
	coordination.RunMagentic()
	sep()
	coordination.RunAgentAsATool()
	sep()

	// Resilience
	resilience.RunCircuitBreaker()
	sep()
	resilience.RunDeadLetterAgent()
	sep()
	resilience.RunCheckpointResume()
	sep()

	// Implementation
	implementation.RunIdempotentAgent()
	sep()
	implementation.RunExceptionHandlerChain()
	sep()
	implementation.RunInterceptorPipeline()
	sep()

	// Security
	security.RunLeastPrivilegeToolScope()
	sep()
	security.RunTrustBoundary()
	sep()
	security.RunPromptFirewall()
	sep()
	security.RunDelegatedIdentity()
	sep()
	security.RunExecutionSandbox()
	sep()
	security.RunCryptographicAttestation()
	sep()
	security.RunLayeredGuardrails()
	sep()

	// Evaluation
	evaluation.RunLLMAsJudge()
	sep()
	evaluation.RunEnsembleJudge()
	sep()
	evaluation.RunReflectionLoop()
	sep()
	evaluation.RunTrajectoryRedTeamEval()
	sep()

	// Cognitive
	cognitive.RunPlanning()
	sep()
	cognitive.RunReasoningTechniques()
	sep()
	cognitive.RunLearningAdaptation()
	sep()
	cognitive.RunExplorationDiscovery()
	sep()

	// Operations & Governance
	operations.RunHumanInTheLoop()
	sep()
	operations.RunResourceAwareOptimization()
	sep()
	operations.RunGoalSettingMonitoring()
	sep()
	operations.RunPrioritization()
	sep()
	operations.RunAIGateway()
	sep()
	operations.RunPolicyAsCodeGovernance()
	sep()
	operations.RunDeclarativeGenerativeUI()
}
