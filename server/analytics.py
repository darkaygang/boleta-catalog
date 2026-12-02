"""Bounded first-party aggregates. No raw visitor IDs, IPs or URLs are persisted."""
import hashlib
import hmac
import math
import re
from datetime import datetime, timedelta, timezone

SOURCES = {"instagram", "facebook", "whatsapp", "telegram", "direct", "other"}
DEVICES = {"mobile", "desktop"}
ID = re.compile(r"[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}")


def validate_event(data, events):
    if not isinstance(data, dict) or set(data) - {"event", "product_id", "session_id", "visitor_id", "active_seconds", "source", "device"} or not isinstance(data.get("event"), str) or data.get("event") not in events:
        return False
    for key in ("session_id", "visitor_id"):
        if key in data and (not isinstance(data[key], str) or not ID.fullmatch(data[key])):
            return False
    if "product_id" in data and (not isinstance(data["product_id"], str) or not re.fullmatch(r"[\w-]{1,80}", data["product_id"])):
        return False
    if "source" in data and (not isinstance(data["source"], str) or data["source"] not in SOURCES):
        return False
    if "device" in data and (not isinstance(data["device"], str) or data["device"] not in DEVICES):
        return False
    if "active_seconds" in data and (type(data["active_seconds"]) is not int or not 0 <= data["active_seconds"] <= 14400):
        return False
    if data["event"] == "active_time" and not {"session_id", "active_seconds"} <= data.keys():
        return False
    return True


def digest(secret, value):
    return hmac.new(secret.encode(), value.encode(), hashlib.sha256).digest()


def add_visitor(registers, hashed):
    # HyperLogLog with 1024 registers, approximately 3.3% standard error.
    value = int.from_bytes(hashed[:8], "big")
    index, remainder = value >> 54, value & ((1 << 54) - 1)
    registers[index] = max(registers[index], 55 - remainder.bit_length())


def estimate(registers):
    m = len(registers)
    value = (0.7213 / (1 + 1.079 / m)) * m * m / sum(2 ** -r for r in registers)
    zeros = registers.count(0)
    if value <= 2.5 * m and zeros:
        value = m * math.log(m / zeros)
    return round(value)


def record(state, data, stamp, secret):
    instant = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    local = instant.astimezone(timezone(timedelta(hours=-4)))
    day, month = local.strftime("%Y-%m-%d"), local.strftime("%Y-%m")
    epoch = instant.timestamp()
    stats = state["stats"]
    stats.setdefault("started_at", stamp)
    months = stats.setdefault("monthly", {})
    row = months.setdefault(month, {"page_views": 0, "sessions": 0, "active_seconds": 0, "events": {}, "sources": {}, "devices": {}, "products": {}, "daily": {}, "visitors": [0] * 1024})
    sessions = stats.setdefault("active_sessions", {})
    # Expire after two hours without a heartbeat, at most 2000 live page sessions.
    sessions = {k: v for k, v in sessions.items() if epoch - v.get("seen", v["at"]) < 7200}
    stats["active_sessions"] = sessions
    sid = digest(secret, "session:" + data["session_id"]).hex()[:32] if data.get("session_id") else None
    label = data["event"]
    if label == "active_time":
        session = sessions.get(sid)
        if not session:
            return
        session["seen"] = epoch
        seconds = min(data["active_seconds"], max(0, int(epoch - session["at"]) + 2))
        delta = max(0, seconds - session["seconds"])
        session["seconds"] += delta
        origin = months.get(session["month"])
        if origin:
            origin["active_seconds"] += delta
            origin["daily"][session["day"]]["active_seconds"] += delta
        return
    if label == "page_view":
        if sid and sid in sessions:
            return
        row["page_views"] += 1
        row["sessions"] += 1
        if sid:
            sessions[sid] = {"at": epoch, "month": month, "day": day, "seconds": 0}
            if len(sessions) > 2000:
                del sessions[min(sessions, key=lambda key: sessions[key]["at"])]
        if data.get("visitor_id"):
            add_visitor(row["visitors"], digest(secret, month + ":" + data["visitor_id"]))
        for field, target, default in (("source", "sources", "direct"), ("device", "devices", "desktop")):
            key = data.get(field, default)
            row[target][key] = row[target].get(key, 0) + 1
    day_row = row["daily"].setdefault(day, {"visits": 0, "active_seconds": 0, "events": 0})
    day_row["visits"] += int(label == "page_view")
    day_row["events"] += 1
    row["events"][label] = row["events"].get(label, 0) + 1
    pid = data.get("product_id")
    if pid and label in {"view_product", "add_to_selection"} and (pid in row["products"] or len(row["products"]) < 500):
        if any(str(p["id"]) == pid for p in state["products"]):
            product = row["products"].setdefault(pid, {"views": 0, "adds": 0})
            product["views" if label == "view_product" else "adds"] += 1
    stats["events"][label] = stats["events"].get(label, 0) + 1
    stats["daily"][day] = stats["daily"].get(day, 0) + 1
    stats["daily"] = dict(sorted(stats["daily"].items())[-366:])
    stats["monthly"] = dict(sorted(months.items())[-13:])
    stats["totals"] += 1


def report(state, month):
    stats = state["stats"]
    raw = stats.get("monthly", {}).get(month, {})
    result = {k: raw.get(k, {} if k in {"events", "sources", "devices", "daily"} else 0) for k in ("page_views", "sessions", "active_seconds", "events", "sources", "devices", "daily")}
    result["unique_visitors_estimate"] = estimate(raw["visitors"]) if "visitors" in raw else 0
    result["avg_active_seconds"] = round(result["active_seconds"] / result["sessions"], 1) if result["sessions"] else 0
    titles = {str(p["id"]): p.get("title") or p.get("name") or str(p["id"]) for p in state["products"]}
    result["products"] = sorted([{"id": key, "title": titles.get(key, key), **value} for key, value in raw.get("products", {}).items()], key=lambda p: (p["views"], p["adds"]), reverse=True)[:20]
    result["started_at"] = stats.get("started_at")
    return {"totals": stats["totals"], "events": stats["events"], "daily": stats["daily"], "leads_count": len(state["leads"]), "months": sorted(set(stats.get("monthly", {})) | {month}, reverse=True), "selected_month": month, "monthly": result, "note": "Solo navegación consentida desde la activación. Visitas = cargas de página; visitantes = navegadores estimados, no personas identificadas. Tiempo activo con pestaña visible e interacción reciente (60 s). Los clics no confirman conversaciones ni ventas. Fechas de Venezuela; no hay datos de tiempo retroactivos."}

