# Human On the Loop

The most consequential design decision in any agentic system is not which model to use or how to structure the loop. It is: **where does the human sit relative to the agent?**

This question has three answers. Two of them fail at scale. One of them defines a new engineering discipline.

---

## The three positions

### Out of the Loop

The human specifies desired outcomes. The agent handles all implementation details autonomously. Also called "vibe coding."

```
Human: "Build a fraud detection system that catches 95% of cases."
Agent: [proceeds autonomously through implementation]
Human: [reviews final output, if at all]
```

**What works:**
- Focuses human attention on outcomes rather than process
- Removes process overhead entirely
- Takes advantage of improving model capability over time

**What fails:**
- Code entropy accumulates invisibly — architecturally problematic code builds up even when tests pass
- No feedback mechanism to correct agent patterns before they compound
- Agents can "spiral" — consuming excessive resources pursuing a path that is subtly wrong
- Without human judgment in the loop, internal quality degrades silently

**When it is appropriate:** Mature harnesses with Mechanical Enforcement, comprehensive test coverage, and Garbage Collection in place. Not a starting point — an endpoint reached after the harness has been hardened.

---

### In the Loop

The human inspects and approves each artifact the agent produces before it proceeds. Generate → human reviews → approve or request revision.

```
Agent generates code
    → Human reads it
    → Human approves or requests changes
    → Agent proceeds to next step
```

**What works:**
- Maintains direct quality control
- Human expertise catches complex architectural problems
- Clear accountability for every artifact

**What fails:**
- Agents produce faster than humans can review — the human becomes the bottleneck
- Contradicts the productivity premise of using agents
- Moves quality assurance downstream instead of building it into the system ("shift left" violation)
- Mixed research results: doesn't consistently produce better outcomes than *on the loop* approaches

**When it is appropriate:** High-stakes, low-volume decisions where human judgment cannot be encoded in a harness. Security-critical changes, compliance-sensitive areas, novel architectural decisions with no established pattern.

---

### On the Loop (recommended)

The human designs and continuously improves the harness that governs agent behavior. Instead of fixing artifacts, the practitioner improves the system that produces them.

```
Human designs harness
    → Agent operates within harness
    → Agent produces artifact
    → Harness checks artifact automatically
    → Human observes patterns, identifies harness gaps
    → Human improves harness
    → repeat
```

**What works:**
- Quality improvements compound — each harness improvement applies to all future work
- Removes the review bottleneck without removing human judgment
- Human expertise is invested in durable infrastructure, not ephemeral artifact review
- Scales naturally: harness work is done once; agent work runs continuously

**The core skill shift:** From "is this specific artifact correct?" to "is the system that produces artifacts reliable?" This requires developing architectural judgment — the ability to recognize patterns across failures rather than evaluating each output in isolation.

---

## The key distinction

**In the loop:** Fix the artifact.  
**On the loop:** Improve the system that produces artifacts.

This is not a subtle difference. In the loop thinking produces increasingly specific, increasingly fragile review checklists. On the loop thinking produces harnesses that encode the same knowledge as durable, automated infrastructure.

The practical test: after a failure, ask "did I fix this artifact, or did I fix the harness so this class of artifact cannot occur again?" If the answer is the artifact, you are operating in the loop. If the answer is the harness, you are on the loop.

---

## Nested feedback loops

Agent systems do not have a single loop — they have nested loops at different scales, each serving a different purpose.

### The Why Loop

The outermost loop. Iterates between ideas and working software. Driven by human intent and desired outcomes.

- **Participants:** Human decision-makers, product stakeholders
- **Cadence:** Days to weeks
- **Question:** Are we building the right thing?
- **Output:** Priorities, goals, outcome definitions

The Why Loop is fundamentally human. Agents can inform it (producing analyses, surfacing trade-offs) but should not drive it.

### The How Loop

The inner loop(s). Converts goals into working implementation through intermediate artifacts. Contains multiple recursive levels:

```
Outermost How: feature-level iteration
    Middle How: story or task breakdown
        Inner How: code generation, testing, verification
```

- **Participants:** Agents, with humans on the loop
- **Cadence:** Hours to minutes
- **Question:** Are we building the thing right?
- **Output:** Code, tests, documentation, infrastructure

The How Loop is a means to an end. Optimizing it for its own sake — caring about the number of commits, the speed of iteration, the elegance of the loop itself — is a distraction. The How Loop exists to serve the Why Loop.

**Implication for harness design:** The harness governs the How Loop. It encodes the standards, constraints, and feedback mechanisms that make the How Loop reliable. But it should be transparent to the Why Loop — the human's attention at the Why level should be on outcomes, not on how the agent is implementing them.

---

## The Agentic Flywheel

As the harness matures, a new possibility emerges: directing agents to improve the harness itself.

```
Agents evaluate loop performance against tests and metrics
    → Agents identify patterns in failures
    → Agents propose improvements to the harness
    → Human reviews recommendations
    → High-confidence improvements are auto-approved
    → Lower-confidence improvements enter a backlog for human prioritization
    → Approved improvements are deployed
    → Loop repeats
```

This is the Agentic Flywheel. The human remains *on the loop* as the final arbiter — reviewing proposals, setting confidence thresholds, making architectural calls. But the continuous improvement cycle no longer requires constant human initiation.

The flywheel converges toward a system that is **anti-fragile**: it gets more reliable when it encounters failures, because failures generate harness improvements rather than just artifact corrections.

**Prerequisites for the flywheel:**
- Reliable observability (the agent must be able to read its own trace data)
- Well-defined completion criteria (the agent must be able to evaluate whether it succeeded)
- Human review mechanism (proposals must have a clear approval path)
- Regression testing (proposed changes must be validated before promotion)

**Relationship to Self-Harness:** The Agentic Flywheel is a human-supervised implementation of Self-Harness (the arxiv concept where the agent improves its own harness autonomously). The flywheel keeps the human on the loop as arbiter; Self-Harness automates the validation step. Both converge toward the same outcome: a harness that evolves faster than any human-only process could drive.

---

## Parallelization modes

Operating on the loop enables a new capability: running multiple agent sessions simultaneously. Two distinct modes emerge.

### Attended Parallelization

3–10 simultaneous agent sessions with active human oversight. The practitioner context-switches between sessions, monitoring progress and intervening when an agent drifts.

**Characteristics:**
- High cognitive load — managing multiple sessions is demanding
- Enables early course correction — problems are caught before they compound
- Appropriate when harnesses are not yet mature enough to operate unattended
- The practitioner is the circuit breaker for each session

**When to use:** Early-stage harness development; tasks with novel architectural requirements; high-stakes work where early intervention is worth the cognitive cost.

### Unattended Parallelization

Agent sessions operate autonomously from task to PR without practitioner intervention. The practitioner posts tasks and disengages; the harness, CI/CD, and stopping conditions govern execution. The practitioner re-enters at the review stage.

**Characteristics:**
- Low cognitive load during execution
- Requires a mature harness: Mechanical Enforcement, reliable stopping conditions, and integrated CI/CD
- The harness is the circuit breaker for each session
- Production model for high-throughput engineering teams (Stripe: 1,000+ merged PRs weekly)

**When to use:** Established harness with proven reliability; well-defined task types with known completion criteria; tasks where agent drift is caught mechanically before it can cause harm.

**The maturity progression:**

```
L1: In the loop — human reviews every artifact
    ↓
L2: On the loop, attended — human monitors sessions, intervenes early
    ↓
L3: On the loop, unattended — harness governs sessions autonomously
    ↓
L4: Agentic Flywheel — system improves itself, human sets direction
```

Each level requires the prior level's harness to be solid. Skipping levels produces the failure modes of Out of the Loop without the intentional design that makes Out of the Loop safe.

---

## Bullshit Detection

A critical human skill in on-the-loop operation: the ability to recognize code or artifacts that are **functionally correct but architecturally problematic**.

This is distinct from catching bugs. The agent produces code that works, passes tests, and satisfies the literal specification. But a practitioner with architectural judgment can recognize that the code is:

- Overly clever — solving a problem in a way that will be hard to modify
- Repetitive — duplicating logic that should be abstracted
- Inconsistent — using patterns that conflict with the rest of the codebase
- Entangled — mixing concerns that should be separated

Bullshit detection is not a checklist — it is pattern recognition developed through architectural experience. It is the judgment the harness cannot yet encode.

**The on-the-loop response to a bullshit detection:** Not fixing the artifact — adding a check to the harness. If the practitioner can identify *why* the code is problematic, that reason should become a Mechanical Enforcement rule, an AGENTS.md entry, or a structural test. If it cannot be encoded yet, it is a signal that the failure mode needs more investigation before the harness can address it.

---

## How this fits into ADD

```
ADD
├── Agent = Model + Harness
│     └── Harness
│           ├── Loop Engineering    ← what happens per iteration
│           └── Harness Engineering ← what enables operation
│
├── HDD / LLMDD                     ← how to improve the agent
│
└── Human positioning
      ├── Out of the loop           ← agent operates autonomously
      ├── In the loop               ← human inspects each artifact
      └── On the loop               ← human improves the harness
            ├── Attended parallelization
            ├── Unattended parallelization
            └── Agentic Flywheel
```

Human positioning is an architectural decision. It is not a personal preference or an operational choice — it defines the feedback loop that drives the entire system's improvement. Choosing it deliberately, and designing the harness to match, is what separates a reliable agent system from an experiment.

---

See also: [Loop vs Harness Engineering](./loop-vs-harness.md) · [HDD vs LLMDD](./hdd-vs-ldd.md) · [Harness Engineering Patterns](../core/docs/05-harness-patterns.md) · [How Everything Connects](./how-everything-connects.md)
