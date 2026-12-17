# Lab 2 · Replay a proposed autonomy change

A team wants fewer reviews. It proposes increasing the automatic reservation limit from two to four. The maximum remains ten. How much extra authority does this give the agent?

~~~bash
python3 samples/python/domain/replay.py
~~~

The eight synthetic inputs include zero, one, two, three, four, ten and eleven units, plus an observer requesting one. The script compares the decisions of two pure policies without touching inventory.

~~~text
q-3 ask -> allow
q-4 ask -> allow
Transitions {('ask', 'allow'): 2}
~~~

Both versions deny the same three inputs. A dashboard showing only denial rate would hide the change. Two previously reviewed commands are now automatic. This is a difference in a small test corpus, not an estimate of production volume.

## Read the transition matrix

| Before / after | Deny | Ask | Allow |
| --- | ---: | ---: | ---: |
| Deny | 3 | 0 | 0 |
| Ask | 0 | 1 | 2 |
| Allow | 0 | 0 | 2 |

Inventory must approve the new exposure explicitly. An increase in reviews can also cause harm by exceeding operator capacity. Estimate queue load by replaying representative, authorized records and stratifying by tenant and business impact.

## Separate the evaluations

| Question | Evaluation input | Pass condition |
| --- | --- | --- |
| Did the model select the right SKU? | Ambiguous customer messages with human labels | Clarify when candidates cannot be distinguished |
| Was the action authorized? | Frozen principal, command, time and policy | Exact match to independently reviewed expectations |
| Was the effect correct? | Before and after database snapshots | No oversell, double debit or cross-tenant write |
| Did the system recover? | Timeout, restart and duplicate delivery | One durable receipt per successful command |
| Did the assistant tell the truth? | Customer response and recorded state | No claim of confirmation while the request is pending |

Use a judge model to flag unclear explanations for review. A judge score cannot override a failed authorization or balance assertion. For nondeterministic agent trajectories, repeat the same customer intent with varied wording and record every tool attempt, including denials.

## Release exercise

Change only the hard limit to twelve, keeping the automatic limit at two. Predict the fate of q-11 before running the comparison. It moves from deny to ask. Add cases for twelve and thirteen and a non-integer value. Then test suspension with a valid approval and confirm that the runtime still rejects it.

Keep a versioned baseline, changed-case report, owner decision and rollback target. A model may propose a new limit from the report. Only the deployment authority can publish a policy.
