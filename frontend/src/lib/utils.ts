import { clsx, type ClassValue } from 'clsx'
import { getAssetCleanName } from './assetMetadata'

export function cn(...inputs: ClassValue[]) {
  return clsx(inputs)
}

export const PALETTE_LIGHT = [
  '#3b82f6', // blue
  '#10b981', // emerald
  '#f59e0b', // amber
  '#8b5cf6', // violet
  '#ec4899', // pink
  '#06b6d4', // cyan
  '#f97316', // orange
  '#6366f1', // indigo
  '#14b8a6', // teal
  '#84cc16', // lime
  '#e11d48', // rose
  '#64748b', // slate
]

export const PALETTE_DARK = [
  '#3b82f6', // vibrant royal blue
  '#10b981', // vibrant emerald
  '#f59e0b', // warm radiant amber
  '#8b5cf6', // luminous violet
  '#f43f5e', // vivid coral rose
  '#06b6d4', // crisp cyan
  '#f97316', // bright orange
  '#6366f1', // vivid indigo
  '#14b8a6', // clear teal
  '#84cc16', // fresh lime
  '#ec4899', // radiant pink
  '#64748b', // balanced slate
]

export const PALETTE = PALETTE_LIGHT

export type AssetFamily = 'equity_fund' | 'epsv' | 'fixed_income' | 'cash' | 'crypto' | 'commodity' | 'stock'

const FIXED_INCOME_ISINS = new Set(['ES0000012411', 'LU0840158819', 'LU1623762843', 'ES0140794001', 'LU0840158496', 'LU1915698069'])
const CASH_ISINS = new Set(['CASH_TR_EUR', 'CASH_MYINVESTOR_EUR', 'CASH_TRASPASO', 'FR0000989626', 'ES0113900J37'])

export function getAssetFamily(pos: { isin?: string; name?: string; asset_type?: string | null }): AssetFamily {
  const isin = (pos.isin || '').toUpperCase()
  const type = (pos.asset_type || '').toLowerCase()
  const name = (pos.name || '').toLowerCase()

  if (type === 'crypto' || isin.startsWith('BTC') || name.includes('bitcoin')) return 'crypto'
  if (type === 'cash' || isin.startsWith('CASH') || CASH_ISINS.has(isin) || name.includes('liquidez') || name.includes('monetario') || name.includes('trésorerie')) return 'cash'
  if (type === 'epsv' || isin.startsWith('0192') || isin === '0201G' || name.includes('epsv')) return 'epsv'
  if (type === 'bond' || FIXED_INCOME_ISINS.has(isin) || name.includes('bond') || name.includes('bono') || name.includes('credit') || name.includes('renta fija')) return 'fixed_income'
  if (type === 'etc' || isin === 'IE00B4ND3602' || name.includes('gold') || name.includes('oro')) return 'commodity'
  if (type === 'stock') return 'stock'
  return 'equity_fund'
}

const FAMILY_PALETTE_LIGHT: Record<AssetFamily, string[]> = {
  equity_fund:  ['#2563eb', '#3b82f6', '#0ea5e9', '#4f46e5', '#6366f1', '#0284c7', '#60a5fa', '#818cf8'],
  epsv:         ['#7c3aed', '#8b5cf6', '#a855f7'],
  fixed_income: ['#059669', '#10b981', '#34d399', '#047857'],
  cash:         ['#64748b', '#94a3b8', '#475569'],
  crypto:       ['#F7931A', '#ea580c', '#fb923c'],
  commodity:    ['#d97706', '#f59e0b', '#b45309'],
  stock:        ['#e11d48', '#f43f5e', '#fb7185'],
}

const FAMILY_PALETTE_DARK: Record<AssetFamily, string[]> = {
  equity_fund:  ['#3b82f6', '#60a5fa', '#38bdf8', '#6366f1', '#818cf8', '#0ea5e9', '#2563eb', '#93c5fd'],
  epsv:         ['#8b5cf6', '#a78bfa', '#c084fc'],
  fixed_income: ['#10b981', '#34d399', '#6ee7b7', '#059669'],
  cash:         ['#94a3b8', '#64748b', '#cbd5e1'],
  crypto:       ['#F7931A', '#fb923c', '#f59e0b'],
  commodity:    ['#f59e0b', '#fbbf24', '#d97706'],
  stock:        ['#f43f5e', '#fb7185', '#fda4af'],
}

export function getAssetTypeColor(type: string, theme: 'light' | 'dark' = 'light'): string {
  const pal = theme === 'dark' ? FAMILY_PALETTE_DARK : FAMILY_PALETTE_LIGHT
  switch ((type || '').toLowerCase()) {
    case 'epsv': return pal.epsv[0]
    case 'bond':
    case 'fund_rf':
    case 'fixed_income': return pal.fixed_income[0]
    case 'cash': return pal.cash[0]
    case 'crypto': return pal.crypto[0]
    case 'etc':
    case 'commodity': return pal.commodity[0]
    case 'stock': return pal.stock[0]
    case 'etf': return pal.equity_fund[2]
    default: return pal.equity_fund[0]
  }
}

/**
 * Single source of truth for asset colors shared across Overview donut chart,
 * table dots, and mini-donuts. Assets of the same type share a cohesive color family.
 */
export function getAssetColorMap(
  positions: Array<{ isin: string; name?: string; asset_type?: string | null; current_value?: number }>,
  theme: 'light' | 'dark' = 'light'
): Record<string, string> {
  const pal = theme === 'dark' ? FAMILY_PALETTE_DARK : FAMILY_PALETTE_LIGHT
  const counters: Record<AssetFamily, number> = {
    equity_fund: 0, epsv: 0, fixed_income: 0, cash: 0, crypto: 0, commodity: 0, stock: 0,
  }
  const map: Record<string, string> = {}
  // Sort deterministically by value desc so largest positions always receive the primary shade
  const ordered = [...positions].sort((a, b) => (b.current_value ?? 0) - (a.current_value ?? 0))
  for (const p of ordered) {
    const fam = getAssetFamily(p)
    if (fam === 'crypto' && (p.isin === 'BTC-EUR' || p.isin.toUpperCase().startsWith('BTC'))) {
      map[p.isin] = '#F7931A'
    } else {
      const shades = pal[fam]
      map[p.isin] = shades[counters[fam] % shades.length]
      counters[fam]++
    }
  }
  return map
}

export function getAssetTypeStripeClasses(
  pos: { isin?: string; name?: string; asset_type?: string | null },
  isUpdated = false
): string {
  const fam = getAssetFamily(pos)
  switch (fam) {
    case 'epsv':
      return isUpdated
        ? 'bg-violet-500 shadow-[0_0_2.5px_rgba(139,92,246,0.3)]'
        : 'bg-violet-300/60 dark:bg-violet-500/30'
    case 'fixed_income':
      return isUpdated
        ? 'bg-emerald-500 shadow-[0_0_2.5px_rgba(16,185,129,0.3)]'
        : 'bg-emerald-300/60 dark:bg-emerald-500/30'
    case 'cash':
      return isUpdated
        ? 'bg-slate-500 shadow-[0_0_2.5px_rgba(100,116,139,0.25)]'
        : 'bg-slate-300/60 dark:bg-slate-500/30'
    case 'crypto':
      return isUpdated
        ? 'bg-[#F7931A] shadow-[0_0_2.5px_rgba(247,147,26,0.35)]'
        : 'bg-orange-300/60 dark:bg-orange-500/30'
    case 'commodity':
      return isUpdated
        ? 'bg-amber-500 shadow-[0_0_2.5px_rgba(245,158,11,0.3)]'
        : 'bg-amber-300/60 dark:bg-amber-500/30'
    case 'stock':
      return isUpdated
        ? 'bg-rose-500 shadow-[0_0_2.5px_rgba(244,63,94,0.3)]'
        : 'bg-rose-300/60 dark:bg-rose-500/30'
    default:
      return isUpdated
        ? 'bg-blue-500 shadow-[0_0_2.5px_rgba(59,130,246,0.3)]'
        : 'bg-blue-300/60 dark:bg-blue-500/30'
  }
}

export const ASSET_TYPE_LABELS: Record<string, string> = {
  fund: 'Fondo de Inversión',
  epsv: 'Plan de Previsión (EPSV)',
  etf: 'ETF',
  stock: 'Acción',
  bond: 'Bono / Renta Fija',
  etc: 'ETC (Oro / Materias Primas)',
  crypto: 'Criptomoneda',
  cash: 'Liquidez',
}

export const fmt = {
  currency(val: number | null | undefined, currency = 'EUR'): string {
    if (val === null || val === undefined || isNaN(val)) return '—'
    return new Intl.NumberFormat('es-ES', {
      style: 'currency',
      currency: currency || 'EUR',
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(val)
  },

  price(val: number | null | undefined, currency = 'USD', decimals?: number): string {
    if (val === null || val === undefined || isNaN(val)) return '—'
    const symbol = currency === 'EUR' ? '€' : currency === 'USD' ? '$' : currency
    const d = decimals !== undefined ? decimals : (val > 0 && val < 5 ? 4 : 2)
    return `${val.toLocaleString('es-ES', { minimumFractionDigits: d, maximumFractionDigits: d })} ${symbol}`
  },

  pct(val: number | null | undefined, showPlus = true, decimals = 2): string {
    if (val === null || val === undefined || isNaN(val)) return '—'
    const eps = 0.5 * Math.pow(10, -decimals)
    const normalized = Math.abs(val) < eps ? 0 : val
    const sign = showPlus && normalized > 0 ? '+' : ''
    return `${sign}${normalized.toFixed(decimals)}%`
  },

  ratio(val: number | null | undefined, decimals = 2): string {
    if (val === null || val === undefined || isNaN(val)) return '—'
    return val.toFixed(decimals)
  },

  num(val: number | null | undefined, decimals = 2): string {
    if (val === null || val === undefined || isNaN(val)) return '—'
    return val.toLocaleString('es-ES', {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    })
  },

  volume(vol: number | null | undefined): string {
    if (!vol || isNaN(vol) || vol <= 0) return '—'
    if (vol >= 1_000_000_000) {
      return `${(vol / 1_000_000_000).toFixed(2)} B`
    }
    if (vol >= 1_000_000) {
      return `${(vol / 1_000_000).toFixed(1)} M`
    }
    if (vol >= 1_000) {
      return `${(vol / 1_000).toFixed(1)} K`
    }
    return vol.toLocaleString('es-ES')
  },

  date(dateStr: string | null | undefined): string {
    if (!dateStr) return '—'
    try {
      const cleanStr = dateStr.includes('T') ? dateStr : `${dateStr}T12:00:00`
      const d = new Date(cleanStr)
      if (isNaN(d.getTime())) return dateStr
      return d.toLocaleDateString('es-ES', {
        day: '2-digit',
        month: 'short',
        year: 'numeric',
      })
    } catch {
      return dateStr
    }
  },

  dateShort(dateStr: string | null | undefined): string {
    if (!dateStr) return '—'
    try {
      const cleanStr = dateStr.includes('T') ? dateStr : `${dateStr}T12:00:00`
      const d = new Date(cleanStr)
      if (isNaN(d.getTime())) return dateStr
      return d.toLocaleDateString('es-ES', {
        day: '2-digit',
        month: 'short',
      })
    } catch {
      return dateStr
    }
  },

  marketCap(cap: number | null | undefined, currency = 'USD'): string {
    if (!cap || isNaN(cap) || cap <= 0) return '—'
    const symbol = currency === 'EUR' ? '€' : '$'
    if (cap >= 1_000_000_000_000) {
      return `${(cap / 1_000_000_000_000).toFixed(2)} B${symbol}`
    }
    if (cap >= 1_000_000_000) {
      return `${(cap / 1_000_000_000).toFixed(1)} M${symbol}`
    }
    return `${(cap / 1_000_000).toFixed(0)} M${symbol}`
  },
}

export {
  getEasterSunday,
  getTarget2Holidays,
  isMarketBusinessDay,
  getExpectedNavDate,
  getEffectivePortfolioNavDate,
  getEffectivePortfolioNavDate as getConsensusNavDate,
} from './marketCalendar'

export {
  getAssetCleanName,
  getAssetOfficialDetails,
  ASSET_METADATA_BY_ISIN,
  NAV_UPDATE_SCHEDULE_BY_ISIN,
  getExpectedNavHour,
  isPositionPendingNavUpdate,
  type AssetMetaInfo,
} from './assetMetadata'

/**
 * Formats an asset name for clean, uncluttered presentation:
 * 1. Checks configured clean name mappings (user requested portfolio names).
 * 2. Abbreviates "BlackRock Global Funds" to "BGF" unconditionally.
 * 3. If hasIcon is true (i.e. displayed right next to the fund/brand logo), removes redundant leading
 *    brand prefixes for Fidelity and iShares.
 */
export function formatAssetDisplayName(
  name: string | null | undefined,
  hasIcon: boolean = false,
  isin?: string
): string {
  if (!name && !isin) return ''

  const cleanMapped = getAssetCleanName(isin, name)
  if (cleanMapped && cleanMapped !== name) {
    return cleanMapped
  }

  // Strip redundant leading "BGF -" or "BFG -" prefix
  let formatted = (name || '').replace(/^(?:BGF|BFG)\s*[-–—:]?\s*/i, '')

  if (hasIcon) {
    // Remove leading "Fidelity" prefix (case insensitive, with optional hyphen/dash/colon/space)
    formatted = formatted.replace(/^Fidelity\s*[-–—:]?\s+/i, '')
    // Remove leading "iShares" prefix (case insensitive, with optional hyphen/dash/colon/space)
    formatted = formatted.replace(/^iShares\s*[-–—:]?\s+/i, '')
    // Remove leading "BlackRock" or "BlackRock Global Funds" prefix
    formatted = formatted.replace(/^BlackRock(?:\s+Global\s+Funds)?\s*[-–—:]?\s+/i, '')
  } else {
    formatted = formatted.replace(/^BlackRock(?:\s+Global\s+Funds)?\s*[-–—:]?\s*/i, '')
    formatted = formatted.replace(/\bBlackRock Global Funds\b/gi, 'BGF')
  }

  return formatted.trim()
}
