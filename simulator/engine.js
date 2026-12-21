/* Threshold simulator for the browser. Third implementation of docs/model.md.
   Pure functions, no DOM: also loaded by check.js under Node. */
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

  function initial(p, seed) {
    const r = random((seed * 69069 + 12345) >>> 0);
    const origin = seed % p.groups;
    const all = Array.from({ length: p.groups * p.size }, (_, i) => i);
    const from = p.spread ? all : all.filter((i) => Math.floor(i / p.size) === origin);
    return { nodes: sample(r, from, Math.min(p.initial, from.length)), origin };
  }

  /* One threshold per node. Mixed: 5% need one less, 5% need one more. */
  function thresholds(p, seed) {
    const n = p.groups * p.size, k = new Array(n).fill(p.k);
    if (p.mixed && p.k > 1) {
      const c = Math.round(0.05 * n);
      const chosen = sample(random((seed * 40503 + 99) >>> 0), k.map((_, i) => i), 2 * c);
      const r = random((seed * 30011 + 7) >>> 0);
      const lower = new Set(sample(r, chosen, c));
      for (const v of chosen) k[v] += lower.has(v) ? -1 : 1;
    }
    return k;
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

  function outcome(net, at, origin) {
    let inside = 0, outside = 0;
    for (let v = 0; v < net.n; v++) if (at[v] >= 0) net.group(v) === origin ? inside++ : outside++;
    const external = outside / (net.n - net.size), filled = inside / net.size;
    return { external, filled, kind: external >= 0.5 ? "cascade" : filled >= 0.9 ? "border" : "ignition" };
  }

  const api = { random, Network, rings, build, initial, thresholds, run, outcome };
  if (typeof module !== "undefined") module.exports = api;
  else root.Engine = api;
})(typeof self !== "undefined" ? self : this);
