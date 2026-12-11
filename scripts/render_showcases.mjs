/**
 * Renderiza las tarjetas showcase del perfil a WebP 2x.
 *
 * Fuentes reales en scripts/showcases/sources/.
 * Lycos es un mockup de chat (no hay captura pública).
 *
 *   NODE_PATH=.../node_modules node scripts/render_showcases.mjs
 */
import { createRequire } from "node:module";
import { writeFileSync, mkdirSync, existsSync, readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";

function loadPlaywright() {
  try {
    return createRequire(import.meta.url)("playwright");
  } catch {
    const roots = [
      "/home/ubuntu/.npm/_npx/e41f203b7505f1fb/node_modules/playwright/package.json",
      "/tmp/pw-profile/node_modules/playwright/package.json",
    ];
    for (const pkg of roots) {
      if (existsSync(pkg)) return createRequire(pkg)("playwright");
    }
    throw new Error("Instala playwright para renderizar las tarjetas.");
  }
}
const { chromium } = loadPlaywright();

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const sources = resolve(root, "scripts/showcases/sources");
const font = resolve(root, "scripts/showcases/fonts/PlusJakartaSans.ttf");
const outDir = resolve(root, "assets/showcases");
const manifestPath = resolve(root, "scripts/showcase_manifest.json");
const tmp = "/tmp/showcase-render";
mkdirSync(outDir, { recursive: true });
mkdirSync(tmp, { recursive: true });

if (!existsSync(font)) {
  mkdirSync(dirname(font), { recursive: true });
  const fontUrl = "https://github.com/google/fonts/raw/main/ofl/plusjakartasans/PlusJakartaSans%5Bwght%5D.ttf";
  const response = await fetch(fontUrl);
  if (!response.ok) throw new Error("No se pudo descargar Plus Jakarta Sans");
  writeFileSync(font, Buffer.from(await response.arrayBuffer()));
}

const file = (name) => `file://${sources}/${name}`;

const CARDS = [
  {
    slug: "medicore",
    href: "https://demo.medicore-app.workers.dev/",
    kicker: "Producto insignia",
    title: "MediCore",
    desc: "Historia clínica, agenda y facturación, con conciliación bancaria en producción.",
    meta: "WhatsApp · Bancamiga · BNC · Bancaribe",
    cta: "Explorar demo ↗",
    alt: "MediCore, SaaS clínico de NewApps con agenda, facturación y conciliación bancaria",
    chrome: "demo.medicore-app.workers.dev",
    live: true,
    shot: { light: "medicore-light.jpg", dark: "medicore-dark.jpg" },
    focus: "left top",
  },
  {
    slug: "fundora",
    href: "https://github.com/NewtonSupreme/fundora",
    kicker: "Cardano",
    title: "Fundora",
    desc: "Cuotas sin interés en Cardano. El comercio cobra al instante y el pool financia la compra.",
    meta: "TypeScript · Aiken · DeFi",
    cta: "Ver repositorio ↗",
    alt: "Fundora, cuotas sin interés en Cardano con líneas de crédito y wallet",
    chrome: "Preprod · modo demo",
    shot: { light: "fundora.jpg", dark: "fundora.jpg" },
    focus: "left top",
  },
  {
    slug: "lycos",
    href: "https://github.com/NewtonSupreme/lycos-team-whatsapp-bot",
    kicker: "WhatsApp",
    title: "Lycos Team Bot",
    desc: "Bot del taller automotriz. Confirma citas y avisa cuando el vehículo está listo.",
    meta: "TypeScript · Next.js · Gemini",
    cta: "Ver repositorio ↗",
    alt: "Lycos Team Bot, chat de WhatsApp para citas del taller automotriz",
    chrome: "WhatsApp · Lycos Team",
    mock: "whatsapp",
  },
  {
    slug: "reconocimiento",
    href: "https://github.com/NewtonSupreme/Reconocimiento-Facial",
    kicker: "Visión",
    title: "Reconocimiento facial",
    desc: "Identificación sobre imagen y video, con el recuadro de detección en verde.",
    meta: "Python · OpenCV · IA",
    cta: "Ver repositorio ↗",
    alt: "Reconocimiento facial con recuadro de detección sobre una persona",
    chrome: "Analizando perfil",
    shot: { light: "reconocimiento.jpg", dark: "reconocimiento.jpg" },
    focus: "center 20%",
  },
  {
    slug: "smarttech",
    href: "https://github.com/NewtonSupreme/SmartTech-Panel",
    kicker: "Operaciones",
    title: "SmartTech Panel",
    desc: "Panel para inventario, precios y la operación diaria del comercio.",
    meta: "PHP · MySQL · Panel",
    cta: "Ver repositorio ↗",
    alt: "SmartTech Panel, tablero administrativo de productos e inventario",
    chrome: "Panel de control",
    shot: { light: "smarttech.jpg", dark: "smarttech.jpg" },
    focus: "left top",
  },
  {
    slug: "portafolio",
    href: "https://leandro-marquez.netlify.app/",
    kicker: "Marca",
    title: "Portafolio V2",
    desc: "Sitio personal en producción, con proyectos, experiencia y contacto directo.",
    meta: "HTML · CSS · JavaScript",
    cta: "Abrir portafolio ↗",
    alt: "Portafolio V2 de Leandro Márquez, sitio personal en producción",
    chrome: "leandro-marquez.netlify.app",
    shot: { light: "portfolio.jpg", dark: "portfolio.jpg" },
    focus: "center center",
  },
  {
    slug: "scraper",
    href: "https://github.com/NewtonSupreme/Web-Scraper-Python",
    kicker: "Datos",
    title: "Web Scraper",
    desc: "Extractor de blogs y catálogos, con tabla de precios y exportación a CSV.",
    meta: "Python · Tkinter · Datos",
    cta: "Ver repositorio ↗",
    alt: "Web Scraper en Python con tabla de libros, precios y exportación a CSV",
    chrome: "Scraper de libros",
    shot: { light: "scraper.jpg", dark: "scraper.jpg" },
    focus: "left top",
  },
];

function whatsapp(surface) {
  const ink = surface === "ink";
  const bg = ink ? "#0A0A0A" : "#F5F5F7";
  const head = ink ? "#111111" : "#FFFFFF";
  const name = ink ? "#FFFFFF" : "#000000";
  const line = ink ? "#FFFFFF" : "#000000";
  const incoming = ink ? "#111111" : "#FFFFFF";
  const incomingText = ink ? "#FFFFFF" : "#000000";
  const time = ink ? "#FFFFFF" : "#000000";
  const messages = [
    ["in", "¿Cupo hoy para cambio de aceite del Corolla?", "10:14"],
    ["out", "Sí. Hoy 4:30 pm o mañana 9:00 am. Incluye filtro.", "10:14"],
    ["in", "Hoy a las 4:30, por favor.", "10:15"],
    ["out", "Cita confirmada. Te aviso cuando esté listo.", "10:15"],
  ];
  const bubbles = messages
    .map(([side, text, clock]) => {
      const mine = side === "out";
      return `<div class="bubble ${mine ? "out" : "in"}">
        <p>${text}</p>
        <span>${clock}${mine ? `<i>✓</i>` : ""}</span>
      </div>`;
    })
    .join("");
  return `<div class="wa" style="--bg:${bg};--head:${head};--name:${name};--line:${line};--in:${incoming};--intext:${incomingText};--time:${time}">
    <header>
      <div class="avatar">LT</div>
      <div>
        <strong>Lycos Team</strong>
        <em><b>en línea</b> · taller</em>
      </div>
    </header>
    <div class="thread">${bubbles}</div>
    <footer>
      <div class="field">Escribe un mensaje</div>
      <div class="send">➤</div>
    </footer>
  </div>`;
}

function surfaceFor(mode, index) {
  const paper = mode === "dark" ? index % 2 === 0 : index % 2 === 1;
  return paper ? "paper" : "ink";
}

function screen(card, surface) {
  if (card.mock === "whatsapp") return whatsapp(surface);
  const src = file(card.shot[surface === "ink" ? "dark" : "light"]);
  const fit = card.fit || "cover";
  return `<img class="shot" alt="" src="${src}" style="object-fit:${fit};object-position:${card.focus}"/>`;
}

function cardHTML(card, mode, index) {
  const surface = surfaceFor(mode, index);
  const live = card.live ? `<span class="live"><i></i>En vivo</span>` : "";
  const pills = card.meta
    .split(" · ")
    .map((item) => `<span class="pill">${item}</span>`)
    .join("");
  return `<div class="wrap">
    <article class="card ${surface}">
      <div class="stage">${screen(card, surface)}</div>
      <div class="body">
        <div class="topline">
          <span class="url">${card.chrome}</span>
          ${live}
        </div>
        <p class="kicker"><span>${card.kicker}</span></p>
        <h2>${card.title}</h2>
        <p class="desc">${card.desc}</p>
        <div class="pills">${pills}</div>
        <div class="cta">${card.cta}</div>
      </div>
    </article>
  </div>`;
}

const css = `
@font-face {
  font-family: "Plus Jakarta Sans";
  src: url("file://${font}") format("truetype");
  font-weight: 100 900;
  font-style: normal;
}
* { box-sizing: border-box; }
html, body { margin: 0; background: transparent; }
body { font-family: "Plus Jakarta Sans", "Segoe UI", sans-serif; }
.wrap { width: 760px; padding: 18px 16px 36px; background: transparent; }
.card {
  border-radius: 36px;
  overflow: hidden;
}
.card.ink {
  background: #0A0A0A;
  color: #FFFFFF;
  box-shadow: 0 0 0 2px #FFFFFF, 0 18px 32px rgba(0,0,0,0.55);
}
.card.paper {
  background: #FFFFFF;
  color: #000000;
  box-shadow: 0 0 0 2px #000000, 0 18px 32px rgba(0,0,0,0.28);
}
.stage {
  position: relative;
  height: 470px;
  margin: 14px 14px 0;
  border-radius: 28px;
  overflow: hidden;
  background: #111111;
}
.ink .stage { box-shadow: 0 0 0 2px #FFFFFF, 0 16px 28px rgba(0,0,0,0.45); }
.paper .stage { box-shadow: 0 0 0 2px #000000, 0 16px 28px rgba(0,0,0,0.28); }
.shot { width: 100%; height: 100%; display: block; }
.topline {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
}
.url {
  border-radius: 999px;
  padding: 8px 16px;
  font-size: 18px;
  font-weight: 700;
  letter-spacing: -0.02em;
  max-width: 70%;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.ink .url { background: #FFFFFF; color: #000000; }
.paper .url { background: #0A0A0A; color: #FFFFFF; }
.live {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: #ACE524;
  color: #000000;
  border-radius: 999px;
  padding: 8px 14px;
  font-size: 18px;
  font-weight: 800;
  letter-spacing: -0.02em;
}
.live i { width: 10px; height: 10px; border-radius: 50%; background: #000000; display: block; }
.body { padding: 22px 22px 24px; }
.kicker { margin: 0; }
.kicker span {
  display: inline-flex;
  align-items: center;
  background: #ACE524;
  color: #000000;
  border-radius: 999px;
  padding: 8px 16px;
  font-size: 20px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
h2 {
  margin: 16px 0 0;
  font-size: 58px;
  line-height: 0.94;
  letter-spacing: -0.048em;
  font-weight: 800;
}
.desc {
  margin: 12px 0 0;
  font-size: 30px;
  line-height: 1.22;
  font-weight: 500;
  letter-spacing: -0.025em;
}
.pills { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 16px; }
.pill {
  border-radius: 999px;
  padding: 8px 14px;
  font-size: 20px;
  font-weight: 800;
  letter-spacing: -0.02em;
}
.ink .pill { background: #FFFFFF; color: #000000; }
.paper .pill { background: #0A0A0A; color: #FFFFFF; }
.cta {
  margin-top: 18px;
  height: 84px;
  border-radius: 999px;
  background: #ACE524;
  color: #000000;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  font-weight: 800;
  letter-spacing: -0.03em;
}
.wa { height: 100%; display: flex; flex-direction: column; background: var(--bg); }
.wa header { height: 78px; display: flex; align-items: center; gap: 14px; padding: 0 16px; background: var(--head); border-bottom: 2px solid var(--line); }
.avatar {
  width: 52px; height: 52px; border-radius: 50%;
  display: grid; place-items: center;
  background: #ACE524;
  color: #000000; font-weight: 800; font-size: 20px; letter-spacing: -0.04em;
}
.wa header strong { display: block; font-size: 24px; color: var(--name); letter-spacing: -0.03em; }
.wa header em { display: block; margin-top: 4px; font-style: normal; font-size: 16px; font-weight: 700; color: var(--name); }
.wa header em b {
  font-style: normal;
  background: #ACE524;
  color: #000000;
  border-radius: 999px;
  padding: 2px 8px;
}
.thread { flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 10px; padding: 12px 14px; }
.bubble { max-width: 92%; border-radius: 22px; padding: 12px 14px 8px; }
.bubble.in { align-self: flex-start; background: var(--in); color: var(--intext); border: 2px solid var(--line); border-top-left-radius: 6px; }
.bubble.out { align-self: flex-end; background: #ACE524; color: #000000; border-top-right-radius: 6px; }
.bubble p { margin: 0; font-size: 22px; line-height: 1.25; font-weight: 650; letter-spacing: -0.02em; }
.bubble span { display: flex; justify-content: flex-end; align-items: center; gap: 4px; margin-top: 4px; font-size: 15px; font-weight: 700; color: var(--time); }
.bubble.out span { color: #000000; }
.bubble i { font-style: normal; font-weight: 800; }
.wa footer { height: 72px; display: flex; align-items: center; gap: 10px; padding: 0 12px 12px; }
.field {
  flex: 1; height: 52px; border-radius: 999px; background: var(--head);
  border: 2px solid var(--line);
  display: flex; align-items: center; padding: 0 18px;
  font-size: 20px; color: var(--name); font-weight: 600;
}
.send {
  width: 52px; height: 52px; border-radius: 50%;
  display: grid; place-items: center;
  background: #ACE524; color: #000000; font-size: 20px; font-weight: 800;
}
`;

function pageFor(card, mode, index) {
  return `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body>${cardHTML(card, mode, index)}</body></html>`;
}

function toWebp(png, webp) {
  const code = `
from PIL import Image
im = Image.open(${JSON.stringify(png)}).convert("RGBA")
im.save(${JSON.stringify(webp)}, "WEBP", quality=88, method=6, exact=True)
print(im.size[0], im.size[1])
`;
  const run = spawnSync("python3", ["-c", code], { encoding: "utf-8" });
  if (run.status !== 0) throw new Error(run.stderr || "webp failed");
  const [w, h] = run.stdout.trim().split(/\s+/).map(Number);
  return { w, h };
}

const browser = await chromium.launch({
  channel: "chrome",
  headless: true,
  args: ["--allow-file-access-from-files"],
});
const page = await browser.newPage({
  viewport: { width: 900, height: 1400 },
  deviceScaleFactor: 2,
});
const only = process.argv[2];
const selected = only ? CARDS.filter((card) => card.slug === only) : CARDS;
if (only && selected.length === 0) throw new Error(`Tarjeta desconocida: ${only}`);
const manifest = !only && false ? {} : only && existsSync(manifestPath) ? JSON.parse(readFileSync(manifestPath, "utf8")) : {};

for (const card of selected) {
  for (const mode of ["dark", "light"]) {
    const index = CARDS.findIndex((item) => item.slug === card.slug);
    const htmlPath = `${tmp}/${card.slug}-${mode}.html`;
    writeFileSync(htmlPath, pageFor(card, mode, index));
    await page.goto(`file://${htmlPath}`, { waitUntil: "networkidle" });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(120);
    const png = `${tmp}/${card.slug}-${mode}.png`;
    await page.locator(".wrap").screenshot({ path: png, omitBackground: true });
    const webp = resolve(outDir, `${card.slug}-${mode}.webp`);
    const size = toWebp(png, webp);
    const cssW = size.w / 2;
    const cssH = size.h / 2;
    if (!manifest[card.slug]) {
      manifest[card.slug] = {
        href: card.href,
        alt: card.alt,
        width: cssW,
        height: cssH,
      };
    }
    console.log(`${card.slug}-${mode} ${size.w}x${size.h} css ${cssW}x${cssH}`);
  }
}
await browser.close();
writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + "\n");
console.log("manifest", manifestPath);
