import React from 'react'
import { cn, ASSET_TYPE_LABELS } from '@/lib/utils'

const FIXED_INCOME_FUND_ISINS = new Set([
  'LU0840158819', // Storm Bond Fund RC EUR
  'LU0840158496', // Storm Bond Fund
  'LU1915698069', // Storm Bond Fund
  'ES0140794001', // Gamma Global FI (Renta Fija Mixta / Crédito Global)
  'LU1623762843', // Carmignac Credit
  'FR0000989626', // Groupama Trésorerie (Monetario / RF ultracorto)
  'IE00B18GC888', // Vanguard Global Bond Index
  'IE00B03HCZ61', // Vanguard Euro Government Bond
])

function isFixedIncomeFund(isin?: string | null, name?: string | null): boolean {
  const code = (isin || '').trim().toUpperCase()
  if (code && FIXED_INCOME_FUND_ISINS.has(code)) return true
  const n = (name || '').toLowerCase()
  return (
    n.includes('bond') ||
    n.includes('credit') ||
    n.includes('crédito') ||
    n.includes('renta fija') ||
    n.includes('gamma global') ||
    n.includes('trésorerie') ||
    n.includes('tresorerie') ||
    n.includes('monetario') ||
    n.includes('high yield') ||
    n.includes('fixed income') ||
    n.includes('treasury')
  )
}

const configs: Record<string, { label: string; bg: string; text: string; border: string }> = {
  fund:    { label: 'Fondo RV', bg: 'bg-blue-500/10 dark:bg-blue-500/15',       text: 'text-blue-700 dark:text-blue-300',       border: 'border-blue-500/20' },
  fund_rv: { label: 'Fondo RV', bg: 'bg-blue-500/10 dark:bg-blue-500/15',       text: 'text-blue-700 dark:text-blue-300',       border: 'border-blue-500/20' },
  fund_rf: { label: 'Fondo RF', bg: 'bg-emerald-500/10 dark:bg-emerald-500/15', text: 'text-emerald-700 dark:text-emerald-300', border: 'border-emerald-500/25' },
  epsv:    { label: 'EPSV',     bg: 'bg-violet-500/10 dark:bg-violet-500/15',   text: 'text-violet-700 dark:text-violet-300',   border: 'border-violet-500/25' },
  etf:     { label: 'ETF',      bg: 'bg-sky-500/10 dark:bg-sky-500/15',         text: 'text-sky-700 dark:text-sky-300',         border: 'border-sky-500/25' },
  stock:   { label: 'Acción',   bg: 'bg-rose-500/10 dark:bg-rose-500/15',       text: 'text-rose-700 dark:text-rose-300',       border: 'border-rose-500/25' },
  bond:    { label: 'Bono',     bg: 'bg-emerald-500/10 dark:bg-emerald-500/15', text: 'text-emerald-700 dark:text-emerald-300', border: 'border-emerald-500/25' },
  etc:     { label: 'ETC Oro',  bg: 'bg-amber-500/10 dark:bg-amber-500/15',     text: 'text-amber-700 dark:text-amber-300',     border: 'border-amber-500/25' },
  crypto:  { label: 'Cripto',   bg: 'bg-[#F7931A]/10 dark:bg-[#F7931A]/15',     text: 'text-[#c26a00] dark:text-[#ffb347]',     border: 'border-[#F7931A]/30' },
  cash:    { label: 'Liquidez', bg: 'bg-slate-500/10 dark:bg-slate-500/15',     text: 'text-slate-700 dark:text-slate-300',     border: 'border-slate-500/25' },
}

const brokerConfigs: Record<string, { label: string; bg: string; text: string; border: string; dot: string }> = {
  myinvestor: {
    label: 'MyInves',
    bg: 'bg-blue-500/10 dark:bg-blue-500/15',
    text: 'text-blue-700 dark:text-blue-300',
    border: 'border-blue-500/20',
    dot: 'bg-blue-500',
  },
  myinves: {
    label: 'MyInves',
    bg: 'bg-blue-500/10 dark:bg-blue-500/15',
    text: 'text-blue-700 dark:text-blue-300',
    border: 'border-blue-500/20',
    dot: 'bg-blue-500',
  },
  indexa: {
    label: 'Indexa',
    bg: 'bg-amber-500/10 dark:bg-amber-500/15',
    text: 'text-amber-700 dark:text-amber-300',
    border: 'border-amber-500/20',
    dot: 'bg-amber-500',
  },
  bbva: {
    label: 'BBVA',
    bg: 'bg-emerald-500/10 dark:bg-emerald-500/15',
    text: 'text-emerald-700 dark:text-emerald-300',
    border: 'border-emerald-500/20',
    dot: 'bg-emerald-500',
  },
  kutxabank: {
    label: 'Kutxabank',
    bg: 'bg-rose-500/10 dark:bg-rose-500/15',
    text: 'text-rose-700 dark:text-rose-300',
    border: 'border-rose-500/20',
    dot: 'bg-rose-500',
  },
  traderepublic: {
    label: 'TradeRep',
    bg: 'bg-violet-500/10 dark:bg-violet-500/15',
    text: 'text-violet-700 dark:text-violet-300',
    border: 'border-violet-500/20',
    dot: 'bg-violet-500',
  },
  trade_republic: {
    label: 'TradeRep',
    bg: 'bg-violet-500/10 dark:bg-violet-500/15',
    text: 'text-violet-700 dark:text-violet-300',
    border: 'border-violet-500/20',
    dot: 'bg-violet-500',
  },
  scalable: {
    label: 'Scalable',
    bg: 'bg-cyan-500/10 dark:bg-cyan-500/15',
    text: 'text-cyan-700 dark:text-cyan-300',
    border: 'border-cyan-500/20',
    dot: 'bg-cyan-500',
  },
  coinbase: {
    label: 'Coinbase',
    bg: 'bg-slate-500/10 dark:bg-slate-500/15',
    text: 'text-slate-700 dark:text-slate-300',
    border: 'border-slate-500/20',
    dot: 'bg-slate-500',
  },
}

interface BadgeProps {
  type: string
  isin?: string | null
  name?: string | null
  className?: string
}

export function getAssetBadgeKey(type?: string | null, isin?: string | null, name?: string | null): string {
  const t = (type || 'fund').toLowerCase()
  if (t === 'fund') {
    return isFixedIncomeFund(isin, name) ? 'fund_rf' : 'fund_rv'
  }
  return t
}

const ASSET_TYPE_SORT_ORDER: Record<string, number> = {
  fund_rv: 1,
  epsv: 2,
  etf: 3,
  stock: 4,
  fund_rf: 5,
  bond: 6,
  etc: 7,
  cash: 8,
  crypto: 9,
}

export function getAssetTypeRank(type?: string | null, isin?: string | null, name?: string | null): number {
  const key = getAssetBadgeKey(type, isin, name)
  return ASSET_TYPE_SORT_ORDER[key] ?? 99
}

export const AssetBadge = React.memo(function AssetBadge({ type, isin, name, className }: BadgeProps) {
  const resolvedKey = getAssetBadgeKey(type, isin, name)
  const cfg = configs[resolvedKey] ?? configs.fund_rv
  return (
    <span className={cn(
      'inline-flex items-center rounded-md border px-2 py-0.5 text-[11px] font-bold uppercase tracking-wide leading-none shadow-2xs whitespace-nowrap',
      cfg.bg, cfg.text, cfg.border, className
    )}>
      {cfg.label}
    </span>
  )
})

interface BrokerBadgeProps {
  broker?: string | null
  className?: string
}

export const BrokerBadge = React.memo(function BrokerBadge({ broker, className }: BrokerBadgeProps) {
  const raw = (broker || '').trim()
  const key = raw.toLowerCase().replace(/[^a-z0-9]/g, '')
  const cfg = brokerConfigs[key] || {
    label: (raw.toLowerCase().includes('myinves') || raw.toLowerCase().includes('myinvestor')) ? 'MyInves' : (raw || 'MyInves'),
    bg: 'bg-blue-500/10 dark:bg-blue-500/15',
    text: 'text-blue-700 dark:text-blue-300',
    border: 'border-blue-500/20',
    dot: 'bg-blue-500',
  }

  return (
    <span className={cn(
      'inline-flex items-center gap-1.5 rounded-md border px-2 py-0.5 text-[11px] font-bold uppercase tracking-wide leading-none shadow-2xs',
      cfg.bg, cfg.text, cfg.border, className
    )}>
      <span className={cn('w-1.5 h-1.5 rounded-full shrink-0', cfg.dot)} />
      <span>{cfg.label}</span>
    </span>
  )
})

interface PnlBadgeProps {
  value: number | null | undefined
  suffix?: string
  className?: string
}

export const PnlBadge = React.memo(function PnlBadge({ value, suffix = '', className }: PnlBadgeProps) {
  if (value == null) return <span className="text-slate-500">—</span>
  const pos = value >= 0
  return (
    <span data-private className={cn(
      'font-mono font-bold text-[13px] tabular-nums',
      pos ? 'text-emerald-700 dark:text-emerald-400' : 'text-rose-700 dark:text-rose-400',
      className
    )}>
      {pos ? '+' : ''}{value.toFixed(2)}{suffix}
    </span>
  )
})
