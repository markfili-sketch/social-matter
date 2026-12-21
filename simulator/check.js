/* Compare the browser engine with saved Python results.
   node simulator/check.js runs < cases.json   recompute given networks exactly
   node simulator/check.js rules < cases.json  replay given runs of any rule
   node simulator/check.js rates SETS          cascade rates of its own networks */
const E = require("./engine.js");
if (process.argv[2] === "runs") {
  const cases = JSON.parse(require("fs").readFileSync(0, "utf8"));
  console.log(JSON.stringify(cases.map((c) => {
    const net = new E.Network(c.n, c.size, c.edges);
    const { at, steps } = E.run(net, c.initial, c.k);
    return { ...E.outcome(net, at, c.origin), steps, triangles: net.triangles(), connected: net.connected() };
  })));
} else if (process.argv[2] === "rules") {
  const cases = JSON.parse(require("fs").readFileSync(0, "utf8"));
  console.log(JSON.stringify(cases.map((c) => {
    const net = new E.Network(c.n, c.n, c.edges);
    const run = E.evolve(net, c.rule, c.seedings, (t, i) => c.draws[t][i], c.max_steps);
    return { frames: run.frames.map((f) => [...f]), stop: run.stop, period: run.period };
  })));
} else {
  const sets = +process.argv[3], shares = [0.02, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7], out = {};
  for (const initial of [3, 5]) {
    const p = { groups: 4, size: 50, degree: 8, k: 2, initial }, hits = shares.map(() => 0);
    for (let s = 1; s <= sets; s++) {
      const nets = E.build(p, shares, s), start = E.initial(p, s), k = E.thresholds(p, s);
      nets.forEach((net, i) => {
        if (E.outcome(net, E.run(net, start.nodes, k).at, start.origin).kind === "cascade") hits[i]++;
      });
    }
    out[initial] = hits.map((h) => h / sets);
  }
  console.log(JSON.stringify(out));
}
