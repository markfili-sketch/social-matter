/* Simulator engine for the browser: networks, and the rules of docs/engine.md.
   Third implementation, checked against the two in Python. Pure functions, no DOM: also loaded by check.js under Node. */
(function (root) {
  "use strict";

  /* Small seeded generator (mulberry32), returns numbers in [0, 1). */
  function random(seed) {
    let s = seed >>> 0;
    return () => {
      s = (s + 0x6d2b79f5) >>> 0;
      let t = s;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const pick = (r, n) => Math.floor(r() * n);

  function sample(r, items, count) {
    const a = items.slice();
    for (let i = 0; i < count; i++) {
      const j = i + pick(r, a.length - i);
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a.slice(0, count).sort((x, y) => x - y);
  }

  class Network {
    constructor(n, size, edges) {
      this.n = n;
      this.size = size;
      this.edges = edges.map((e) => e.slice());
      this.near = Array.from({ length: n }, () => new Set());
      for (const [a, b] of edges) this.near[a].add(b), this.near[b].add(a);
      this.cross = edges.filter(([a, b]) => this.group(a) !== this.group(b)).length;
    }
    group(v) { return Math.floor(v / this.size); }
    get share() { return this.cross / this.edges.length; }
    copy() { return new Network(this.n, this.size, this.edges); }

    /* Replace edges i and j by (a,c) and (b,d) when that keeps the graph simple. */
    swap(i, j, flip, allowed) {
      const [a, b] = this.edges[i];
      let [c, d] = this.edges[j];
      if (flip) [c, d] = [d, c];
      if (a === c || a === d || b === c || b === d) return false;
      if (this.near[a].has(c) || this.near[b].has(d)) return false;
      const g = (x, y) => +(this.group(x) !== this.group(y));
      const gain = g(a, c) + g(b, d) - g(a, b) - g(c, d);
      if (!allowed(gain, a, b, c, d)) return false;
      this.near[a].delete(b); this.near[b].delete(a);
      this.near[c].delete(d); this.near[d].delete(c);
      this.near[a].add(c); this.near[c].add(a);
      this.near[b].add(d); this.near[d].add(b);
      this.edges[i] = [a, c];
      this.edges[j] = [b, d];
      this.cross += gain;
      return true;
    }

    /* Degree-preserving swaps until the cross-group share reaches the target. */
    raiseShare(target, r) {
      const m = this.edges.length;
      for (let t = 0; t < 100 * m && this.cross < target * m - 1e-9; t++)
        this.swap(pick(r, m), pick(r, m), r() < 0.5, (gain) => gain > 0);
      return this.cross >= target * m - 1e-9;
    }

    /* Shuffle within-group edges only. strength 1 means ten tries per edge. */
    loosen(strength, r) {
      const m = this.edges.length;
      for (let t = 0; t < 10 * m * strength; t++)
        this.swap(pick(r, m), pick(r, m), r() < 0.5, (gain, a, b, c) =>
          this.group(a) === this.group(b) && this.group(a) === this.group(c) && gain === 0);
    }

    triangles() {
      let count = 0;
      for (const [a, b] of this.edges) for (const c of this.near[a]) if (this.near[b].has(c)) count++;
      return count / 3;
    }

    connected() {
      const seen = new Uint8Array(this.n), queue = [0];
      seen[0] = 1;
      for (const v of queue) for (const w of this.near[v]) if (!seen[w]) seen[w] = 1, queue.push(w);
      return queue.length === this.n;
    }
  }

  function rings(groups, size, degree) {
    const edges = [];
    for (let g = 0; g < groups; g++)
      for (let i = 0; i < size; i++)
        for (let d = 1; d <= degree / 2; d++) edges.push([g * size + i, g * size + ((i + d) % size)]);
    return new Network(groups * size, size, edges);
  }

  /* Networks for increasing shares, each continuing from the one before. */
  function build(p, shares, seed) {
    for (let restart = 0; restart <= 20; restart++) {
      const r = random((seed * 1000003 + restart * 7919) >>> 0);
      const net = rings(p.groups, p.size, p.degree);
      const made = [];
      for (const s of shares) {
        if (!net.raiseShare(s, r)) break;
        const one = net.copy();
        if (p.loosen) one.loosen(p.loosen, r);
        made.push(one);
      }
      if (made.length === shares.length && made.every((x) => x.connected())) return made;
    }
    return null;
  }

  /* Starters (`nodes`), people who start a correction (`others`), and the origin group. */
  function initial(p, seed) {
    const origin = seed % p.groups;
    const all = Array.from({ length: p.groups * p.size }, (_, i) => i);
    const from = p.spread ? all : all.filter((i) => Math.floor(i / p.size) === origin);
    const nodes = sample(random((seed * 69069 + 12345) >>> 0), from, Math.min(p.initial, from.length));
    const taken = new Set(nodes), rest = from.filter((i) => !taken.has(i));
    const others = sample(random((seed * 49157 + 31) >>> 0), rest, Math.min(p.correctors || 0, rest.length));
    return { nodes, others, origin };
  }

  /* One threshold per node. A share `careful` needs one contact more. */
  function thresholds(p, seed) {
    const n = p.groups * p.size, k = new Array(n).fill(p.k);
    const order = k.map((_, i) => i), r = random((seed * 40503 + 99) >>> 0);
    for (let i = 0; i < Math.round((p.careful || 0) * n); i++) {
      const j = i + pick(r, n - i);
      [order[i], order[j]] = [order[j], order[i]];
      k[order[i]]++;
    }
    return k;
  }

  /* Rule and seedings for the settings of the page. */
  function setup(p, start, seed, corrected = true) {
    const n = p.groups * p.size, all = (x) => new Array(n).fill(x), k = thresholds(p, seed);
    const rule = {
      threshold: () => ({ threshold: k }),
      reversible: () => ({ on: k, off: k.map((x) => Math.min(x, p.off)) }),
      chance: () => ({ spread: all(p.chance), stop: all(p.stop), again: false }),
      competing: () => ({ threshold_a: k, threshold_b: all(p.kb), echo: p.echo, tie: "more", switch: all(0) }),
    }[p.rule]();
    const seedings = [{ step: 0, nodes: start.nodes, state: 1 }];
    if (p.rule === "competing" && corrected) {
      const first = new Set(start.nodes);
      seedings.push({ step: p.delay, nodes: start.others.filter((v) => !first.has(v)), state: 2 });
    }
    const rows = [], r = random((seed * 91193 + 5) >>> 0);
    const draw = (t, i) => {
      while (rows.length <= t) rows.push(Float64Array.from({ length: n }, r));
      return rows[t][i];
    };
    return { rule: { kind: p.rule, ...rule }, seedings, draw };
  }

  /* Share of nodes reached: in state 1 at the end (averaged over a cycle), or, for the
     chance rule, at any time. */
  function reached(net, run, kind) {
    const out = new Float64Array(net.n), end = run.frames.slice(-Math.max(1, run.period));
    if (kind === "chance") for (const f of run.frames) f.forEach((x, i) => x === 1 && (out[i] = 1));
    else for (const f of end) f.forEach((x, i) => x === 1 && (out[i] += 1 / end.length));
    return out;
  }

  function summary(net, value, origin) {
    let inside = 0, outside = 0;
    for (let v = 0; v < net.n; v++) net.group(v) === origin ? (inside += value[v]) : (outside += value[v]);
    const external = outside / (net.n - net.size), filled = inside / net.size;
    const kind = external >= 0.5 - EPS ? "cascade" : filled >= 0.9 - EPS ? "border" : "ignition";
    return { external, filled, kind };
  }

  /* Synchronous rule. Returns the step at which each node shared (-1: never). */
  function run(net, start, k) {
    const at = new Int32Array(net.n).fill(-1), heard = new Int32Array(net.n);
    let front = start.slice(), step = 0;
    for (const v of front) at[v] = 0;
    while (front.length) {
      const touched = new Set();
      for (const v of front) for (const w of net.near[v]) heard[w]++, touched.add(w);
      step++;
      front = [...touched].filter((w) => at[w] < 0 && heard[w] >= k[w]);
      for (const w of front) at[w] = step;
    }
    return { at, steps: Math.max(0, step - 1) };
  }

  const outcome = (net, at, origin) => summary(net, at.map((x) => +(x >= 0)), origin);

  /* The rules. Each gives the next state of node i from its own state, the number of
     contacts in states 1 and 2, and a random number. State 0 is rest. Settings have one
     value per node. */
  const EPS = 1e-9;
  const RULES = {
    threshold: (r) => (own, c1, c2, i) => (own || c1 >= r.threshold[i] ? 1 : 0),
    reversible: (r) => (own, c1, c2, i) => +(c1 >= (own ? r.off[i] : r.on[i])),
    chance: (r) => (own, c1, c2, i, draw) => {
      if (own === 0) return +(draw < 1 - (1 - r.spread[i]) ** c1);
      return own === 1 && draw < r.stop[i] ? (r.again ? 0 : 2) : own;
    },
    competing: (r) => (own, c1, c2, i) => {
      const a = c1 + r.echo * c2, b = c2, more = a > b + EPS ? 1 : b > a + EPS ? 2 : 0;
      if (own === 0) {
        const hasA = a + EPS >= r.threshold_a[i], hasB = b >= r.threshold_b[i];
        return hasA && hasB ? (r.tie === "more" ? more : r.tie === "a" ? 1 : 2) : hasA ? 1 : hasB ? 2 : 0;
      }
      const other = own === 1 ? b : a;
      return r.switch[i] && other + EPS >= r.switch[i] && more === 3 - own ? more : own;
    },
  };

  /* Run any rule. seedings: [{step, nodes, state, pinned}]. draw(t, i) gives numbers in
     [0, 1). Returns the state of every node at every step, and why the run stopped. */
  function evolve(net, rule, seedings, draw, maxSteps = 500) {
    const next = RULES[rule.kind](rule), random = rule.kind === "chance", n = net.n;
    const pinned = new Uint8Array(n), last = Math.max(0, ...seedings.map((s) => s.step));
    const near = net.near.map((set) => [...set]);
    const seed = (state, t) => {
      for (const s of seedings) if (s.step === t) for (const v of s.nodes) state[v] = s.state, pinned[v] = +!!s.pinned;
      return state;
    };
    const advance = (state, pick) => state.map((own, i) => {
      if (pinned[i]) return own;
      let c1 = 0, c2 = 0;
      for (const w of near[i]) state[w] === 1 ? c1++ : state[w] === 2 && c2++;
      return next(own, c1, c2, i, pick(i));
    });
    const frames = [seed(new Int8Array(n), 0)], seen = new Map(), zero = () => 0;
    for (let t = 0; t <= maxSteps; t++) {
      const state = frames[t], settled = advance(state, zero);
      if (t >= last) {
        if (settled.every((x, i) => x === state[i])) return { frames, stop: "stable", period: 0 };
        if (!random) {
          const key = state.join("");
          if (seen.has(key)) return { frames, stop: "cycle", period: t - seen.get(key) };
          seen.set(key, t);
        }
      }
      if (t < maxSteps) frames.push(seed(random ? advance(state, (i) => draw(t, i)) : settled, t + 1));
    }
    return { frames, stop: "limit", period: 0 };
  }

  const api = { evolve, setup, reached, summary, random, Network, rings, build, initial, thresholds, run, outcome };
  if (typeof module !== "undefined") module.exports = api;
  else root.Engine = api;
})(typeof self !== "undefined" ? self : this);
