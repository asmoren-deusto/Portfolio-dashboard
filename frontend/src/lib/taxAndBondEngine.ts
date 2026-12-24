import type { Position } from './mockData'

export type TaxRegimeType = 'traspasable' | 'epsv' | 'direct_tax' | 'cash'

export interface BasqueTaxBreakdown {
  taxableGain: number
  taxAmount: number
  effectiveRatePct: number
  netProceedsAfterTax: number
  lossCarryForwardCredit: number
  brackets: Array<{ label: string; ratePct: number; taxedBase: number; quota: number }>
}

/**
 * Escala oficial de la Base Imponible del Ahorro — Haciendas Forales del País Vasco (Bizkaia / Gipuzkoa / Álava).
 * 0 - 2.500 €: 20%
 * 2.500 - 10.000 €: 21%
 * 10.000 - 15.000 €: 22%
 * 15.000 - 30.000 €: 23%
 * > 30.000 €: 25%
 */
const BASQUE_SAVINGS_BRACKETS = [
  { upTo: 2500, rate: 0.20, label: 'Hasta 2.500 €' },
  { upTo: 10000, rate: 0.21, label: '2.500 € – 10.000 €' },
  { upTo: 15000, rate: 0.22, label: '10.000 € – 15.000 €' },
  { upTo: 30000, rate: 0.23, label: '15.000 € – 30.000 €' },
  { upTo: Infinity, rate: 0.25, label: 'Más de 30.000 €' },
]

export function calculateBasqueSavingsTax(gainEur: number, grossSaleAmount = 0): BasqueTaxBreakdown {
  if (gainEur <= 0) {
    // Una minusvalía compensa ganancias patrimoniales durante los 4 ejercicios siguientes (ahorro mín. 20%)
    const lossAbs = Math.abs(gainEur)
    return {
      taxableGain: 0,
      taxAmount: 0,
      effectiveRatePct: 0,
      netProceedsAfterTax: grossSaleAmount,
      lossCarryForwardCredit: Math.round(lossAbs * 0.20 * 100) / 100,
      brackets: [],
    }
  }

  let remaining = gainEur
  let prevCap = 0
  let totalQuota = 0
  const brackets: BasqueTaxBreakdown['brackets'] = []

  for (const b of BASQUE_SAVINGS_BRACKETS) {
    if (remaining <= 0) break
    const width = b.upTo - prevCap
    const slice = Math.min(remaining, width)
    const quota = slice * b.rate
    totalQuota += quota
    brackets.push({
      label: b.label,
      ratePct: Math.round(b.rate * 100),
      taxedBase: Math.round(slice * 100) / 100,
      quota: Math.round(quota * 100) / 100,
    })
    remaining -= slice
    prevCap = b.upTo
  }

  const taxRounded = Math.round(totalQuota * 100) / 100
  const effRate = gainEur > 0 ? (taxRounded / gainEur) * 100 : 0

  return {
    taxableGain: Math.round(gainEur * 100) / 100,
    taxAmount: taxRounded,
    effectiveRatePct: Math.round(effRate * 100) / 100,
    netProceedsAfterTax: Math.round((grossSaleAmount - taxRounded) * 100) / 100,
    lossCarryForwardCredit: 0,
    brackets,
  }
}

export function classifyPositionTaxRegime(pos: {
  isin?: string | null
  asset_type?: string | null
  name?: string | null
}): {
  regime: TaxRegimeType
  badgeLabel: string
  shortDesc: string
} {
  const isin = (pos.isin || '').toUpperCase()
  const type = (pos.asset_type || '').toLowerCase()

  if (type === 'cash' || isin.startsWith('CASH')) {
    return {
      regime: 'cash',
      badgeLabel: 'Liquidez EUR',
      shortDesc: 'Principal disponible sin plusvalía; intereses remunerados tributan en Base del Ahorro.',
    }
  }

  if (type === 'epsv' || isin.startsWith('0192') || isin === '0201G') {
    return {
      regime: 'epsv',
      badgeLabel: 'Régimen Foral EPSV',
      shortDesc: 'Deducción en Base General hasta 5.000 €/año y rescate en capital al 60% (>2 años).',
    }
  }

  if (type === 'fund') {
    return {
      regime: 'traspasable',
      badgeLabel: 'Traspaso Exento 0%',
      shortDesc: 'Fondo traspasable sin peaje fiscal (diferimiento indefinido mientras no reembolses a cuenta).',
    }
  }

  return {
    regime: 'direct_tax',
    badgeLabel: 'Tributación al Vender',
    shortDesc: 'Sin régimen de traspaso: al vender tributa en Base del Ahorro Foral (20%–25%) o compensa pérdidas.',
  }
}

export interface SpanishBondAnalytics {
  nominalEur: number
  couponRatePct: number
  annualGrossCouponEur: number
  annualNetCouponEur: number
  accruedPct: number
  accruedEur: number
  dirtyPricePct: number
  cleanPricePct: number
  purchaseDirtyPct: number
  nextCouponDateStr: string
  daysToNextCoupon: number
  cycleProgressPct: number
  yearsToMaturity: number
  ytmCurrentPct: number
  ytmPurchasePct: number
  modifiedDurationYears: number
  rateCut50bpGainEur: number
  rateHike50bpLossEur: number
  totalRemainingCouponsGrossEur: number
  redemptionPrincipalEur: number
}

function addBusinessDaysSimple(start: Date, bizDays: number): Date {
  const d = new Date(start.getFullYear(), start.getMonth(), start.getDate(), 12, 0, 0)
  let added = 0
  while (added < bizDays) {
    d.setDate(d.getDate() + 1)
    const dow = d.getDay()
    if (dow !== 0 && dow !== 6) added++
  }
  return d
}

function solveBondYtm(dirtyPricePerUnit: number, settleDate: Date): { ytm: number; modDuration: number } {
  const couponPerUnit = 0.0575
  const maturityYear = 2032
  const cashflows: Array<{ tYears: number; cf: number }> = []

  const curYear = settleDate.getFullYear()
  const july30ThisYear = new Date(curYear, 6, 30, 12, 0, 0)
  const firstCouponYear = settleDate < july30ThisYear ? curYear : curYear + 1

  for (let y = firstCouponYear; y <= maturityYear; y++) {
    const cfDate = new Date(y, 6, 30, 12, 0, 0)
    const diffDays = (cfDate.getTime() - settleDate.getTime()) / (1000 * 3600 * 24)
    const tYears = Math.max(0.001, diffDays / 365.2425)
    const cf = y === maturityYear ? 1.0 + couponPerUnit : couponPerUnit
    cashflows.push({ tYears, cf })
  }

  if (cashflows.length === 0 || dirtyPricePerUnit <= 0) {
    return { ytm: 0, modDuration: 0 }
  }

  // Newton-Raphson for YTM: sum(cf_i / (1 + y)^t_i) = dirtyPricePerUnit
  let y = 0.03
  for (let iter = 0; iter < 40; iter++) {
    let pv = 0
    let dpv = 0
    for (const { tYears, cf } of cashflows) {
      const disc = Math.pow(1 + y, tYears)
      pv += cf / disc
      dpv -= (tYears * cf) / (disc * (1 + y))
    }
    const err = pv - dirtyPricePerUnit
    if (Math.abs(err) < 1e-8 || Math.abs(dpv) < 1e-10) break
    y = Math.max(-0.05, Math.min(0.25, y - err / dpv))
  }

  let macNum = 0
  let pvCheck = 0
  for (const { tYears, cf } of cashflows) {
    const pvCf = cf / Math.pow(1 + y, tYears)
    macNum += tYears * pvCf
    pvCheck += pvCf
  }
  const macDuration = pvCheck > 0 ? macNum / pvCheck : 0
  const modDuration = macDuration / (1 + y)

  return { ytm: y * 100, modDuration }
}

/**
 * Analítica exacta ICMA Act/Act + TIR a Vencimiento + Duración Modificada para ES0000012411
 * (Bonos del Estado Español 5,75% Vto. 30/07/2032).
 */
export function computeSpanishBondAnalytics(pos: Position, nowDate?: Date): SpanishBondAnalytics | null {
  if (!pos || pos.isin !== 'ES0000012411') return null

  const now = nowDate || new Date()
  const settle = addBusinessDaysSimple(now, 2) // Liquidación T+2 estándar renta fija europea
  const nominalEur = pos.shares || 3546.79
  const couponRatePct = 5.75
  const annualGrossCouponEur = Math.round(nominalEur * 0.0575 * 100) / 100
  const annualNetCouponEur = Math.round(annualGrossCouponEur * 0.81 * 100) / 100 // Retención estándar cupón 19%

  const sy = settle.getFullYear()
  const july30ThisYear = new Date(sy, 6, 30, 12, 0, 0)
  const lastCoupon = settle >= july30ThisYear ? july30ThisYear : new Date(sy - 1, 6, 30, 12, 0, 0)
  const nextCoupon = settle >= july30ThisYear ? new Date(sy + 1, 6, 30, 12, 0, 0) : july30ThisYear

  const elapsedDays = Math.max(0, Math.round((settle.getTime() - lastCoupon.getTime()) / (1000 * 3600 * 24)))
  const periodDays = Math.max(1, Math.round((nextCoupon.getTime() - lastCoupon.getTime()) / (1000 * 3600 * 24)))
  const daysToNextCoupon = Math.max(0, Math.round((nextCoupon.getTime() - now.getTime()) / (1000 * 3600 * 24)))

  const accruedPerUnit = 0.0575 * (elapsedDays / periodDays)
  const accruedPct = Math.round(accruedPerUnit * 100 * 1000) / 1000
  const accruedEur = Math.round(nominalEur * accruedPerUnit * 100) / 100

  const dirtyPerUnit = pos.current_price || 1.14
  const cleanPerUnit = Math.max(0, dirtyPerUnit - accruedPerUnit)
  const dirtyPricePct = Math.round(dirtyPerUnit * 100 * 100) / 100
  const cleanPricePct = Math.round(cleanPerUnit * 100 * 100) / 100
  const purchaseDirtyPct = Math.round((pos.avg_cost || 1.12806) * 100 * 100) / 100

  const maturityDate = new Date(2032, 6, 30, 12, 0, 0)
  const yearsToMaturity = Math.max(0, (maturityDate.getTime() - now.getTime()) / (1000 * 3600 * 24 * 365.2425))
  const remainingCouponsCount = Math.max(0, 2032 - nextCoupon.getFullYear() + 1)
  const totalRemainingCouponsGrossEur = Math.round(remainingCouponsCount * annualGrossCouponEur * 100) / 100

  const { ytm: ytmCurrentPct, modDuration } = solveBondYtm(dirtyPerUnit, settle)
  const purchaseDate = new Date(2026, 9, 28, 12, 0, 0) // T+2 from 2026-10-26 purchase
  const { ytm: ytmPurchasePct } = solveBondYtm(pos.avg_cost || 1.12806, purchaseDate)

  const currentVal = pos.current_value || nominalEur * dirtyPerUnit
  // ΔP/P ≈ -D_mod * Δy (para ±0.50% = ±0.005)
  const shock50bp = currentVal * modDuration * 0.005

  return {
    nominalEur: Math.round(nominalEur * 100) / 100,
    couponRatePct,
    annualGrossCouponEur,
    annualNetCouponEur,
    accruedPct,
    accruedEur,
    dirtyPricePct,
    cleanPricePct,
    purchaseDirtyPct,
    nextCouponDateStr: `30 jul ${nextCoupon.getFullYear()}`,
    daysToNextCoupon,
    cycleProgressPct: Math.min(100, Math.round((elapsedDays / periodDays) * 100)),
    yearsToMaturity: Math.round(yearsToMaturity * 100) / 100,
    ytmCurrentPct: Math.round(ytmCurrentPct * 100) / 100,
    ytmPurchasePct: Math.round(ytmPurchasePct * 100) / 100,
    modifiedDurationYears: Math.round(modDuration * 100) / 100,
    rateCut50bpGainEur: Math.round(shock50bp * 100) / 100,
    rateHike50bpLossEur: Math.round(shock50bp * 100) / 100,
    totalRemainingCouponsGrossEur,
    redemptionPrincipalEur: Math.round(nominalEur * 100) / 100,
  }
}
