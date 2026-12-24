import React, { useMemo } from 'react'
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
import { cn } from '@/lib/utils'
import { AnimatedNumber } from '@/components/ui/AnimatedNumber'
import { useAppStore } from '@/store/appStore'

export interface MonthlyReturnsHeatmapProps {
  data?: PricePoint[]
  className?: string
  compact?: boolean
  showStats?: boolean
  tableMaxHeight?: string
  isLoading?: boolean
}

interface MonthData {
  month: number
  returnPct: number
  daysCount: number
}

interface YearRow {
  year: number
  months: Record<number, MonthData>
  annualReturnPct: number
}

const MONTH_NAMES = [
  'Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun',
  'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'
]

const FULL_MONTH_NAMES = [
  'Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
  'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'
]

function formatNormalizedPct(val: number, decimals = 1): string {
  const eps = 0.5 * Math.pow(10, -decimals)
  const norm = Math.abs(val) < eps ? 0 : val
  const sign = norm > 0 ? '+' : ''
  return `${sign}${norm.toFixed(decimals)}%`
}

export function MonthlyReturnsSkeleton({
  compact = false,
  showStats,
  tableMaxHeight,
}: {
  compact?: boolean
  showStats?: boolean
  tableMaxHeight?: string
}) {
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
  showStats,
  tableMaxHeight,
  isLoading: propLoading,
}: MonthlyReturnsHeatmapProps) {
  const displayStats = showStats !== undefined ? showStats : !compact
  const selectedBroker = useAppStore((s) => s.selectedBroker)
  const refreshAnimKey = useAppStore((s) => s.refreshAnimKey)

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

    // Sort chronologically and ensure only data from 2025 onwards is evaluated
    const sorted = [...rawData]
      .filter(p => p && p.date && p.date >= '2025-01-01' && typeof p.value === 'number')
      .sort((a, b) => a.date.localeCompare(b.date))

    if (sorted.length < 2) {
      return { rows: [], stats: null }
    }

    const yearMonthDailyRets: Record<number, Record<number, number[]>> = {}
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

        if (!firstActiveYm && (Math.abs(r) > 0.00005 || Math.abs(dayMarketPnl) > 0.05 || Math.abs(netInflow) > 0.05)) {
          firstActiveYm = ym
        }

        if (!firstActiveYm || ym < firstActiveYm) {
          continue
        }

        const year = parseInt(cur.date.substring(0, 4), 10)
        const month = parseInt(cur.date.substring(5, 7), 10)

        if (!yearMonthDailyRets[year]) yearMonthDailyRets[year] = {}
        if (!yearMonthDailyRets[year][month]) yearMonthDailyRets[year][month] = []
        yearMonthDailyRets[year][month].push(r)
      }
    }

    const computedRows: YearRow[] = []
    let totalPositiveMonths = 0
    let totalEvaluatedMonths = 0
    let bestMonthVal = -Infinity
    let bestMonthLabel = ''
    let worstMonthVal = Infinity
    let worstMonthLabel = ''
    let sumMonthlyReturns = 0

    const years = Object.keys(yearMonthDailyRets)
      .map(Number)
      .filter((y) => y >= 2025)
      .sort((a, b) => b - a)

    for (const year of years) {
      const monthsData: Record<number, MonthData> = {}
      let annualFactor = 1.0

      for (let m = 1; m <= 12; m++) {
        const dailyRets = yearMonthDailyRets[year]?.[m]
        if (dailyRets && dailyRets.length > 0) {
          let monthFactor = 1.0
          for (const r of dailyRets) {
            monthFactor *= 1.0 + r
          }
          const rawReturnPct = (monthFactor - 1.0) * 100
          const returnPct = Math.abs(rawReturnPct) < 0.005 ? 0 : Number(rawReturnPct.toFixed(2))

          monthsData[m] = {
            month: m,
            returnPct,
            daysCount: dailyRets.length,
          }

          annualFactor *= monthFactor

          totalEvaluatedMonths++
          sumMonthlyReturns += returnPct
          if (returnPct >= 0) totalPositiveMonths++

          if (returnPct > bestMonthVal) {
            bestMonthVal = returnPct
            bestMonthLabel = `${MONTH_NAMES[m - 1]} ${year}`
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
      bestMonth: bestMonthVal !== -Infinity ? { val: bestMonthVal, label: bestMonthLabel } : null,
      worstMonth: worstMonthVal !== Infinity ? { val: worstMonthVal, label: worstMonthLabel } : null,
      avgMonthly,
    }

    return { rows: computedRows, stats: computedStats }
  }, [rawData])

  // Cell color helper
  const getCellClasses = (val: number | undefined) => {
    if (val === undefined) {
      return 'bg-slate-50/50 dark:bg-white/[0.01] text-slate-400 dark:text-slate-600'
    }
    if (Math.abs(val) < 0.05) {
      return 'bg-slate-100 dark:bg-white/[0.04] text-slate-500 dark:text-slate-400 font-semibold'
    }
    if (val >= 4.0) {
      return 'bg-emerald-500/25 text-emerald-700 dark:text-emerald-300 font-bold border border-emerald-500/35 hover:brightness-110 shadow-xs'
    }
    if (val >= 1.5) {
      return 'bg-emerald-500/15 text-emerald-700 dark:text-emerald-400 font-bold border border-emerald-500/20 hover:brightness-105'
    }
    if (val > 0) {
      return 'bg-emerald-500/8 text-emerald-600 dark:text-emerald-400 font-semibold hover:bg-emerald-500/15'
    }
    if (val > -1.5) {
      return 'bg-rose-500/8 text-rose-600 dark:text-rose-400 font-semibold hover:bg-rose-500/15'
    }
    if (val > -4.0) {
      return 'bg-rose-500/15 text-rose-700 dark:text-rose-400 font-bold border border-rose-500/20 hover:brightness-105'
    }
    return 'bg-rose-500/25 text-rose-700 dark:text-rose-300 font-bold border border-rose-500/35 hover:brightness-110 shadow-xs'
  }

  // 1. Loading Skeleton state
  if (isLoading) {
    return <MonthlyReturnsSkeleton compact={compact} showStats={showStats} tableMaxHeight={tableMaxHeight} />
  }

  // 2. Error state with retry
  if (isError && rawData.length === 0) {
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

  // 3. Empty state
  if (rows.length === 0) {
    return (
      <div className="flex h-48 items-center justify-center text-xs text-slate-400 dark:text-slate-500 font-medium">
        Sin suficiente histórico para generar la matriz mensual
      </div>
    )
  }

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
                        className={cn(
                          "w-full relative h-8.5 sm:h-9.5 rounded-lg flex items-center justify-center font-mono text-xs sm:text-[12.5px] transition-all cursor-default select-none",
                          getCellClasses(val),
                          val !== undefined && "hover:ring-2 hover:ring-blue-500/60 hover:z-10 hover:scale-105"
                        )}
                        title={val !== undefined ? `${FULL_MONTH_NAMES[m - 1]} ${row.year}: ${formatNormalizedPct(val, 2)}` : undefined}
                      >
                        {val !== undefined ? (
                          <span className="tracking-tight whitespace-nowrap">
                            {formatNormalizedPct(val, 1)}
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
                      row.annualReturnPct >= 0
                        ? "bg-emerald-500/10 border-emerald-500/25 text-emerald-700 dark:text-emerald-400"
                        : "bg-rose-500/10 border-rose-500/25 text-rose-700 dark:text-rose-400"
                    )}
                  >
                    {formatNormalizedPct(row.annualReturnPct, 2)}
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
