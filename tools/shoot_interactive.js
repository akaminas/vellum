// shoot_interactive.js: the static twins of the interactive figures, drawn from docs/dev/harness.html.
//
//     node tools/shoot_interactive.js            # every figure in docs/figures/interactive/manifest.json, both themes
//     node tools/shoot_interactive.js reveal     # only ids containing "reveal"
//
// Needs Playwright with Chromium. Serves docs/ itself. Run it again whenever the palette or a figure changes, and read
// the printed headings against the titles in the manifest: those are written by hand.
const { chromium } = require("playwright");
const fs = require("fs"), http = require("http"), path = require("path");

const DOCS = path.resolve(__dirname, "..", "docs");
const OUT = path.join(DOCS, "figures", "interactive");
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".svg": "image/svg+xml" };

const server = http.createServer((req, res) => {
  const file = path.join(DOCS, decodeURIComponent(new URL(req.url, "http://x").pathname));
  if (!file.startsWith(DOCS) || !fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { "Content-Type": TYPES[path.extname(file)] || "application/octet-stream" });
  fs.createReadStream(file).pipe(res);
});

(async () => {
  await new Promise((done) => server.listen(0, "127.0.0.1", done));
  const only = process.argv.slice(2);
  const ids = JSON.parse(fs.readFileSync(path.join(OUT, "manifest.json"), "utf8")).map((m) => m.id)
    .filter((id) => !only.length || only.some((o) => id.includes(o)));
  const browser = await chromium.launch();
  for (const id of ids) for (const theme of ["light", "dark"]) {
    const page = await browser.newPage({ viewport: { width: 1080, height: 900 } });
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    await page.goto(`http://127.0.0.1:${server.address().port}/dev/harness.html?fig=${id}&theme=${theme}&width=1000&bare`,
      { waitUntil: "networkidle" });
    await page.waitForTimeout(1500);
    if (errors.length) throw new Error(`${id}: ${errors[0]}`);
    const height = await page.evaluate(() => Math.ceil(document.getElementById("stage").getBoundingClientRect().bottom + 32));
    await page.setViewportSize({ width: 1080, height });
    await page.waitForTimeout(500);
    await page.screenshot({ path: path.join(OUT, `${id}_${theme}.png`) });
    if (theme === "light") console.log(id, "|", (await page.locator("#stage").innerText()).split("\n").filter(Boolean).slice(0, 4).join(" "));
    await page.close();
  }
  await browser.close();
  server.close();
})();
