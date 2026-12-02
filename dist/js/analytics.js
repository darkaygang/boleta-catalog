// Consent-based first-party measurement. No third-party SDK, fingerprint or URLs.
const key = "boleta-analytics";
const read = (name, fallback = null) => {
  try {
    return JSON.parse(localStorage.getItem(name)) ?? fallback;
  } catch {
    return fallback;
  }
};
const write = (name, value) => {
  try {
    localStorage.setItem(name, JSON.stringify(value));
  } catch {}
};
let session = null,
  visitor = null,
  activeMs = 0,
  sentSeconds = 0;
let lastTick = performance.now(),
  lastInteraction = performance.now(),
  lastSent = performance.now();
let disabled = false,
  visible = !document.hidden;
let pending = Promise.resolve();
export function setMetricsEditor(value) {
  tick();
  disabled = value;
  lastTick = lastInteraction = performance.now();
}
function allowed() {
  return (
    read(key) === true &&
    !disabled &&
    !new URLSearchParams(location.search).has("editor")
  );
}
function source() {
  const value = (
    new URLSearchParams(location.search).get("utm_source") || ""
  ).toLowerCase();
  const aliases = {
    ig: "instagram",
    instagram: "instagram",
    fb: "facebook",
    facebook: "facebook",
    wa: "whatsapp",
    whatsapp: "whatsapp",
    telegram: "telegram",
  };
  if (value) return aliases[value] || "other";
  if (!document.referrer) return "direct";
  try {
    const host = new URL(document.referrer).hostname;
    if (/(^|\.)instagram\.com$/.test(host)) return "instagram";
    if (/(^|\.)facebook\.com$/.test(host)) return "facebook";
    if (/(^|\.)whatsapp\.com$/.test(host)) return "whatsapp";
    if (host === "t.me") return "telegram";
    return host === location.hostname ? "direct" : "other";
  } catch {
    return "other";
  }
}
function send(payload) {
  if (!allowed()) return;
  pending = pending
    .then(async () => {
      if (!allowed()) return;
      const request = () =>
        fetch("/api/events", {
          method: "POST",
          credentials: "same-origin",
          keepalive: true,
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
      const response = await request();
      if (response.status === 409 && allowed()) {
        await new Promise((resolve) => setTimeout(resolve, 200));
        await request();
      }
    })
    .catch(() => {});
}
export function startMetrics() {
  if (!allowed() || session) return;
  session = crypto.randomUUID();
  visitor = read("boleta-metrics-visitor");
  if (typeof visitor !== "string" || !/^[a-f0-9-]{36}$/.test(visitor)) {
    visitor = crypto.randomUUID();
    write("boleta-metrics-visitor", visitor);
  }
  activeMs = 0;
  sentSeconds = 0;
  lastTick = lastInteraction = lastSent = performance.now();
  send({
    event: "page_view",
    session_id: session,
    visitor_id: visitor,
    source: source(),
    device: matchMedia("(pointer:coarse)").matches ? "mobile" : "desktop",
  });
}
export function recordEvent(event, properties = {}) {
  if (!allowed()) return;
  startMetrics();
  if (event === "page_view") return;
  send({
    event,
    session_id: session,
    ...(properties.product_id
      ? { product_id: String(properties.product_id) }
      : {}),
  });
}
function tick() {
  const now = performance.now();
  if (allowed() && session && visible) {
    activeMs += Math.max(0, Math.min(now, lastInteraction + 60000) - lastTick);
  }
  lastTick = now;
}
function flush() {
  tick();
  const seconds = Math.min(14400, Math.floor(activeMs / 1000));
  if (session && allowed() && seconds > sentSeconds) {
    send({
      event: "active_time",
      session_id: session,
      active_seconds: seconds,
    });
    sentSeconds = seconds;
  }
  lastSent = performance.now();
}
export function setMetricsConsent(value) {
  if (!value) flush();
  write(key, value === true);
  document.getElementById("metricsChoice")?.remove();
  if (value) startMetrics();
  else {
    session = visitor = null;
    activeMs = sentSeconds = 0;
    try {
      localStorage.removeItem("boleta-metrics-visitor");
    } catch {}
  }
}
for (const name of ["pointerdown", "keydown", "scroll", "touchstart"]) {
  window.addEventListener(
    name,
    () => {
      tick();
      lastInteraction = performance.now();
    },
    { passive: true },
  );
}
document.addEventListener("visibilitychange", () => {
  // Flush before hiding; never credit time spent in another tab.
  if (document.hidden) flush();
  visible = !document.hidden;
  lastTick = performance.now();
});
window.addEventListener("pagehide", flush);
window.addEventListener("pageshow", () => {
  lastTick = performance.now();
});
window.addEventListener("storage", (event) => {
  if (event.key === key && read(key) !== true) {
    session = null;
    activeMs = 0;
  }
});
setInterval(() => {
  tick();
  if (performance.now() - lastSent >= 30000) flush();
}, 5000);
export function offerMetrics() {
  startMetrics();
  if (read(key) !== null || new URLSearchParams(location.search).has("editor"))
    return;
  const box = document.createElement("aside");
  box.id = "metricsChoice";
  box.className = "metrics-choice";
  box.setAttribute("aria-label", "Métricas opcionales");
  box.innerHTML =
    '<p>¿Nos ayudas a mejorar BOLETA?</p><small>Medimos visitas y tiempo activo con un identificador aleatorio. Sin nombre ni teléfono. Puedes cambiarlo en Privacidad.</small><div><button class="small-button" data-metrics="yes">Permitir métricas</button><button class="small-button" data-metrics="no">Ahora no</button></div>';
  box.addEventListener("click", (event) => {
    const button = event.target.closest("[data-metrics]");
    if (button) setMetricsConsent(button.dataset.metrics === "yes");
  });
  document.body.append(box);
}

