# The general engine

`graphdyn` runs synchronous dynamics on graphs. It knows nothing about messages or
people. `social_matter` adds the grouped social networks and the meaning of the states.
Studies 1 and 2 keep their own engine, `social_matter.engine`, so that their results
stay reproducible. Tests check that the two give the same steps.

| Module | Responsibility |
|---|---|
| `network.py` | Networks as arrays of arcs, directed or not, and network kinds for scenarios |
| `rules.py` | How one node changes |
| `engine.py` | The clock, delayed and pinned starts, stopping, loops |
| `scenario.py` | Reading and checking scenario files |
| `runner.py` | Many runs on shared random draws, tables, provenance |
| `replay.py` | Repeating one saved run |
| `cli.py` | Commands |

## Common definitions

Node $i$ has a state $x_i(t)$. State 0 is rest. Let $c_s(i,t)$ be the number of nodes that
act on $i$ and are in state $s$ at time $t$. On undirected networks these are the
neighbors. All nodes change together, reading time $t$ only.

A run ends **stable** when no change is possible any more, in a **cycle** when a state of a
deterministic rule returns, or at the step **limit**, which is reported and never treated
as a final state. A change with probability $p$ happens when a uniform draw is below $p$,
so checking one step with every draw equal to zero is enough to prove stability.

## Rules

**threshold.** Active when $c_1\ge k_i$, forever. The rule of the two studies.

**reversible.** A resting node becomes active when $c_1\ge \mathrm{on}_i$. An active node stays
active while $c_1\ge \mathrm{off}_i$, with $0\le\mathrm{off}_i\le\mathrm{on}_i$.

**chance.** A resting node becomes active with probability $1-(1-p_i)^{c_1}$. An active
node stops with probability $q_i$ at each step, for good or, with `again`, until next time.
These are the classical SIR and SIS models in discrete time.

**competing.** Two items, $a$ and $b$. A node hears $h_a=c_a+e\,c_b$ and $h_b=c_b$. The *echo*
$e\in[0,1]$ is how much each $b$ also repeats $a$. A resting node takes an item when its
threshold is met. When both are met, `tie` decides: `a`, `b`, or `more`, which takes the
item heard more and waits when they are equal. With `switch` $=w>0$, a holder changes side
when the other item reaches $w$ and is heard more than its own.

Any number in a rule can differ between nodes:

```toml
threshold = 2                                     # everyone
threshold = { base = 2, share = 0.3, add = 1 }    # 30% need one more
threshold = { mix = { "1" = 0.05, "2" = 0.95 } }  # exact shares
```

## Results

**THM-005 (reversible runs).** On an undirected network, once all starts have happened, a
reversible run ends stable or alternates between two states.

*Proof.* Let $A$ be the adjacency matrix, $w=A+\mathrm{diag}(\mathrm{on}-\mathrm{off})$ and
$b_i=\mathrm{on}_i-\tfrac12$. For $x\in\{0,1\}^N$, a node that is not pinned has
$x_i(t+1)=1$ iff $\sum_j w_{ij}x_j(t)>b_i$: for $x_i(t)=0$ this reads $c_1\ge\mathrm{on}_i$, for
$x_i(t)=1$ it reads $c_1\ge\mathrm{off}_i$. Define
$$E(t)=-\sum_{i,j}w_{ij}\,x_i(t)\,x_j(t-1)+\sum_i b_i\,(x_i(t)+x_i(t-1)).$$
As $w$ is symmetric,
$$E(t+1)-E(t)=-\sum_i\big(x_i(t+1)-x_i(t-1)\big)\Big(\sum_j w_{ij}x_j(t)-b_i\Big).$$
Each node with $x_i(t+1)\ne x_i(t-1)$ contributes at most $-\tfrac12$, because both factors have
the same sign and the second is at least $\tfrac12$ in size. Other nodes, pinned ones
included, contribute 0. $E$ takes finitely many values, so from some time on
$x(t+1)=x(t-1)$. ∎

This is a known result for symmetric threshold networks (REF-013). It fails on directed
networks: a directed ring of five nodes with on = off = 1 has period five.

**THM-006 (competing runs without switching).** If `switch` is 0, a run ends stable within
$N$ steps of the last start. *Proof.* Holders never change, and every step before the end
turns at least one resting node into a holder. ∎

## Scenario files

A scenario is one TOML file. Unknown settings, wrong types and impossible values are
refused before any run, with the name of the setting.

```toml
name = "Late correction"
runs = 1000                 # runs for each tested setting
seed = 71000

[network]
kind = "grouped"            # or random-regular, edge-list
cross_share = 0.2

[rule]
kind = "competing"
threshold_a = 2
threshold_b = 2

[[start]]                   # who starts, with what, where and when
state = "a"
count = 5

[[start]]
state = "b"
count = 5
step = 3                    # also: place = origin, outside, anywhere, hubs; pinned = true

[[vary]]                    # each [[vary]] adds one tested setting; all are combined
key = "start.1.step"
values = [0, 1, 2, 3, 4]
```

The report says what to count and when:

```toml
[report]
among = "outside"   # nodes outside the group of the starters; "others" = all who did not start
when = "end"        # final state; "ever" = active at least once; "horizon" = at step `horizon`
cascade = 0.5
```

"Outside" needs one group of starters, so it is refused when starters are spread. A run
that hits the step limit has no final state. With `when = "end"` it counts as
**unresolved**: the share of cascades stays empty, and `cascade_low` and `cascade_high`
give the bounds $C/N$ and $(C+U)/N$. If the measure is about a fixed step, use `horizon`.

```sh
social-matter list                        # rules, networks and their settings
social-matter check my.toml               # check, with a trial of every setting
social-matter run my.toml --out results   # tables, copy of the file, checksums
social-matter trace my.toml --run 7       # one run, step by step
social-matter replay run.json             # repeat a run saved by the browser
```

Run number $r$ uses the same network, starters and random draws in every tested setting,
as far as the setting allows. So `runs.csv` holds matched comparisons.

The browser simulator can copy its settings as a scenario file. Its random numbers
differ, so rates agree but single runs do not. To move a single run, use "Copy this run":
it holds the edges, starters, events and every state, and `replay` checks them step by step.

## Adding a rule or a network

```python
@RULES.add("my-rule")
@dataclass(frozen=True, eq=False)
class MyRule(Rule):
    strength: PerNodeInt
    states = ("inactive", "active")

    def update(self, state, counts, draws):
        ...
```

The fields become settings of the scenario file, with type checks. Random values follow
the position of a field in the class, not the order in the file. **Add new fields last**,
or old scenarios change. A network kind is a
dataclass with `build(rng, folder)`. Add the same rule to `replication/dynamics.py` and,
if the browser needs it, to `simulator/engine.js`. The tests then compare all versions
step by step on random cases.

## Other fields

The engine already has what a defensive study of a computer network needs first: directed
edges read from a file, chance and recovery, values per node, delayed events, and pinned
nodes that cannot change, such as patched machines. Missing pieces: probabilities per
edge, several kinds of connection, and validated parameters. That work has not started.
It would need its own package next to `social_matter`, its own ethics page, and
only synthetic or authorized networks.

Review status: self-review.
