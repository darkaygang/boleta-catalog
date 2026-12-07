// Pure reference-price math. Historical independent product prices are untouched.
const positive = (value) =>
  typeof value !== "boolean" &&
  value !== null &&
  value !== "" &&
  Number.isFinite(Number(value)) &&
  Number(value) > 0
    ? Number(value)
    : null;
function datedRate(value, date) {
  if (!positive(value) || !/^\d{4}-\d{2}-\d{2}$/.test(date || "")) return null;
  const parsed = new Date(date + "T00:00:00Z");
  return !Number.isNaN(parsed.valueOf()) &&
    parsed.toISOString().slice(0, 10) === date
    ? Number(value)
    : null;
}
const cents = (value) => Math.round((value + Number.EPSILON) * 100) / 100;
export function quotePayment(base, payment = {}, pending = false) {
  const baseUsd = positive(base);
  if (baseUsd === null) return null;
  const mode =
    payment.conversion_mode === "usdt_to_bcv" ? "usdt_to_bcv" : "bcv";
  const bcvRate = datedRate(payment.bcv_rate, payment.bcv_date);
  const usdtRate = datedRate(payment.usdt_rate, payment.usdt_date);
  const rate = mode === "usdt_to_bcv" ? usdtRate : bcvRate;
  const bs = rate === null ? null : cents(baseUsd * rate);
  const referenceBcvUsd =
    mode === "usdt_to_bcv" && bs !== null && bcvRate !== null
      ? bs / bcvRate
      : null;
  const rawPercent = positive(payment.deposit_percent);
  const depositPercent =
    !pending && rawPercent !== null && rawPercent <= 100 ? rawPercent : null;
  const fraction = depositPercent === null ? null : depositPercent / 100;
  const depositBaseUsd = fraction === null ? null : cents(baseUsd * fraction);
  const depositBs =
    fraction === null || bs === null ? null : cents(bs * fraction);
  return {
    mode,
    baseUsd,
    bs,
    referenceBcvUsd,
    bcvRate,
    usdtRate,
    bcvDate: bcvRate === null ? null : payment.bcv_date,
    usdtDate: usdtRate === null ? null : payment.usdt_date,
    pending,
    depositPercent,
    depositBaseUsd,
    depositBs,
    balanceBaseUsd:
      depositBaseUsd === null ? null : cents(baseUsd - depositBaseUsd),
    balanceBs: depositBs === null ? null : cents(bs - depositBs),
  };
}
export const moneyBs = (n) =>
  `Bs. ${Number(n).toLocaleString("es-VE", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
export const moneyUsd = (n) =>
  `$${Number(n).toLocaleString("es-VE", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} USD`;
export function quoteRates(quote) {
  if (!quote) return "";
  const parts = [];
  if (quote.mode === "usdt_to_bcv" && quote.usdtRate !== null)
    parts.push(
      `Tasa USDT configurada: ${moneyBs(quote.usdtRate)}/USD base · ${quote.usdtDate}`,
    );
  if (quote.bcvRate !== null)
    parts.push(`Tasa BCV: ${moneyBs(quote.bcvRate)}/USD · ${quote.bcvDate}`);
  return parts.join(". ");
}
export function quoteConversion(quote) {
  if (!quote) return "";
  if (quote.referenceBcvUsd !== null)
    return `Ref. BCV: ${quote.catalogReference ? "$" + quote.referenceBcvUsd.toLocaleString("es-VE", { maximumFractionDigits: 0 }) + " USD" : moneyUsd(quote.referenceBcvUsd)}`;
  if (quote.mode === "usdt_to_bcv") return "Ref. BCV por confirmar";
  return quote.bcvRate !== null ? `Ref. BCV: ${moneyUsd(quote.baseUsd)}` : "";
}

export function catalogReference(base) {
  const usd = positive(base);
  return usd === null ? null : Math.ceil(cents(usd + 5));
}

export function offerReference(product) {
  return product?.offer_enabled === true
    ? positive(product.offer_bcv_price)
    : null;
}
export function referenceLabel(value) {
  return `$${Number(value).toLocaleString("es-VE", { minimumFractionDigits: 0, maximumFractionDigits: 2 })} ref. BCV`;
}
export function productCatalogQuote(product, payment = {}) {
  const offer = offerReference(product);
  if (product?.offer_enabled === true && offer === null) return null;
  if (offer === null)
    return quoteCatalogPayment(product?.numeric_usd ?? product?.price, payment);
  const bcvRate = datedRate(payment.bcv_rate, payment.bcv_date);
  return {
    offer: true,
    baseUsd: null,
    referenceBcvUsd: offer,
    bcvRate,
    bcvDate: bcvRate === null ? null : payment.bcv_date,
    bs: bcvRate === null ? null : cents(offer * bcvRate),
  };
}
export function catalogSelectionPrices(rows) {
  let normalUsd = 0,
    normalReference = 0,
    offerTotal = 0,
    pending = false;
  for (const { product, quantity } of rows) {
    if (!product || !Number.isInteger(quantity) || quantity < 1) {
      pending = true;
      continue;
    }
    const offer = offerReference(product);
    if (product.offer_enabled === true && offer === null) {
      pending = true;
      continue;
    }
    if (offer !== null) {
      offerTotal += offer * quantity;
      continue;
    }
    const base = positive(product.numeric_usd ?? product.price);
    if (base === null) {
      pending = true;
      continue;
    }
    normalUsd += base * quantity;
    normalReference += catalogReference(base) * quantity;
  }
  return {
    total: cents(normalUsd),
    normalReference: cents(normalReference),
    offerReference: cents(offerTotal),
    reference: cents(normalReference + offerTotal),
    pending,
  };
}

export function quoteCatalogPayment(
  base,
  payment = {},
  pending = false,
  reference = catalogReference(base),
) {
  const quote = quotePayment(base, payment, pending);
  if (!quote) return null;
  const fraction =
    quote.depositPercent === null ? null : quote.depositPercent / 100;
  const depositReferenceUsd =
    fraction === null ? null : cents(reference * fraction);
  const bs = quote.bcvRate === null ? null : cents(reference * quote.bcvRate);
  const depositBs =
    fraction === null || bs === null ? null : cents(bs * fraction);
  return {
    ...quote,
    catalogReference: true,
    referenceBcvUsd: reference,
    depositReferenceUsd,
    balanceReferenceUsd:
      depositReferenceUsd === null
        ? null
        : cents(reference - depositReferenceUsd),
    bs,
    depositBs,
    balanceBs: depositBs === null ? null : cents(bs - depositBs),
  };
}

