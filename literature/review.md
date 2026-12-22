# Comparison with earlier models (SM05)

| Ref | Mechanism | Main result | Limit for our purpose | Difference from SOCIAL MATTER |
|---|---|---|---|---|
| REF-001 Watts 2002 | Threshold on the **fraction** of active neighbors, random networks | Rare, very large cascades; two regimes | No imposed communities | We use an **absolute number** k. With equal degrees d the rule matches a fraction k/d |
| REF-002 Centola 2010 | Experiment with people in clustered and random networks | Behavior spread farther and faster in clustered networks | Observes adoption of a health behavior | We simulate a rule and observe nobody |
| REF-003 Centola and Macy 2007 | Thresholds above one source; lattices with degree-preserving rewiring | A few long ties do not help complex contagion, and many can stop it | Rewiring is not organized by groups | Closest precedent for our swaps. We add four fixed groups and matched pairs |
| REF-004 Centola et al. 2007 | Fractional threshold; lattices rewired with and without preserving degrees | Random links help simple contagion and hinder contagion that needs several sources | No group outcome | Same tension, measured on external nodes |
| REF-005 Galstyan and Cohen 2007 | **Absolute** threshold, two communities, seeds in one | Activity can reach the two communities at separate times | Large random graphs, analytical focus | Closest precedent for our origin group |
| REF-006 Gleeson 2008 | Analytical cascades on modular and correlated networks | General method for mean cascade size | Infinite-size approximation | We use small finite graphs |
| REF-007 Nematzadeh et al. 2014 | Fractional threshold, two communities, seeds in one | An intermediate community strength lets a cascade spread with the fewest seeds | Fractional rule, very large networks. The outcome is the smallest number of seeds | We fix the number of seeds and measure how often cascades happen, with an absolute rule. Study 1 compares two shares. Study 2 tests nine |
| REF-008 Baxter et al. 2010 | Bootstrap percolation: at least k active neighbors | Continuous and discontinuous transitions | Random seeds, no groups | Same activation rule |
| REF-009 Ghasemiesfeh et al. 2013 | k-complex contagion, k=2 | Speed depends on how weak ties are arranged | Asymptotic bounds on speed | We measure reach on fixed small networks |
| REF-010 Wan et al. 2025 | Probability rises after i distinct sources; ring lattice against degree-preserving rewiring | Random ties favor reach and clustered ties favor reinforcement; random networks do as well or better in most of the parameter space | Probabilistic rule | Our deterministic threshold is a limiting case (p1=0, p2=1, unlimited influence) |
| REF-011 Nematzadeh et al. 2018 | Fractional threshold, two or many communities | The optimum persists with many communities; too few cross ties insulate groups, too many leave groups unable to start | Triangles not analyzed | Our two failure classes describe the same two sides, with an absolute threshold and small networks |
| REF-012 Hackett et al. 2011 | Fractional threshold on random networks with a controlled number of triangles | Triangles can raise or lower cascade size, depending on mean degree | No communities | We vary triangles inside groups while cross-group edges stay fixed |
| REF-013 Goles and Olivos 1981 | Symmetric binary threshold networks | Synchronous runs end still or with period two | Bibliographic record only; we prove the case we use | Bounds the cycles of the reversible rule |
| REF-014 Swire-Thompson et al. 2020 | Review of experiments on corrections | No robust backfire effect; avoiding repetition of the claim seems unnecessary | About beliefs, not sharing in networks | Our echo is an assumption without support as a general effect |
| REF-015 Budak et al. 2011 | Two competing campaigns, chance rule | Delay of the good campaign matters most | One contact can be enough | We use thresholds and show the same direction |
| REF-016 Stegehuis et al. 2016 | Bond and bootstrap percolation and SIR on networks with communities, with and without random ties inside them | The exact structure inside communities barely matters, because communities are dense. The authors expect sparse ones to matter more | Large networks built from data | Our groups are sparse (8 contacts among 49), and there the inside does matter |
| REF-017 Wu et al. 2014 | Bootstrap percolation on two coupled random communities | Ties inside set the number of jumps, ties between set whether they happen together | Two communities, infinite size, random seeds | Closest precedent for our split into ignition and passage |

## Positioning

The mechanism, the absolute threshold, the rewiring and the community setting all
have precedents. The project is therefore an **open teaching replication** (D-01).
What it offers is a small, fully reproducible comparison with matched pairs, a
frozen protocol and a second implementation. It makes no claim of novelty.

## Where the materials analogy fails

| Materials | This model |
|---|---|
| Structure changes under controlled forces | Edges are swapped by a random procedure |
| Energy, temperature and equilibrium are defined | None is defined |
| Large systems have sharp transitions | Networks here have 200 or 400 nodes |
| Changes can be reversed or show hysteresis | Sharing is permanent by rule, so permanence is not a finding |

Percolation is the closest physical relative: the threshold rule is bootstrap
percolation.

## Search log (2026-12-21)

Queries, web search: optimal modularity and information diffusion; complex
contagions and weak ties; cascades in modular networks; bootstrap percolation with
communities and degree-preserving rewiring; REF-001 and REF-002;
and one query in Russian on threshold models, modular networks and bootstrap percolation.

| Access | References |
|---|---|
| Full text or preprint, read through automated extraction | REF-001, 002, 003, 004, 005, 007 (main text), 008 (partly), 009, 010 (partly), 011, 012 |
| Abstract only | REF-006 |

Limits: no systematic database search (zbMATH Open, Scopus and Web of Science were
not queried). The Russian query returned general work on influence models in social
networks that was not read. The longer 2018 paper by Nematzadeh and co-authors
(arXiv:1806.00074, REF-011) and REF-012 were read before the version 2 paper was
written, after its protocol was frozen. A search that finds nothing similar
would not prove originality. Quotations should be checked against the published
versions before the paper is submitted.

REF-013 to REF-015 were added for the general engine. REF-014 and REF-015 were read
through automated extraction, REF-013 only as a bibliographic record.

REF-016 and REF-017 were found on 2026-12-22, **after** study 3. REF-016 was read through
automated extraction, REF-017 as an abstract and a summary. They did not shape the protocol.
