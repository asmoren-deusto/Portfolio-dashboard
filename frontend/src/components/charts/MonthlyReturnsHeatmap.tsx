import React, { useMemo, useState } from 'react'
import { motion } from 'framer-motion'
import {
  TrendingUp,
  TrendingDown,
  CheckCircle2,
  Flame,
  RotateCcw,
} from 'lucide-react'
import type { PricePoint } from '@/lib/mockData'
import { usePerformance } from '@/api/queries'
import { cn, fmt } from '@/lib/utils'
import { AnimatedNumber } from '@/components/ui/AnimatedNumber'
import { useAppStore } from '@/store/appStore'

export interface MonthlyReturnsHeatmapProps {
  data?: PricePoint[]
  className?: string
  compact?: boolean
  embedded?: boolean
  showStats?: boolean
  tableMaxHeight?: string
  isLoading?: boolean
}

interface MonthData {
  month: number
  returnPct: number
  pnlEur: number
  inflowEur: number
  endVal: number
  daysCount: number
}

interface YearRow {
  year: number
  months: Record<number, MonthData>
  annualReturnPct: number
  annualPnlEur: number
}

const MONTH_NAMES = [
  'Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun',
  'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'
]

const FULL_MONTH_NAMES = [
  'Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
  'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'
]

function formatCompactEur(val: number): string {
  const abs = Math.abs(val)
  const norm = abs < 0.5 ? 0 : val
  const sign = norm > 0 ? '+' : norm < 0 ? '-' : ''
  const a = Math.abs(norm)
  if (a >= 1000) {
    return `${sign}${(a / 1000).toFixed(1)}k€`
  }
  return `${sign}${Math.round(a)}€`
}

function formatNormalizedPct(val: number, decimals = 1): string {
  const eps = 0.5 * Math.pow(10, -decimals)
  const norm = Math.abs(val) < eps ? 0 : val
  const sign = norm > 0 ? '+' : ''
  return `${sign}${norm.toFixed(decimals)}%`
}

export function MonthlyReturnsSkeleton({
  compact = false,
  embedded = false,
  showStats,
  tableMaxHeight,
}: {
  compact?: boolean
  embedded?: boolean
  showStats?: boolean
  tableMaxHeight?: string
}) {
  if (embedded) {
    return (
      <div className="space-y-1.5 animate-pulse w-full pt-1">
        <div className="h-4 w-48 rounded bg-slate-100 dark:bg-white/[0.04]" />
        <div className="h-6 rounded-md bg-slate-100/80 dark:bg-white/[0.03]" />
        <div className="h-6 rounded-md bg-slate-100/60 dark:bg-white/[0.02]" />
      </div>
    )
  }

  const displayStats = showStats !== undefined ? showStats : !compact
  return (
    <div className="space-y-3.5 animate-pulse w-full">
      {displayStats && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="h-[68px] rounded-xl bg-slate-100/90 dark:bg-white/[0.03] border border-slate-200/60 dark:border-white/[0.05]" />
          ))}
        </div>
      )}
      <div
        className={cn("overflow-x-auto pb-1", tableMaxHeight && "overflow-y-auto")}
        style={tableMaxHeight ? { maxHeight: tableMaxHeight } : undefined}
      >
        <div className="min-w-[620px] space-y-2 py-1">
          <div className="h-8 rounded-lg bg-slate-100 dark:bg-white/[0.04]" />
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="h-9 rounded-lg bg-slate-100/60 dark:bg-white/[0.02]" />
          ))}
        </div>
      </div>
    </div>
  )
}

export function MonthlyReturnsHeatmap({
  data: propData,
  className,
  compact = false,
  embedded = false,
  showStats,
  tableMaxHeight,
  isLoading: propLoading,
}: MonthlyReturnsHeatmapProps) {
  const displayStats = embedded ? false : (showStats !== undefined ? showStats : !compact)
  const selectedBroker = useAppStore((s) => s.selectedBroker)
  const refreshAnimKey = useAppStore((s) => s.refreshAnimKey)
  const [metricMode, setMetricMode] = useState<'pct' | 'eur'>('pct')
  const [hoveredCell, setHoveredCell] = useState<{ year: number; month: number; data: MonthData } | null>(null)

  // Fetch performance series starting from 2025 onwards (2025-01-01)
  const shouldFetchFrom2025 = !propData || propData.length < 150
  const {
    data: fetchedData = [],
    isLoading: isQueryLoading,
    isFetching: isQueryFetching,
    isError,
    refetch,
  } = usePerformance(
    shouldFetchFrom2025 ? '2y' : undefined,
    shouldFetchFrom2025 ? '2025-01-01' : undefined
  )

  const rawData = propData && propData.length >= 150 ? propData : fetchedData
  const isLoading = propLoading !== undefined
    ? propLoading
    : (shouldFetchFrom2025 ? (isQueryLoading || (rawData.length === 0 && isQueryFetching)) : false)

  const { rows, stats } = useMemo(() => {
    if (!rawData || rawData.length < 2) {
      return { rows: [], stats: null }
    }

    const sorted = [...rawData]
      .filter(p => p && p.date && p.date >= '2025-01-01' && typeof p.value === 'number')
      .sort((a, b) => a.date.localeCompare(b.date))

    if (sorted.length < 2) {
      return { rows: [], stats: null }
    }

    interface BucketAcc {
      rets: number[]
      pnlEur: number
      inflowEur: number
      endVal: number
    }

    const yearMonthAcc: Record<number, Record<number, BucketAcc>> = {}
    let firstActiveYm: string | null = null

    for (let i = 1; i < sorted.length; i++) {
      const prev = sorted[i - 1]
      const cur = sorted[i]

      const prevVal = prev.value
      const curVal = cur.value
      const prevInv = prev.invested ?? prevVal
      const curInv = cur.invested ?? curVal
      const netInflow = cur.net_inflow !== undefined && cur.net_inflow !== null ? cur.net_inflow : (curInv - prevInv)

      if (prevVal > 0) {
        let r = cur.daily_return !== undefined && cur.daily_return !== null
          ? cur.daily_return / 100
          : (curVal - netInflow - prevVal) / prevVal
        r = Math.max(-0.25, Math.min(0.25, r))

        const dayMarketPnl = curVal - prevVal - netInflow
        const ym = cur.date.substring(0, 7)

        // Detect genuine portfolio inception (ignore padded pre-inception flat 0% days)
        if (!firstActiveYm && (Math.abs(r) > 0.00005 || Math.abs(dayMarketPnl) > 0.05 || Math.abs(netInflow) > 0.05)) {
          firstActiveYm = ym
        }

        if (!firstActiveYm || ym < firstActiveYm) {
          continue
        }

        const year = parseInt(cur.date.substring(0, 4), 10)
        const month = parseInt(cur.date.substring(5, 7), 10)

        if (!yearMonthAcc[year]) yearMonthAcc[year] = {}
        if (!yearMonthAcc[year][month]) {
          yearMonthAcc[year][month] = { rets: [], pnlEur: 0, inflowEur: 0, endVal: curVal }
        }
        const acc = yearMonthAcc[year][month]
        acc.rets.push(r)
        acc.pnlEur += dayMarketPnl
        acc.inflowEur += netInflow
        acc.endVal = curVal
      }
    }

    const computedRows: YearRow[] = []
    let totalPositiveMonths = 0
    let totalEvaluatedMonths = 0
    let bestMonthVal = -Infinity
    let bestMonthLabel = ''
    let bestMonthKey = ''
    let worstMonthVal = Infinity
    let worstMonthLabel = ''
    let sumMonthlyReturns = 0

    const years = Object.keys(yearMonthAcc)
      .map(Number)
      .filter((y) => y >= 2025)
      .sort((a, b) => b - a)

    for (const year of years) {
      const monthsData: Record<number, MonthData> = {}
      let annualFactor = 1.0
      let annualPnlEur = 0

      for (let m = 1; m <= 12; m++) {
        const bucket = yearMonthAcc[year]?.[m]
        if (bucket && bucket.rets.length > 0) {
          let monthFactor = 1.0
          for (const r of bucket.rets) {
            monthFactor *= 1.0 + r
          }
          const rawReturnPct = (monthFactor - 1.0) * 100
          const returnPct = Math.abs(rawReturnPct) < 0.005 ? 0 : Number(rawReturnPct.toFixed(2))
          const pnlEur = Math.round(bucket.pnlEur * 100) / 100

          monthsData[m] = {
            month: m,
            returnPct,
            pnlEur,
            inflowEur: Math.round(bucket.inflowEur * 100) / 100,
            endVal: Math.round(bucket.endVal * 100) / 100,
            daysCount: bucket.rets.length,
          }

          annualFactor *= monthFactor
          annualPnlEur += bucket.pnlEur

          totalEvaluatedMonths++
          sumMonthlyReturns += returnPct
          if (returnPct >= 0) totalPositiveMonths++

          if (returnPct > bestMonthVal) {
            bestMonthVal = returnPct
            bestMonthLabel = `${MONTH_NAMES[m - 1]} ${year}`
            bestMonthKey = `${year}-${m}`
          }
          if (returnPct < worstMonthVal) {
            worstMonthVal = returnPct
            worstMonthLabel = `${MONTH_NAMES[m - 1]} ${year}`
          }
        }
      }

      const rawAnnual = (annualFactor - 1.0) * 100
      const annualReturnPct = Math.abs(rawAnnual) < 0.005 ? 0 : Number(rawAnnual.toFixed(2))
      computedRows.push({
        year,
        months: monthsData,
        annualReturnPct,
        annualPnlEur: Math.round(annualPnlEur * 100) / 100,
      })
    }

    const winRate = totalEvaluatedMonths > 0
      ? Math.round((totalPositiveMonths / totalEvaluatedMonths) * 100)
      : 0
    const avgMonthly = totalEvaluatedMonths > 0
      ? Number((sumMonthlyReturns / totalEvaluatedMonths).toFixed(2))
      : 0

    const computedStats = {
      winRate,
      totalMonths: totalEvaluatedMonths,
      positiveMonths: totalPositiveMonths,
      bestMonth: bestMonthVal !== -Infinity ? { val: bestMonthVal, label: bestMonthLabel, key: bestMonthKey } : null,
      worstMonth: worstMonthVal !== Infinity ? { val: worstMonthVal, label: worstMonthLabel } : null,
      avgMonthly,
    }

    return { rows: computedRows, stats: computedStats }
  }, [rawData])

  // Cell color helper (always driven by TWR % intensity so heat scale stays normalized across capital sizes)
  const getCellClasses = (val: number | undefined) => {
    if (val === undefined) {
      return 'bg-slate-100/45 dark:bg-white/[0.015] text-slate-300 dark:text-slate-600'
    }
    if (Math.abs(val) < 0.05) {
      return 'bg-slate-100 dark:bg-white/[0.04] text-slate-600 dark:text-slate-400 font-semibold border border-slate-200/60 dark:border-white/[0.06]'
    }
    if (val >= 4.0) {
      return 'bg-emerald-500/25 text-emerald-700 dark:text-emerald-300 font-bold border border-emerald-500/35 hover:brightness-110 shadow-2xs'
    }
    if (val >= 1.5) {
      return 'bg-emerald-500/15 text-emerald-700 dark:text-emerald-400 font-bold border border-emerald-500/20 hover:brightness-105'
    }
    if (val > 0) {
      return 'bg-emerald-500/8 text-emerald-600 dark:text-emerald-400 font-semibold border border-emerald-500/12 hover:bg-emerald-500/15'
    }
    if (val > -1.5) {
      return 'bg-rose-500/8 text-rose-600 dark:text-rose-400 font-semibold border border-rose-500/12 hover:bg-rose-500/15'
    }
    if (val > -4.0) {
      return 'bg-rose-500/15 text-rose-700 dark:text-rose-400 font-bold border border-rose-500/20 hover:brightness-105'
    }
    return 'bg-rose-500/25 text-rose-700 dark:text-rose-300 font-bold border border-rose-500/35 hover:brightness-110 shadow-2xs'
  }

  if (isLoading) {
    return <MonthlyReturnsSkeleton compact={compact} embedded={embedded} showStats={showStats} tableMaxHeight={tableMaxHeight} />
  }

  if (isError && rawData.length === 0) {
    if (embedded) return null
    return (
      <div className="flex flex-col h-48 items-center justify-center gap-2.5 text-xs text-slate-500 dark:text-slate-400">
        <p className="font-medium">No se pudo cargar el histórico para la matriz mensual</p>
        {refetch && (
          <button
            onClick={() => refetch()}
            className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-lg bg-blue-600 hover:bg-blue-700 text-white transition-colors shadow-xs"
          >
            <RotateCcw size={12} />
            <span>Reintentar</span>
          </button>
        )}
      </div>
    )
  }

  if (rows.length === 0) {
    if (embedded) return null
    return (
      <div className="flex h-48 items-center justify-center text-xs text-slate-400 dark:text-slate-500 font-medium">
        Sin suficiente histórico para generar la matriz mensual
      </div>
    )
  }

  // ── EMBEDDED COMPACT STRIP (Integrated inside Overview "Evolución Patrimonial" Card) ──
  if (embedded) {
    const embeddedRows = rows.slice(0, 2) // Keep ultra-compact 2 most recent years (2026 & 2025)
    return (
      <div
        data-private
        className={cn(
          'w-full pt-1.5 border-t border-slate-100 dark:border-white/[0.06] select-none shrink-0',
          className
        )}
      >
        {/* Micro-header with interactive hover readout + %/€ mode switch */}
        <div className="flex items-center justify-between gap-2 mb-1 min-h-[20px]">
          <div className="flex items-center gap-1.5 shrink-0">
            <span className="text-[10px] font-extrabold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              Mensual
            </span>
            <div className="inline-flex items-center rounded-md border border-slate-200/80 dark:border-white/[0.08] bg-slate-100/90 dark:bg-[#202022] p-0.5">
              <button
                type="button"
                onClick={() => setMetricMode('pct')}
                className={cn(
                  'px-1.5 py-0.2 text-[9.5px] font-bold rounded transition-colors cursor-pointer leading-tight',
                  metricMode === 'pct'
                    ? 'bg-white dark:bg-[#323235] text-slate-900 dark:text-white shadow-2xs'
                    : 'text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200'
                )}
                title="Mostrar rentabilidad mensual TWR (%)"
              >
                %
              </button>
              <button
                type="button"
                onClick={() => setMetricMode('eur')}
                className={cn(
                  'px-1.5 py-0.2 text-[9.5px] font-bold rounded transition-colors cursor-pointer leading-tight',
                  metricMode === 'eur'
                    ? 'bg-white dark:bg-[#323235] text-slate-900 dark:text-white shadow-2xs'
                    : 'text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200'
                )}
                title="Mostrar plusvalía de mercado mensual (€)"
              >
                €
              </button>
            </div>
          </div>

          {/* Right side: Live Hovered Cell Readout OR Compact Institutional Summary */}
          <div className="flex items-center gap-2 text-[10px] font-mono truncate min-w-0">
            {hoveredCell ? (
              <div className="flex items-center gap-2 truncate animate-in fade-in duration-100">
                <span className="font-sans font-bold text-slate-800 dark:text-slate-200">
                  {FULL_MONTH_NAMES[hoveredCell.month - 1]} {hoveredCell.year}:
                </span>
                <span
                  className={cn(
                    'font-extrabold',
                    hoveredCell.data.returnPct >= 0
                      ? 'text-emerald-600 dark:text-emerald-400'
                      : 'text-rose-600 dark:text-rose-400'
                  )}
                >
                  {formatNormalizedPct(hoveredCell.data.returnPct, 2)}
                </span>
                <span className="text-slate-300 dark:text-slate-600">·</span>
                <span
                  className={cn(
                    'font-bold',
                    hoveredCell.data.pnlEur >= 0
                      ? 'text-emerald-600 dark:text-emerald-400'
                      : 'text-rose-600 dark:text-rose-400'
                  )}
                >
                  {hoveredCell.data.pnlEur >= 0 ? '+' : ''}
                  {fmt.currency(hoveredCell.data.pnlEur)}
                </span>
                {Math.abs(hoveredCell.data.inflowEur) >= 1 && (
                  <>
                    <span className="text-slate-300 dark:text-slate-600 hidden sm:inline">·</span>
                    <span className="text-indigo-600 dark:text-indigo-400 font-semibold hidden sm:inline">
                      Aporte {hoveredCell.data.inflowEur >= 0 ? '+' : ''}
                      {fmt.currency(hoveredCell.data.inflowEur)}
                    </span>
                  </>
                )}
              </div>
            ) : stats ? (
              <div className="flex items-center gap-2 text-slate-500 dark:text-slate-400 truncate">
                <span title={`${stats.positiveMonths} de ${stats.totalMonths} meses activos en positivo`}>
                  Acierto <strong className="text-emerald-600 dark:text-emerald-400">{stats.winRate}%</strong>
                </span>
                {stats.bestMonth && (
                  <>
                    <span className="text-slate-300 dark:text-slate-700 hidden sm:inline">·</span>
                    <span className="hidden sm:inline">
                      Mejor <strong className="text-emerald-600 dark:text-emerald-400">{stats.bestMonth.label} ({formatNormalizedPct(stats.bestMonth.val, 1)})</strong>
                    </span>
                  </>
                )}
                <span className="text-slate-300 dark:text-slate-700 hidden md:inline">·</span>
                <span className="hidden md:inline">
                  Media <strong className={cn((stats.avgMonthly ?? 0) >= 0 ? 'text-slate-800 dark:text-slate-200' : 'text-rose-500')}>{formatNormalizedPct(stats.avgMonthly, 1)}/mes</strong>
                </span>
              </div>
            ) : null}
          </div>
        </div>

        {/* Ultra-compact 14-column Matrix (Año + 12 Meses + Total/YTD) */}
        <div className="overflow-x-auto no-scrollbar">
          <table className="w-full text-center border-collapse table-fixed min-w-[540px]">
            <colgroup>
              <col className="w-9 sm:w-10" />
              {MONTH_NAMES.map((m) => (
                <col key={m} />
              ))}
              <col className="w-13 sm:w-15" />
            </colgroup>
            <thead>
              <tr className="text-[9.5px] font-bold uppercase tracking-wider text-slate-400 dark:text-slate-500">
                <th className="pb-1 text-left font-bold">Año</th>
                {MONTH_NAMES.map((m) => (
                  <th key={m} className="pb-1 px-0.5 text-center font-semibold">
                    {m}
                  </th>
                ))}
                <th className="pb-1 text-right font-bold pr-0.5">YTD</th>
              </tr>
            </thead>
            <tbody>
              {embeddedRows.map((row) => (
                <tr key={row.year}>
                  <td className="py-0.5 pr-1 text-left font-mono font-extrabold text-[11px] text-slate-800 dark:text-slate-200 whitespace-nowrap">
                    {row.year}
                  </td>
                  {Array.from({ length: 12 }, (_, i) => i + 1).map((m) => {
                    const mData = row.months[m]
                    const val = mData?.returnPct
                    const isBest = stats?.bestMonth?.key === `${row.year}-${m}`

                    return (
                      <td key={m} className="p-[1.5px]">
                        <div
                          onMouseEnter={() => mData && setHoveredCell({ year: row.year, month: m, data: mData })}
                          onMouseLeave={() => setHoveredCell(null)}
                          className={cn(
                            'w-full relative h-[25px] rounded-md flex items-center justify-center font-mono text-[10.5px] transition-all cursor-default',
                            getCellClasses(val),
                            mData && 'hover:ring-1.5 hover:ring-blue-500/60 hover:z-10 hover:scale-[1.04]'
                          )}
                          title={
                            mData
                              ? `${FULL_MONTH_NAMES[m - 1]} ${row.year}: ${formatNormalizedPct(mData.returnPct, 2)} (${mData.pnlEur >= 0 ? '+' : ''}${fmt.currency(mData.pnlEur)})`
                              : `${FULL_MONTH_NAMES[m - 1]} ${row.year}: Sin actividad`
                          }
                        >
                          {isBest && (
                            <span
                              aria-hidden="true"
                              className="absolute top-0.5 right-0.5 w-1 h-1 rounded-full bg-emerald-500"
                            />
                          )}
                          {mData ? (
                            <span className="tracking-tighter whitespace-nowrap leading-none">
                              {metricMode === 'pct'
                                ? formatNormalizedPct(mData.returnPct, 1)
                                : formatCompactEur(mData.pnlEur)}
                            </span>
                          ) : (
                            <span className="text-slate-300 dark:text-slate-700 text-[10px] font-normal leading-none">
                              ·
                            </span>
                          )}
                        </div>
                      </td>
                    )
                  })}
                  <td className="py-0.5 pl-1 text-right">
                    <span
                      className={cn(
                        'inline-flex items-center justify-center w-full h-[25px] px-1 rounded-md font-mono text-[10.5px] font-extrabold border tracking-tighter whitespace-nowrap',
                        (metricMode === 'pct' ? row.annualReturnPct : row.annualPnlEur) >= 0
                          ? 'bg-emerald-500/12 border-emerald-500/30 text-emerald-700 dark:text-emerald-300'
                          : 'bg-rose-500/12 border-rose-500/30 text-rose-700 dark:text-rose-300'
                      )}
                      title={`Total ${row.year}: ${formatNormalizedPct(row.annualReturnPct, 2)} (${row.annualPnlEur >= 0 ? '+' : ''}${fmt.currency(row.annualPnlEur)})`}
                    >
                      {metricMode === 'pct'
                        ? formatNormalizedPct(row.annualReturnPct, 1)
                        : formatCompactEur(row.annualPnlEur)}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    )
  }

  // ── FULL STANDALONE MODE (Used on AnalyticsPage) ──
  return (
    <motion.div
      key={`heatmap-${selectedBroker}-${refreshAnimKey}-${rows.length}`}
      initial={{ opacity: 0.85, scale: 0.99 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.3, ease: 'easeOut' }}
      data-private
      className={cn("space-y-3.5", className)}
    >
      {/* Institutional Metric Highlights */}
      {stats && displayStats && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
          <div className="p-3 rounded-xl bg-slate-50/90 dark:bg-white/[0.03] border border-slate-200/80 dark:border-white/[0.06] flex items-center justify-between">
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 block">
                Tasa de Acierto
              </span>
              <span className="text-xl font-bold font-mono text-emerald-600 dark:text-emerald-400 mt-0.5 block">
                <AnimatedNumber value={stats.winRate} format={(n) => `${n.toFixed(0)}%`} />
              </span>
              <span className="text-[10px] text-slate-600 dark:text-slate-400 font-medium">
                {stats.positiveMonths} de {stats.totalMonths} meses en verde
              </span>
            </div>
            <div className="w-8 h-8 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-600 dark:text-emerald-400 flex items-center justify-center shrink-0">
              <CheckCircle2 size={16} />
            </div>
          </div>

          <div className="p-3 rounded-xl bg-slate-50/90 dark:bg-white/[0.03] border border-slate-200/80 dark:border-white/[0.06] flex items-center justify-between">
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 block">
                Mejor Mes
              </span>
              <span className="text-xl font-bold font-mono text-emerald-600 dark:text-emerald-400 mt-0.5 block">
                {stats.bestMonth ? (
                  <AnimatedNumber
                    value={stats.bestMonth.val}
                    format={(n) => formatNormalizedPct(n, 2)}
                  />
                ) : (
                  '—'
                )}
              </span>
              <span className="text-[10px] text-slate-600 dark:text-slate-400 font-medium">
                {stats.bestMonth ? stats.bestMonth.label : '—'}
              </span>
            </div>
            <div className="w-8 h-8 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-600 dark:text-emerald-400 flex items-center justify-center shrink-0">
              <Flame size={16} />
            </div>
          </div>

          <div className="p-3 rounded-xl bg-slate-50/90 dark:bg-white/[0.03] border border-slate-200/80 dark:border-white/[0.06] flex items-center justify-between">
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 block">
                Peor Mes
              </span>
              <span className="text-xl font-bold font-mono text-rose-600 dark:text-rose-400 mt-0.5 block">
                {stats.worstMonth ? (
                  <AnimatedNumber
                    value={stats.worstMonth.val}
                    format={(n) => formatNormalizedPct(n, 2)}
                  />
                ) : (
                  '—'
                )}
              </span>
              <span className="text-[10px] text-slate-600 dark:text-slate-400 font-medium">
                {stats.worstMonth ? stats.worstMonth.label : '—'}
              </span>
            </div>
            <div className="w-8 h-8 rounded-lg bg-rose-500/10 border border-rose-500/20 text-rose-600 dark:text-rose-400 flex items-center justify-center shrink-0">
              <TrendingDown size={16} />
            </div>
          </div>

          <div className="p-3 rounded-xl bg-slate-50/90 dark:bg-white/[0.03] border border-slate-200/80 dark:border-white/[0.06] flex items-center justify-between">
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 block">
                Media Mensual
              </span>
              <span className={cn("text-xl font-bold font-mono mt-0.5 block", (stats.avgMonthly ?? 0) >= 0 ? "text-emerald-600 dark:text-emerald-400" : "text-rose-600 dark:text-rose-400")}>
                <AnimatedNumber
                  value={stats.avgMonthly}
                  format={(n) => formatNormalizedPct(n, 2)}
                />
              </span>
              <span className="text-[10px] text-slate-600 dark:text-slate-400 font-medium">
                tasa promedio / mes
              </span>
            </div>
            <div className="w-8 h-8 rounded-lg bg-blue-500/10 border border-blue-500/20 text-blue-600 dark:text-blue-400 flex items-center justify-center shrink-0">
              <TrendingUp size={16} />
            </div>
          </div>
        </div>
      )}

      {/* Mode Switcher Bar for Full Heatmap */}
      <div className="flex items-center justify-between gap-2">
        <div className="text-xs text-slate-500 dark:text-slate-400 font-mono min-h-[18px]">
          {hoveredCell ? (
            <span>
              <strong className="font-sans text-slate-800 dark:text-slate-200">
                {FULL_MONTH_NAMES[hoveredCell.month - 1]} {hoveredCell.year}:
              </strong>{' '}
              TWR {formatNormalizedPct(hoveredCell.data.returnPct, 2)} · Plusvalía{' '}
              {hoveredCell.data.pnlEur >= 0 ? '+' : ''}
              {fmt.currency(hoveredCell.data.pnlEur)} · Cierre {fmt.currency(hoveredCell.data.endVal)}
            </span>
          ) : (
            <span className="font-sans text-[11px]">
              Pasa el cursor sobre cualquier mes para ver plusvalía en euros, aportaciones y cierre
            </span>
          )}
        </div>
        <div className="inline-flex items-center rounded-lg border border-slate-200 dark:border-white/[0.08] bg-slate-100 dark:bg-[#202022] p-0.5 shrink-0">
          <button
            type="button"
            onClick={() => setMetricMode('pct')}
            className={cn(
              'px-2.5 py-1 text-xs font-semibold rounded-md transition-colors cursor-pointer',
              metricMode === 'pct'
                ? 'bg-white dark:bg-[#323235] text-slate-900 dark:text-white font-bold shadow-2xs'
                : 'text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-slate-200'
            )}
          >
            TWR %
          </button>
          <button
            type="button"
            onClick={() => setMetricMode('eur')}
            className={cn(
              'px-2.5 py-1 text-xs font-semibold rounded-md transition-colors cursor-pointer',
              metricMode === 'eur'
                ? 'bg-white dark:bg-[#323235] text-slate-900 dark:text-white font-bold shadow-2xs'
                : 'text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-slate-200'
            )}
          >
            Plusvalía €
          </button>
        </div>
      </div>

      {/* Heatmap Grid */}
      <div
        className={cn(
          "overflow-x-auto pb-1",
          tableMaxHeight && "overflow-y-auto"
        )}
        style={tableMaxHeight ? { maxHeight: tableMaxHeight } : undefined}
      >
        <table className="w-full text-center border-collapse table-fixed min-w-[680px] sm:min-w-[720px]">
          <colgroup>
            <col className="w-14 sm:w-16" />
            {MONTH_NAMES.map((m) => (
              <col key={m} />
            ))}
            <col className="w-24 sm:w-28" />
          </colgroup>
          <thead className={tableMaxHeight ? "sticky top-0 bg-white/95 dark:bg-[#1e1e1e]/95 z-10" : ""}>
            <tr className="border-b border-slate-200/80 dark:border-white/[0.06] text-[11px] sm:text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300">
              <th className="py-2 px-2 text-left font-bold text-slate-800 dark:text-slate-200">
                Año
              </th>
              {MONTH_NAMES.map((m) => (
                <th key={m} className="py-2 px-0.5 text-center font-semibold">
                  {m}
                </th>
              ))}
              <th className="py-2 px-2 text-right font-bold text-slate-800 dark:text-slate-200">
                Total Año
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 dark:divide-white/[0.03]">
            {rows.map(row => (
              <tr key={row.year} className="group hover:bg-slate-50/50 dark:hover:bg-white/[0.015] transition-colors">
                <td className="py-2 px-2 text-left font-mono font-bold text-xs sm:text-[13px] text-slate-900 dark:text-slate-100 whitespace-nowrap">
                  {row.year}
                </td>
                {Array.from({ length: 12 }, (_, i) => i + 1).map(m => {
                  const mData = row.months[m]
                  const val = mData?.returnPct

                  return (
                    <td key={m} className="p-0.5 sm:p-1">
                      <div
                        onMouseEnter={() => mData && setHoveredCell({ year: row.year, month: m, data: mData })}
                        onMouseLeave={() => setHoveredCell(null)}
                        className={cn(
                          "w-full relative h-8.5 sm:h-9.5 rounded-lg flex items-center justify-center font-mono text-xs sm:text-[12.5px] transition-all cursor-default select-none",
                          getCellClasses(val),
                          mData && "hover:ring-2 hover:ring-blue-500/60 hover:z-10 hover:scale-105"
                        )}
                        title={
                          mData
                            ? `${FULL_MONTH_NAMES[m - 1]} ${row.year}: ${formatNormalizedPct(mData.returnPct, 2)} (${mData.pnlEur >= 0 ? '+' : ''}${fmt.currency(mData.pnlEur)})`
                            : undefined
                        }
                      >
                        {mData ? (
                          <span className="tracking-tight whitespace-nowrap">
                            {metricMode === 'pct'
                              ? formatNormalizedPct(mData.returnPct, 1)
                              : formatCompactEur(mData.pnlEur)}
                          </span>
                        ) : (
                          <span className="text-slate-300 dark:text-slate-700 text-[11px] font-normal">—</span>
                        )}
                      </div>
                    </td>
                  )
                })}
                <td className="py-2 px-2 text-right">
                  <span
                    className={cn(
                      "inline-flex items-center justify-end px-2 sm:px-2.5 py-1 rounded-lg font-mono text-xs sm:text-[12.5px] font-bold border transition-colors tracking-tight whitespace-nowrap",
                      (metricMode === 'pct' ? row.annualReturnPct : row.annualPnlEur) >= 0
                        ? "bg-emerald-500/10 border-emerald-500/25 text-emerald-700 dark:text-emerald-400"
                        : "bg-rose-500/10 border-rose-500/25 text-rose-700 dark:text-rose-400"
                    )}
                  >
                    {metricMode === 'pct'
                      ? formatNormalizedPct(row.annualReturnPct, 2)
                      : `${row.annualPnlEur >= 0 ? '+' : ''}${fmt.currency(row.annualPnlEur)}`}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </motion.div>
  )
}
