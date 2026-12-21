# Glossary (SM04)

| Term | Meaning here | Observable example | Counterexample |
|---|---|---|---|
| Exposure | At least one neighbor has shared in the recorded state | D when C has shared | D when only A and B have shared |
| Sharing | The node reached the threshold, or was initial. Permanent | C after A and B share, with k=2 | D with one sharing neighbor and k=2: exposed, not sharing |
| Endorsement | Stated agreement with a message. **Not modeled** | "I agree: the library should open on Sundays" | Forwarding the sentence to deny it |
| Propaganda | Organized communication intended to persuade for a cause. **Not modeled**, and it needs evidence of intent | A campaign whose published plan states the persuasive aim | A message repeated by many people with unknown intent |
| Threshold k | Number of distinct sharing neighbors needed | k=2: two different neighbors | The same neighbor sending the message twice |
| Group | Synthetic label fixed before the runs | Nodes 0 to 49 | A community detected after the run |
| External share | Sharing nodes outside the origin group, divided by all nodes outside it | 75 of 150 is 50% | 75 of the 100 exposed external nodes |
| Step | One synchronous update | Step 1 reads only step 0 | An hour or a day |

## Outcome classes (version 2)

| Term | Meaning |
|---|---|
| Cascade | At least half of the external nodes shared |
| Border failure | No cascade, and at least 90% of the origin group shared |
| Ignition failure | No cascade, and less than 90% of the origin group shared |

## Social assumptions

| Assumption | What it leaves out |
|---|---|
| Every contact is reciprocal and equally visible | Influence, followers, ranking algorithms |
| Every node has the same threshold | Individual differences |
| Sharing never stops counting | Forgetting, deletion, loss of interest |
| The message never changes | Rewording, denial, irony |
