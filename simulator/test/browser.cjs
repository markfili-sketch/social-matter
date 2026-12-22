/* Drives the page in a real browser. node simulator/test/browser.cjs [output folder]
   Needs playwright. CHROME may name the channel or the path of the browser. */
const assert = require("node:assert/strict");
const fs = require("node:fs"), path = require("node:path"), { pathToFileURL } = require("node:url");
const { chromium } = require("playwright");
const out = process.argv[2] || "build/browser";
fs.mkdirSync(out, { recursive: true });

(async () => {
  const channel = process.env.CHROME_CHANNEL, browser = await chromium.launch(channel ? { channel } : {});
  const context = await browser.newContext({ viewport: { width: 1100, height: 1300 }, locale: "en-US",
    permissions: ["clipboard-read", "clipboard-write"] });
  const page = await context.newPage(), errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto(pathToFileURL(path.join(__dirname, "..", "index.html")).href);
  const set = (id, value) => page.$eval("#" + id, (e, v) => { e.value = v; e.dispatchEvent(new Event("input", { bubbles: true })); }, value);
  const copied = async (id) => { await page.click(id); await page.waitForTimeout(60); return page.evaluate(() => navigator.clipboard.readText()); };
  const repeat = async (times) => {
    if (await page.isVisible("#prog")) await page.click("#many");
    await page.selectOption("#times", String(times));
    await page.click("#many");
    await page.waitForFunction(() => document.getElementById("prog").hidden, null, { timeout: 60000 });
    return copied("#copy");
  };
  const preset = (i) => page.locator("#presets button").nth(i).click();

  // Every preset: play to the end, then export the run and the plan.
  const count = await page.locator("#presets button").count();
  for (let i = 0; i < count; i++) {
    await preset(i);
    for (let n = 0; n < 600 && await page.isEnabled("#next"); n++) await page.click("#next");
    assert.ok((await page.textContent("#oA")).length > 10, "a finished run has a verdict");
    fs.writeFileSync(path.join(out, `run-${i}.json`), await copied("#save"));
    fs.writeFileSync(path.join(out, `plan-${i}.toml`), await copied("#toml"));
  }

  // Spread starters change the repeated experiment, its measure and the plan.
  await preset(0);
  const together = await repeat(100);
  await page.check("#spread");
  const apart = await repeat(100);
  assert.notEqual(together, apart);
  assert.match(apart, /spread/);
  const plan = await copied("#toml");
  assert.match(plan, /place = "anywhere"/);
  assert.match(plan, /among = "others"/);
  assert.match(plan, /runs = 100\n/);
  fs.writeFileSync(path.join(out, "plan-spread.toml"), plan);
  assert.match(await page.textContent("#basis"), /did not start/);

  // Numbers that cannot fit are corrected in view, never in silence.
  await preset(5);
  await set("size", 20);
  await set("initial", 30);
  const shown = await page.evaluate(() => [+document.getElementById("v_initial").textContent, +document.getElementById("v_correctors").textContent]);
  const run = JSON.parse(await copied("#save")).runs[0];
  assert.deepEqual(run.seedings.map((s) => s.nodes.length), shown);
  assert.ok(shown[0] + shown[1] <= 20);

  // Starters chosen by hand travel with the run, and block the repeated experiment.
  await preset(0);
  await page.fill("#who", "0 1 2 60");
  await page.press("#who", "Tab");
  assert.ok(await page.isDisabled("#many") && await page.isDisabled("#toml"));
  assert.deepEqual(JSON.parse(await copied("#save")).runs[1].seedings[0].nodes, [0, 1, 2, 60]);
  await page.fill("#who", "0 0 999");
  await page.press("#who", "Tab");
  assert.match(await page.textContent("#whoNote"), /199/);
  await page.click("#fresh");
  assert.ok(await page.isEnabled("#many"));

  // Loosening leaves every edge between groups in place.
  await preset(0);
  const crossing = async () => { const r = JSON.parse(await copied("#save")).runs[0];
    return r.edges.filter(([a, b]) => r.groups[a] !== r.groups[b]).map((e) => e.slice().sort((x, y) => x - y).join()).sort(); };
  const before = await crossing();
  await set("loosen", 100);
  assert.deepEqual(await crossing(), before);
  fs.writeFileSync(path.join(out, "plan-loosen.toml"), await copied("#toml"));

  // The right side can keep every bridge and change only the friends inside groups.
  await preset(8);
  const pair = JSON.parse(await copied("#save")).runs.map((r) => r.edges.map((e) => [...e].sort((x, y) => x - y))
    .map(([a, b]) => ({ name: a + "-" + b, bridge: r.groups[a] !== r.groups[b] })));
  const names = (rows, bridge) => rows.filter((e) => e.bridge === bridge).map((e) => e.name).sort();
  assert.deepEqual(names(pair[0], true), names(pair[1], true));
  assert.notDeepEqual(names(pair[0], false), names(pair[1], false));
  assert.ok(await page.isDisabled("#shareB"));

  // The guided example, the table and the other language.
  await page.click(".guide summary");
  await page.click("#gn");
  assert.match(await page.textContent("#gA"), /Correct/);
  await page.click("#g1");
  await page.click("#gy");
  assert.match(await page.textContent("#gA"), /Correct/);
  assert.equal(await page.locator("#table tr").count(), 10);
  await page.click("#lang");
  assert.equal(await page.evaluate(() => document.documentElement.lang), "it");
  await page.screenshot({ path: path.join(out, "wide.png"), fullPage: true });
  for (const width of [390, 320]) {
    await page.setViewportSize({ width, height: 800 });
    await page.waitForTimeout(150);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth) <= width, `no sideways scroll at ${width}`);
  }
  await page.setViewportSize({ width: 390, height: 800 });
  await page.screenshot({ path: path.join(out, "narrow.png"), fullPage: true });
  assert.deepEqual(errors, []);
  console.log(`browser checks passed, files in ${out}`);
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
