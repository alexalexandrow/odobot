import { readmeArt } from "./readme.mjs";
// Rebuild the public examples from localized message templates and fixed sample data.
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pathToFileURL, fileURLToPath } from "node:url";

const local = path => new URL(path, import.meta.url);
const messages = JSON.parse(readFileSync(local("../../bot/locales/en.json")));
const icon = readFileSync(local("../../assets/icon.png")).toString("base64");
const demo = {
  distance_unit: "km", volume_unit: "L", currency: "€", odometer: 45200,
  liters: 42.5, cost: 78.9, pending_count: 1
};
function text(key) {
  return messages[key].replace(/\{(\w+)\}/g, (_, field) => {
    if (!(field in demo)) throw Error(field);
    return demo[field];
  });
}
const languages = JSON.parse(execFileSync("uv", ["run", "--locked", "python", "-c", `
import json
from bot.languages import SUPPORTED_LANGUAGES
print(json.dumps(SUPPORTED_LANGUAGES))
`], {cwd: fileURLToPath(local("../../")), encoding: "utf8"}));
const slides = [
  ["overview", "", "", [
    ["/fuel 45200 42.5 78.90", text("fuel_saved").replace("78.9", "78.90")],
    ["/odo 45320", text("odometer_saved").replace("45200", "45320")],
  ]],
  ["languages", "", "", [["/lang", text("help_hint_lang")]]],
  ["records", "Log a fill-up", "Send mileage, fuel volume and total cost in a single message.", [
    ["/fuel 45200 42.5 78.9", text("fuel_saved")],
    ["/odo 45320", text("odometer_saved").replace("45200", "45320")],
  ]],
  ["queue", "Offline queue", "Keep recording mileage when your LubeLogger server is offline.", [
    ["/odo 45320", text("odometer_queued")],
    ["/status", text("status_offline") + "\n" + text("queue_status")],
  ]],
];
const escapeHtml = value => value.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
const temp = mkdtempSync(join(tmpdir(), "catalog-demo-"));
try {
  for (const [name, title, caption, pairs] of slides) {
    if (process.argv[2] && process.argv[2] !== name) continue;
    const html = ["overview", "languages"].includes(name)
      ? readmeArt(name, icon, pairs, languages, escapeHtml)
      : `<!doctype html><meta charset="utf-8"><style>
    *{box-sizing:border-box}body{margin:0;color:#f4fffe;font:24px/1.45 "Noto Sans",sans-serif;
      background:radial-gradient(ellipse at 75% 55%,#10515f,#082436 65%,#071c2a);
      display:grid;grid-template-columns:420px 1fr;gap:56px;padding:74px;height:800px}
    section{align-self:center}img{border-radius:24%;width:92px;display:block;margin-bottom:32px}
    h1{font-size:58px;line-height:1.08;letter-spacing:-2px;margin:12px 0 24px}
    small{letter-spacing:3px;color:#75e4c8;font-size:16px;font-weight:bold}
    p{color:#c2dbe3;font-size:25px;margin:0 12px 0 0}
    article{align-self:center;background:#e8f4f3;color:#0c3140;border:1px solid #67949b;
      border-radius:32px;overflow:hidden;box-shadow:0 25px 70px #02131d55}
    header{background:white;padding:25px 32px;font-weight:bold;font-size:25px}
    main{display:grid;gap:18px;padding:36px 30px;background:radial-gradient(#9fcac957 1px,transparent 1.5px) 0 0/19px 19px}
    b,div{padding:17px 22px;max-width:92%;box-shadow:0 2px 3px #00233110;white-space:pre-line}
    b{justify-self:end;background:#095e62;color:white;border-radius:22px 22px 3px 22px;font:23px/1.45 monospace}
    div{justify-self:start;background:white;border-radius:22px 22px 22px 3px}
    footer{font-size:17px;color:#41666e;padding:0 30px 21px;text-align:center}
    </style><section><img src="data:image/png;base64,${icon}">
    <small>ODOBOT · LUBELOGGER</small><h1>${title}</h1><p>${caption}</p></section>
    <article><header>OdoBot</header><main>${pairs.map(([cmd, reply]) =>
      `<b>${escapeHtml(cmd)}</b><div>${escapeHtml(reply)}</div>`).join("")}</main><footer>Illustration · Sample data</footer></article>`;
    const page = join(temp, "demo.html");
    writeFileSync(page, html);
    execFileSync("chromium", ["--headless", "--disable-background-networking", "--no-first-run",
      "--disable-extensions", "--disable-sync", "--disable-gpu", "--hide-scrollbars",
      "--user-data-dir=" + join(temp, "profile"), "--window-size=1280,800",
      "--screenshot=" + fileURLToPath(local(name + ".png")), pathToFileURL(page).href]);
  }
} finally {
  rmSync(temp, {recursive: true, force: true});
}
