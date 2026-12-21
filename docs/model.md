# Model specification (SM07)

Let $G=(V,E)$ be a finite, simple, connected, undirected graph with $N=|V|\ge 1$,
let $N(i)$ be the neighbors of $i$, let $k\ge 1$ be an integer and
$A(0)\subseteq V$ the initial sharers. For $t\ge 0$,

$$A(t+1)=A(t)\cup\{\,i\in V : |N(i)\cap A(t)|\ge k\,\}.$$

All nodes read $A(t)$; none reads a partial update. The process stops at the first
$T$ with $A(T+1)=A(T)$. This is bootstrap percolation with a deterministic start.

## Results

These are standard, elementary facts, proved here for completeness.

**THM-001 (termination).** $T\le N-|A(0)|$.
*Proof.* $A(t)\subseteq A(t+1)$. For $t<T$ the inclusion is strict, so
$|A(T)|\ge |A(0)|+T$. Since $|A(T)|\le N$, the bound follows. After $T$ the set is
constant, because $A(t+1)$ depends only on $A(t)$. ∎

**THM-002 (control EXP-01).** If $k=1$ and $A(0)\ne\varnothing$, then
$A(t)=\{i : d(i,A(0))\le t\}$, so $A(T)=V$ and $T=\max_i d(i,A(0))$.
*Proof.* Induction on $t$. A node outside $A(t)$ joins $A(t+1)$ iff it has a
neighbor at distance at most $t$ from $A(0)$, that is, iff its distance is $t+1$.
All distances are finite because $G$ is connected. ∎

**THM-003 (control EXP-02).** If $A(0)=\varnothing$, then $T=0$ and nobody is
exposed, because $|N(i)\cap\varnothing|=0<k$. ∎

**THM-004 (monotonicity).** If $A(0)\subseteq B(0)$ or the threshold decreases,
the final set can only grow, on a fixed graph.
*Proof.* If $A(t)\subseteq B(t)$ and $k_B\le k_A$, then
$|N(i)\cap B(t)|\ge|N(i)\cap A(t)|\ge k_A\ge k_B$ for each new $i$ in $A(t+1)$, so
$A(t+1)\subseteq B(t+1)$. ∎

No such monotonicity holds between the two networks of a pair, because their edge
sets are not nested. The sign of the main difference is an empirical question.

**Final set.** $V\setminus A(T)$ is the largest subset $S$ of $V\setminus A(0)$ in
which every node has fewer than $k$ neighbors outside $S$.
*Proof.* The complement of $A(T)$ has this property by stopping. If $S$ has it, no
node of $S$ can be the first to join, so $S\cap A(T)=\varnothing$. ∎

## Hand-solvable cases

Four nodes, edges AC, BC, CD, $A(0)=\{A,B\}$.

| k | Step 0 | Step 1 | Step 2 | Final |
|---|---|---|---|---|
| 1 | A, B | A, B, C | A, B, C, D | 100% |
| 2 | A, B | A, B, C | (stopped) | 75% |

Path 1-2-3-4-5, $A(0)=\{1,3\}$, $k=2$: step 1 adds node 2, then stops. Node 4 is
exposed only to 3, and node 5 is not exposed. Final share 60%.

Review status: self-review. The criterion "two readers derive the same states"
has been met by two programs, not by two people.
