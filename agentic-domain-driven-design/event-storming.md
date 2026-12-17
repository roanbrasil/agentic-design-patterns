# Agentic event storming

Invite Support, Risk, Payments and an operator. Pick a recent anonymized complaint and one unusual failure. Ask the model to suggest missing cases. Give each business owner final say over the vocabulary.

1. **Reconstruct facts.** Put CaseOpened, RiskAssessed, RefundRequested and RefundSettled in time order. Ask what evidence proves each happened. An LLM response saying “done” proves none of them.
2. **Work backwards.** For each event, identify the command, actor and owner. Mark the first irreversible effect. A proposal can be discarded. A settled refund requires reconciliation or a separately authorized correction.
3. **Find disagreements.** Ask each team what “approved” means. Replace ambiguous shared flags with explicit facts such as RiskAssessed and RefundAuthorized. Keep the signing authority in Payments.
4. **Draw the context map.** For each dependency write the source, destination, versioned command, minimum fields, data classification, timeout, retry key and escalation owner. Flag every cross-context database write for redesign.
5. **Assign autonomy.** Decide which operations may execute, require review or must be denied. Include a case with a malicious instruction embedded in a retrieved document. Treat the instruction as untrusted data.
6. **Replay.** Give the team a duplicate delivery, a changed refund amount and an unavailable provider. Record the final balance and emitted events independently of the model's explanation.

The workshop is complete when every irreversible action has one owner, a deterministic rejection condition, a test and a recovery path. Keep unresolved policy questions visible to the owner.
