# Language examples (SM12)

All sentences are synthetic. In each row the same sentence, "The town library will
close in May", is repeated with a different function.

| Function | Text | Why this label |
|---|---|---|
| Quotation | Anna wrote: "The town library will close in May". | Reports who said it, with no position |
| Denial | "The town library will close in May" is false: the council renewed its funding. | Repeats the sentence to reject it |
| Endorsement | The town library will close in May, and everyone should know it. | Asserts the sentence as true |
| Question | Is it true that "the town library will close in May"? | Asks, asserts nothing |

A program that only looks for the sentence counts four identical shares. In the
simulator all four would be "sharing" too.

**Limits.** One annotator chose the labels, so agreement cannot be measured. Irony
and missing context are not covered. Automatic analysis with spaCy is a section 10
extension: it needs two independent annotators and separate test texts, and it
stays frozen until M4 is closed.
