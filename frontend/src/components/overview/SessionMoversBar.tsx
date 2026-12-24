import React, { useMemo, useState } from 'react'
import { TrendingUp, TrendingDown, Zap, CheckCircle2 } from 'lucide-react'
import { CompanyLogo } from '@/components/ui/CompanyLogo'
import { cn, fmt, formatAssetDisplayName } from '@/lib/utils'
import type { Position } from '@/api/queries'

interface SessionMoversBarProps {
  positions: Position[]
  hoveredIsin: string | null
  onHoverIsin: (isin: string | null) => void
  onSelectPosition: (pos: Position) => void
}

export const SessionMoversBar = React.memo(function SessionMoversBar({
  positions,
  hoveredIsin,
  onHoverIsin,
  onSelectPosition,
}: SessionMoversBarProps) {
  const [windowMode, setWindowMode] = useState<'1d' | '1w'>('1d')

  const { gainers, losers, netEur, maxAbsEur, activeCount } = useMemo(() => {
    const valid = positions.filter(
      (p) =>
        p.isin !== 'TR_TRANSFER' &&
        !p.isin.startsWith('TR_') &&
        p.name !== 'Cartera Trade Republic' &&
        (p.current_value ?? 0) > 0
    )

    const items = valid
      .map((p) => {
        const rawPct = windowMode === '1d' ? p.daily_change_pct : p.weekly_change_pct
        const pct = typeof rawPct === 'number' && !isNaN(rawPct) ? rawPct : 0
        const curVal = p.current_value || 0
        const prevVal = 1 + pct / 100 > 0 ? curVal / (1 + pct / 100) : curVal
        const eur = curVal - prevVal
        return { pos: p, pct, eur }
      })
      .filter((x) => Math.abs(x.eur) >= 0.05 || Math.abs(x.pct) >= 0.01)

    const net = items.reduce((acc, x) => acc + x.eur, 0)
    const posList = items
      .filter((x) => x.eur > 0.05)
      .sort((a, b) => b.eur - a.eur)
      .slice(0, 3)
    const negList = items
      .filter((x) => x.eur < -0.05)
      .sort((a, b) => a.eur - b.eur)
      .slice(0, 2)

    const maxAbs = Math.max(
      1,
      ...posList.map((x) => Math.abs(x.eur)),
      ...negList.map((x) => Math.abs(x.eur))
    )

    return {
      gainers: posList,
      losers: negList,
      netEur: net,
      maxAbsEur: maxAbs,
      activeCount: items.length,
    }
  }, [positions, windowMode])

  if (positions.length === 0 || activeCount === 0) return null

  return (
    <div
      className={cn(
        'relative overflow-hidden rounded-2xl px-3.5 sm:px-4 py-2 transition-[border-color,box-shadow] duration-200',
        'bg-gradient-to-b from-white via-white/98 to-slate-50/70 border border-slate-200/80 shadow-card hover:border-slate-300/90',
        'dark:bg-gradient-to-b dark:from-[#212124] dark:via-[#1e1e20] dark:to-[#18181a] dark:border-white/[0.08] dark:hover:border-white/[0.15]'
      )}
    >
      <div className="pointer-events-none absolute -top-px inset-x-6 h-px bg-gradient-to-r from-transparent via-slate-900/[0.08] dark:via-white/[0.16] to-transparent z-10" />

      <div className="flex flex-col xl:flex-row xl:items-center justify-between gap-2.5">
        {/* Left Title & Window Switcher */}
        <div className="flex items-center justify-between xl:justify-start gap-2.5 shrink-0">
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded-lg bg-blue-500/10 border border-blue-500/20 text-blue-600 dark:text-blue-400 flex items-center justify-center shrink-0">
              <Zap size={13} />
            </div>
            <span className="text-[11px] font-extrabold uppercase tracking-wider text-slate-700 dark:text-slate-200 whitespace-nowrap">
              Motores
            </span>

            <div className="inline-flex items-center rounded-lg border border-slate-200/90 dark:border-white/[0.08] bg-slate-100/90 dark:bg-[#202022] p-0.5">
              {(['1d', '1w'] as const).map((m) => (
                <button
                  key={m}
                  type="button"
                  onClick={() => setWindowMode(m)}
                  className={cn(
                    'px-2 py-0.5 text-[10.5px] font-bold rounded-md transition-colors cursor-pointer leading-tight',
                    windowMode === m
                      ? 'bg-white dark:bg-[#323235] text-slate-900 dark:text-white shadow-2xs'
                      : 'text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200'
                  )}
                >
                  {m === '1d' ? 'Hoy' : '7 Días'}
                </button>
              ))}
            </div>
          </div>

          <span
            data-private
            title={`Impacto neto combinado (${windowMode === '1d' ? 'sesión actual' : 'últimos 7 días'})`}
            className={cn(
              'px-2 py-0.5 rounded-lg font-mono text-[11px] font-extrabold border whitespace-nowrap',
              netEur >= 0
                ? 'bg-emerald-500/10 border-emerald-500/25 text-emerald-700 dark:text-emerald-400'
                : 'bg-rose-500/10 border-rose-500/25 text-rose-700 dark:text-rose-400'
            )}
          >
            Neto: {netEur >= 0 ? '+' : ''}
            {fmt.currency(netEur)}
          </span>
        </div>

        {/* Right Movers Chips (Impulsores + Lastres) */}
        <div className="flex items-center gap-1.5 sm:gap-2 overflow-x-auto no-scrollbar flex-1 xl:justify-end">
          {gainers.map(({ pos, pct, eur }) => {
            const isHovered = hoveredIsin === pos.isin
            const barPct = Math.max(12, Math.round((Math.abs(eur) / maxAbsEur) * 100))
            return (
              <button
                key={pos.isin}
                type="button"
                onClick={() => onSelectPosition(pos)}
                onMouseEnter={() => onHoverIsin(pos.isin)}
                onMouseLeave={() => onHoverIsin(null)}
                title={`${formatAssetDisplayName(pos.name, false, pos.isin)}: +${fmt.currency(eur)} (${fmt.pct(pct)})`}
                className={cn(
                  'group/chip relative overflow-hidden flex items-center gap-2 px-2.5 py-1 rounded-xl border text-left transition-all cursor-pointer shrink-0',
                  isHovered
                    ? 'bg-emerald-500/14 dark:bg-emerald-500/20 border-emerald-500/40 shadow-xs'
                    : 'bg-emerald-500/[0.05] dark:bg-emerald-500/[0.07] border-emerald-500/20 hover:border-emerald-500/35'
                )}
              >
                <span
                  aria-hidden="true"
                  className="pointer-events-none absolute bottom-0 left-0 h-[2px] bg-emerald-500/70 transition-all"
                  style={{ width: `${barPct}%` }}
                />
                <CompanyLogo
                  isin={pos.isin}
                  ticker={pos.ticker || pos.isin.slice(0, 4)}
                  name={pos.name}
                  domain={pos.domain}
                  size="xs"
                />
                <span className="text-xs font-semibold text-slate-800 dark:text-slate-100 truncate max-w-[115px] sm:max-w-[130px]">
                  {formatAssetDisplayName(pos.name, true, pos.isin)}
                </span>
                <span
                  data-private
                  className="font-mono text-xs font-extrabold text-emerald-600 dark:text-emerald-400 whitespace-nowrap flex items-center gap-0.5"
                >
                  <TrendingUp size={11} className="stroke-[2.5]" />+{fmt.currency(eur)}
                </span>
              </button>
            )
          })}

          {gainers.length > 0 && losers.length > 0 && (
            <span className="h-4 w-px bg-slate-200 dark:bg-white/10 shrink-0 mx-0.5" />
          )}

          {losers.length > 0 ? (
            losers.map(({ pos, pct, eur }) => {
              const isHovered = hoveredIsin === pos.isin
              const barPct = Math.max(12, Math.round((Math.abs(eur) / maxAbsEur) * 100))
              return (
                <button
                  key={pos.isin}
                  type="button"
                  onClick={() => onSelectPosition(pos)}
                  onMouseEnter={() => onHoverIsin(pos.isin)}
                  onMouseLeave={() => onHoverIsin(null)}
                  title={`${formatAssetDisplayName(pos.name, false, pos.isin)}: ${fmt.currency(eur)} (${fmt.pct(pct)})`}
                  className={cn(
                    'group/chip relative overflow-hidden flex items-center gap-2 px-2.5 py-1 rounded-xl border text-left transition-all cursor-pointer shrink-0',
                    isHovered
                      ? 'bg-rose-500/14 dark:bg-rose-500/20 border-rose-500/40 shadow-xs'
                      : 'bg-rose-500/[0.05] dark:bg-rose-500/[0.07] border-rose-500/20 hover:border-rose-500/35'
                  )}
                >
                  <span
                    aria-hidden="true"
                    className="pointer-events-none absolute bottom-0 left-0 h-[2px] bg-rose-500/70 transition-all"
                    style={{ width: `${barPct}%` }}
                  />
                  <CompanyLogo
                    isin={pos.isin}
                    ticker={pos.ticker || pos.isin.slice(0, 4)}
                    name={pos.name}
                    domain={pos.domain}
                    size="xs"
                  />
                  <span className="text-xs font-semibold text-slate-800 dark:text-slate-100 truncate max-w-[110px] sm:max-w-[125px]">
                    {formatAssetDisplayName(pos.name, true, pos.isin)}
                  </span>
                  <span
                    data-private
                    className="font-mono text-xs font-extrabold text-rose-600 dark:text-rose-400 whitespace-nowrap flex items-center gap-0.5"
                  >
                    <TrendingDown size={11} className="stroke-[2.5]" />
                    {fmt.currency(eur)}
                  </span>
                </button>
              )
            })
          ) : gainers.length > 0 ? (
            <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-xl bg-emerald-500/8 border border-emerald-500/20 text-[11px] font-semibold text-emerald-700 dark:text-emerald-300 shrink-0">
              <CheckCircle2 size={12} />
              <span>Sin lastres</span>
            </span>
          ) : null}
        </div>
      </div>
    </div>
  )
})
