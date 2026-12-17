# Agentic Domain-Driven Design (ADDD)

**Choose a path**

- Designing an agent? Start with [strategic design](strategic-design.md), [event storming](event-storming.md) and the [workshop workbook](workbook.md).
- Integrating a runtime? Try the [executable harness](harness.md) and compare [framework adapters](frameworks.md).
- Building a service? Read [typed contracts](contracts.md), [autonomy](autonomy.md), [memory boundaries](memory.md) and [recovery](recovery.md).
- Testing a change? Try the [refund walkthrough](refunds.md), [SQLite reservation lab](inventory-lab.md) and [autonomy replay lab](evaluation-lab.md).

All three examples run offline. The reservation and replay labs use deterministic commands to isolate the domain behavior from model quality.

## The design question

Who can promise a customer a refund? A support agent may understand the complaint. Payments owns the balance. Risk owns the assessment. The distinction matters when an agent reads a plausible instruction to issue money immediately.

ADDD is a proposed extension to this repository's [Agent-Driven Design](../agent-driven-design/README.md) methodology. ADD divides work between model and harness. ADDD assigns the authority to make a business decision, defines the information that may cross a boundary and specifies how to verify the resulting state.

## Strategic design

A bounded context is the boundary within which a business term has one agreed meaning. Draw these boundaries with domain experts before assigning agents. One context can host several agents or none. A context does not require a separate microservice.

| Context | Owner | Meaning of approval | Public language |
| --- | --- | --- | --- |
| Support | Customer care | Eligible to submit a request | CaseOpened, RequestRefund |
| Risk | Risk operations | Risk assessment completed | AssessRisk, RiskAssessed |
| Payments | Treasury | A particular payment may be refunded for a specific amount | RefundRequested, RefundSettled |

Support depends on a published contract from Payments. An adapter translates customer language into integer cents and a payment identifier. Neither a risk score nor a chat transcript is an authorization.

## Tactical design

| Element | Responsibility |
| --- | --- |
| Domain agent | Interpret ambiguous evidence, name uncertainties and propose a typed command |
| Harness | Attach authenticated identity, constrain tools, enforce budgets and request review |
| Aggregate | Check invariants and decide state transitions using authoritative facts |
| Repository | Persist aggregate versions and reject conflicting writes |
| Domain event | Record an accepted business fact once it has occurred |
| Scoped memory | Retain permitted context for reasoning with source, expiry and tenant boundaries |

Start with [a workshop](event-storming.md), follow [one refund end to end](refunds.md), then run [boundary evaluations](operations.md). Use a conventional workflow for deterministic processing that needs no interpretation. Add agents only where ambiguity justifies them.

## Three ways to apply AI

- **AI Native.** A case worker interprets an incomplete complaint and asks for missing information before proposing a refund.
- **AI Enhanced.** A reviewer sees a summary with references to original evidence and decides on the exact request.
- **AI Frontier.** A sandbox proposes new boundaries from recurring escalations. Replay historical cases, compare outcomes and require owner sign-off before changing contracts.
