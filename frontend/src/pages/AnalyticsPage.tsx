import React, { useState, useMemo } from 'react'
import { Link } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'

import {
  TrendingUp,
  History,
  Activity,
  ShieldCheck,
  BarChart3,
  TrendingDown,
  PieChart,
  Target,
  Sparkles,
  Info,
  Scale,
  Award,
  Calendar,
  Layers,
  Globe,
  Compass,
  ScanSearch,
} from 'lucide-react'
import { Card, CardHeader, CardTitle, LoadingDot } from '@/components/ui/Card'
import { KpiCard } from '@/components/ui/KpiCard'
import { AnimatedNumber } from '@/components/ui/AnimatedNumber'
import { ReturnsChart, ReturnsChartSkeleton } from '@/components/charts/ReturnsChart'
import { AllocationChart } from '@/components/charts/AllocationChart'
import { BenchmarkEvolutionChart, type BenchmarkChartMode } from '@/components/charts/BenchmarkEvolutionChart'
import { MonthlyReturnsHeatmap } from '@/components/charts/MonthlyReturnsHeatmap'
import { CompanyLogo } from '@/components/ui/CompanyLogo'
import { AssetBadge, PnlBadge } from '@/components/ui/Badge'
import { ExcelExportButton } from '@/components/ui/ExcelExportButton'
import { PositionDetailModal } from '@/components/positions/PositionDetailModal'
import { TableSkeletonRows } from '@/components/ui/TableSkeleton'
import { UnderwaterRiskCard } from '@/components/analytics/UnderwaterRiskCard'
import { CompoundProjectionCard } from '@/components/analytics/CompoundProjectionCard'
import { FundCorrelationMatrixCard } from '@/components/analytics/FundCorrelationMatrixCard'
import { RiskReturnScatterCard } from '@/components/analytics/RiskReturnScatterCard'
import { MptStatsCard } from '@/components/analytics/MptStatsCard'
import { MoneyWeightedReturnCard } from '@/components/analytics/MoneyWeightedReturnCard'
import { fmt, cn, formatAssetDisplayName } from '@/lib/utils'
import { useAnalytics, usePositions, useBenchmarkComparison, usePerformance } from '@/api/queries'
import { useAppStore } from '@/store/appStore'
import type { Position } from '@/lib/mockData'

export function AnalyticsPage() {


  const { period } = useAppStore()
  const { data: analytics, isFetching: analyticsFetching } = useAnalytics()
  const { data: positions = [], isLoading: positionsLoading, isFetching: positionsFetching } = usePositions()
  const { data: benchmarkData, isFetching: benchmarkFetching } = useBenchmarkComparison()
  const { data: performance = [], isFetching: perfFetching } = usePerformance(period)
  const [benchmarkMode, setBenchmarkMode] = useState<BenchmarkChartMode>('percent')
  const [secondaryView, setSecondaryView] = useState<'returns' | 'distribution'>('returns')
  const [selectedPosition, setSelectedPosition] = useState<Position | null>(null)

  const isSharpeGood = (analytics?.sharpe_ratio ?? 0) >= 1.0

  // Compare current (or last completed) drawdown between portfolio (TWR) and S&P 500
  const latestDrawdownComparison = useMemo(() => {
    const pts = benchmarkData?.points
    if (!pts || pts.length < 2) return null

    let portPeak = -Infinity
    let portPeakDate = pts[0].date
    let spPeak = -Infinity
    let spPeakDate = pts[0].date

    const series = pts.map((pt) => {
      const portWealth = 1 + (pt.portfolio_twr ?? 0) / 100
      const spWealth = 1 + (pt.sp500 ?? 0) / 100

      if (portWealth >= portPeak) {
        portPeak = portWealth
        portPeakDate = pt.date
      }
      if (spWealth >= spPeak) {
        spPeak = spWealth
        spPeakDate = pt.date
      }

      const portDd = portPeak > 0 ? ((portWealth - portPeak) / portPeak) * 100 : 0
      const spDd = spPeak > 0 ? ((spWealth - spPeak) / spPeak) * 100 : 0

      return {
        date: pt.date,
        portDd,
        spDd,
        portPeakDate,
        spPeakDate,
      }
    })

    const last = series[series.length - 1]
    const isCurrentDrawdown = last.portDd < -0.05 || last.spDd < -0.05

    if (isCurrentDrawdown) {
      const portDd = Number(last.portDd.toFixed(2))
      const spDd = Number(last.spDd.toFixed(2))
      const diff = Number((portDd - spDd).toFixed(2))
      return {
        isCurrent: true,
        portDd,
        spDd,
        diff,
        portPeakDate: last.portPeakDate,
        spPeakDate: last.spPeakDate,
        asOfDate: last.date,
      }
    }

    // Both currently at period highs: fall back to the most recent completed drawdown episode
    let episodeEndIdx = -1
    for (let i = series.length - 1; i >= 0; i--) {
      if (series[i].portDd < -0.25 || series[i].spDd < -0.25) {
        episodeEndIdx = i
        break
      }
    }

    if (episodeEndIdx === -1) {
      return {
        isCurrent: true,
        portDd: 0,
        spDd: 0,
        diff: 0,
        portPeakDate: last.portPeakDate,
        spPeakDate: last.spPeakDate,
        asOfDate: last.date,
      }
    }

    let episodeStartIdx = episodeEndIdx
    while (
      episodeStartIdx > 0 &&
      (series[episodeStartIdx].portDd < -0.05 || series[episodeStartIdx].spDd < -0.05)
    ) {
      episodeStartIdx--
    }

    let minPortDd = 0
    let minSpDd = 0
    let minPortPeakDate = series[episodeEndIdx].portPeakDate
    let minSpPeakDate = series[episodeEndIdx].spPeakDate
    for (let i = episodeStartIdx; i <= episodeEndIdx; i++) {
      if (series[i].portDd < minPortDd) {
        minPortDd = series[i].portDd
        minPortPeakDate = series[i].portPeakDate
      }
      if (series[i].spDd < minSpDd) {
        minSpDd = series[i].spDd
        minSpPeakDate = series[i].spPeakDate
      }
    }

    const portDd = Number(minPortDd.toFixed(2))
    const spDd = Number(minSpDd.toFixed(2))
    const diff = Number((portDd - spDd).toFixed(2))
    return {
      isCurrent: false,
      portDd,
      spDd,
      diff,
      portPeakDate: minPortPeakDate,
      spPeakDate: minSpPeakDate,
      asOfDate: series[episodeEndIdx].date,
    }
  }, [benchmarkData?.points])

  const allocStats = useMemo(() => {
    if (!positions || positions.length === 0) return null
    const totalVal = positions.reduce((acc, p) => acc + (p.current_value || 0), 0)
    if (totalVal <= 0) return null

    const byType: Record<string, number> = {}
    for (const p of positions) {
      const t = p.asset_type || 'Otros'
      byType[t] = (byType[t] || 0) + (p.current_value || 0)
    }
    const sorted = Object.entries(byType).sort((a, b) => b[1] - a[1])
    const topType = sorted[0]
    const topPct = topType ? (topType[1] / totalVal) * 100 : 0
    return {
      box1Label: 'Líder:',
      box1Val: `${topPct.toFixed(1)}%`,
      box1Title: `Categoría principal: ${topType?.[0] || '—'} (${topPct.toFixed(1)}%)`,
      box2Label: 'Clases:',
      box2Val: `${sorted.length}`,
      box2Title: `${sorted.length} clases de activos distintas`,
    }
  }, [positions])

  return (
    <div className="flex flex-col gap-4 pb-8">
      {/* Top Header */}
      <Card className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 p-3.5 sm:p-4">
        <div className="flex items-center gap-3">
          <div className="h-10 w-10 rounded-xl bg-blue-500/10 dark:bg-blue-500/15 text-blue-600 dark:text-blue-400 border border-blue-500/20 flex items-center justify-center shrink-0">
            <BarChart3 size={20} />
          </div>
          <div>
            <h1 className="text-base sm:text-lg font-bold text-slate-950 dark:text-white leading-tight">
              Métricas Cuantitativas y Rendimiento
            </h1>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Rendimiento ponderado por tiempo (TWR), ratios de riesgo (Sharpe, Sortino), volatilidad anualizada y proyecciones
            </p>
          </div>
        </div>
      </Card>

      <div className="w-full flex flex-col gap-4">
            {/* KPI grid with luxury styling */}
            <div className="grid grid-cols-2 lg:grid-cols-5 gap-2.5 sm:gap-3">
              <KpiCard
                hoverGlow
                label="TWR (Time-Weighted)"
                value={<AnimatedNumber value={analytics?.twr} format={fmt.pct} />}
                sub="Elimina efecto de aportaciones"
                changePositive={(analytics?.twr ?? 0) >= 0}
                delay={0}
                icon={<TrendingUp size={16} className="text-emerald-400" />}
                loading={analyticsFetching}
              />
              <KpiCard
                hoverGlow
                label="CAGR Anualizado"
                value={<AnimatedNumber value={analytics?.cagr} format={fmt.pct} />}
                sub="Crecimiento compuesto anual"
                changePositive={(analytics?.cagr ?? 0) >= 0}
                delay={0.04}
                icon={<BarChart3 size={16} className="text-blue-400" />}
                loading={analyticsFetching}
              />
              <KpiCard
                hoverGlow
                label="Volatilidad Anual"
                value={<AnimatedNumber value={analytics?.volatility} format={(n) => fmt.pct(n, false)} />}
                sub="Desviación típica (σ)"
                delay={0.08}
                icon={<Activity size={16} className="text-amber-400" />}
                loading={analyticsFetching}
              />
              <KpiCard
                hoverGlow
                label="Sharpe Ratio"
                value={<AnimatedNumber value={analytics?.sharpe_ratio} format={(n) => fmt.ratio(n)} />}
                sub={isSharpeGood ? 'Excelente (> 1.0)' : 'Aceptable'}
                changePositive={isSharpeGood}
                delay={0.12}
                icon={<ShieldCheck size={16} className="text-indigo-400" />}
                loading={analyticsFetching}
              />
              <KpiCard
                hoverGlow
                label="Max Drawdown"
                value={<AnimatedNumber value={analytics?.max_drawdown} format={fmt.pct} />}
                sub="Caída máxima histórica"
                changePositive={false}
                delay={0.16}
                icon={<TrendingDown size={16} className="text-rose-400" />}
                loading={analyticsFetching}
              />
            </div>

      {/* Benchmark Comparison Card */}
      <Card delay={0.18} loading={analyticsFetching || benchmarkFetching}>
        <div className="px-4 py-2.5 sm:px-5 sm:py-3 flex flex-col md:flex-row md:items-end justify-between gap-2 border-b border-slate-100 dark:border-white/[0.05]">
          <div>
            <div className="flex items-center gap-2">
              <Award className="w-4 h-4 text-blue-500 dark:text-blue-400" />
              <CardTitle className="text-sm sm:text-base font-semibold">Comparativa de Rentabilidad vs Benchmarks</CardTitle>
            </div>
            <p className="text-xs text-slate-600 dark:text-slate-400 font-medium mt-0.5">
              Rendimiento ponderado en el tiempo (TWR) neutralizando aportaciones periódicas frente a índices globales de referencia.
            </p>
          </div>

          <Link
            to="/xray"
            className="inline-flex items-center gap-1.5 h-8 px-3 rounded-lg text-xs font-semibold bg-indigo-500/10 hover:bg-indigo-500/20 text-indigo-700 dark:text-indigo-300 border border-indigo-500/20 transition-all shadow-2xs cursor-pointer shrink-0 self-start sm:self-end"
            title="Abrir Informe X-Ray Completo (Morningstar Look-Through)"
          >
            <ScanSearch className="w-3.5 h-3.5 text-indigo-600 dark:text-indigo-400" />
            <span>Informe X-Ray</span>
          </Link>
        </div>

        <div className={cn("grid grid-cols-2 sm:grid-cols-3 xl:grid-cols-6 gap-2.5 sm:gap-3 p-3 sm:p-3.5 transition-opacity duration-300", (analyticsFetching || benchmarkFetching) ? "opacity-65" : "opacity-100")}>
          <div data-private className="px-3 py-2.5 rounded-xl bg-gradient-to-br from-blue-500/10 to-transparent border border-blue-500/25">
            <div className="flex items-center justify-between">
              <span className="text-xs text-blue-700 dark:text-blue-300 font-bold block truncate">Tu Cartera (TWR)</span>
              {(analyticsFetching || benchmarkFetching) && <LoadingDot />}
            </div>
            <span className={cn(
              "text-xl sm:text-2xl font-bold font-mono mt-0.5 block leading-tight",
              (benchmarkData?.summary?.portfolio_twr ?? 0) >= 0 ? "text-emerald-600 dark:text-emerald-400" : "text-rose-600 dark:text-rose-400"
            )}>
              {benchmarkData?.summary
                ? `${benchmarkData.summary.portfolio_twr >= 0 ? '+' : ''}${benchmarkData.summary.portfolio_twr.toFixed(2)}%`
                : analytics?.twr !== undefined
                ? fmt.pct(analytics.twr)
                : '—'}
            </span>
            <span className="text-[11px] text-slate-600 dark:text-slate-400 font-medium mt-0.5 block truncate">Flujos neutralizados</span>
          </div>

          <div className="px-3 py-2.5 rounded-xl bg-slate-100/90 dark:bg-[#252526] border border-slate-200/90 dark:border-white/[0.08] shadow-2xs">
            <div className="flex items-center justify-between">
              <span className="text-xs text-amber-700 dark:text-amber-400 font-semibold block truncate">S&P 500 (^GSPC)</span>
              {(analyticsFetching || benchmarkFetching) && <LoadingDot />}
            </div>
            <span className="text-xl sm:text-2xl font-bold font-mono text-slate-900 dark:text-slate-100 mt-0.5 block leading-tight">
              {benchmarkData?.summary
                ? `${benchmarkData.summary.sp500 >= 0 ? '+' : ''}${benchmarkData.summary.sp500.toFixed(2)}%`
                : '+14.58%'}
            </span>
            <span className="text-[11px] text-slate-600 dark:text-slate-400 font-medium mt-0.5 block truncate">Índice EE.UU.</span>
          </div>

          <div className="px-3 py-2.5 rounded-xl bg-slate-100/90 dark:bg-[#252526] border border-slate-200/90 dark:border-white/[0.08] shadow-2xs">
            <div className="flex items-center justify-between">
              <span className="text-xs text-emerald-700 dark:text-emerald-400 font-semibold block truncate">Tasa BCE / Depósito</span>
              {(analyticsFetching || benchmarkFetching) && <LoadingDot />}
            </div>
            <span className="text-xl sm:text-2xl font-bold font-mono text-slate-900 dark:text-slate-100 mt-0.5 block leading-tight">
              {benchmarkData?.summary?.bce_rate !== undefined
                ? `${benchmarkData.summary.bce_rate >= 0 ? '+' : ''}${benchmarkData.summary.bce_rate.toFixed(2)}%`
                : '+3.45%'}
            </span>
            <span className="text-[11px] text-slate-600 dark:text-slate-400 font-medium mt-0.5 block truncate">Tipo libre de riesgo</span>
          </div>

          <div className="px-3 py-2.5 rounded-xl bg-slate-100/90 dark:bg-[#252526] border border-slate-200/90 dark:border-white/[0.08] shadow-2xs">
            <div className="flex items-center justify-between">
              <span className="text-xs text-purple-700 dark:text-purple-400 font-semibold block truncate">MSCI World (URTH)</span>
              {(analyticsFetching || benchmarkFetching) && <LoadingDot />}
            </div>
            <span className="text-xl sm:text-2xl font-bold font-mono text-slate-900 dark:text-slate-100 mt-0.5 block leading-tight">
              {benchmarkData?.summary
                ? `${benchmarkData.summary.msci_world >= 0 ? '+' : ''}${benchmarkData.summary.msci_world.toFixed(2)}%`
                : '+14.70%'}
            </span>
            <span className="text-[11px] text-slate-600 dark:text-slate-400 font-medium mt-0.5 block truncate">Mercados Desarrollados</span>
          </div>

          <div className="px-3 py-2.5 rounded-xl bg-slate-100/90 dark:bg-[#252526] border border-slate-200/90 dark:border-white/[0.08] shadow-2xs">
            <div className="flex items-center justify-between">
              <span className="text-xs text-slate-700 dark:text-slate-300 font-semibold block truncate">Alfa vs S&P 500</span>
              {(analyticsFetching || benchmarkFetching) && <LoadingDot />}
            </div>
            <span className={cn(
              "text-xl sm:text-2xl font-bold font-mono mt-0.5 block leading-tight",
              (benchmarkData?.summary?.alpha_sp500 ?? 0) >= 0 ? "text-emerald-600 dark:text-emerald-400" : "text-rose-600 dark:text-rose-400"
            )}>
              {benchmarkData?.summary
                ? `${benchmarkData.summary.alpha_sp500 >= 0 ? '+' : ''}${benchmarkData.summary.alpha_sp500.toFixed(2)}%`
                : '+7.87%'}
            </span>
            <span className="text-[11px] text-slate-600 dark:text-slate-400 font-medium mt-0.5 block truncate">Exceso de rentabilidad</span>
          </div>

          <div
            data-private
            className="px-3 py-2.5 rounded-xl bg-slate-100/90 dark:bg-[#252526] border border-slate-200/90 dark:border-white/[0.08] shadow-2xs"
            title={
              latestDrawdownComparison
                ? `${latestDrawdownComparison.isCurrent ? 'Drawdown actual desde máximos' : 'Último drawdown completado'} (${latestDrawdownComparison.asOfDate}): Tu Cartera ${latestDrawdownComparison.portDd.toFixed(2)}% (pico ${latestDrawdownComparison.portPeakDate}) vs S&P 500 ${latestDrawdownComparison.spDd.toFixed(2)}% (pico ${latestDrawdownComparison.spPeakDate}). Diferencia: ${latestDrawdownComparison.diff >= 0 ? '+' : ''}${latestDrawdownComparison.diff.toFixed(2)} pp.`
                : 'Comparativa del último drawdown entre tu cartera y el S&P 500'
            }
          >
            <div className="flex items-center justify-between gap-1">
              <span className="text-xs text-rose-700 dark:text-rose-400 font-semibold block truncate">
                {latestDrawdownComparison?.isCurrent === false ? 'Último Drawdown' : 'Drawdown Actual'}
              </span>
              {(analyticsFetching || benchmarkFetching) ? (
                <LoadingDot />
              ) : latestDrawdownComparison ? (
                <span
                  className={cn(
                    'text-[10px] font-mono font-bold px-1.5 py-0.2 rounded-md border shrink-0 leading-tight',
                    latestDrawdownComparison.diff >= 0
                      ? 'bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 border-emerald-500/30'
                      : 'bg-rose-500/15 text-rose-700 dark:text-rose-300 border-rose-500/30'
                  )}
                >
                  {latestDrawdownComparison.diff >= 0 ? '+' : ''}
                  {latestDrawdownComparison.diff.toFixed(2)}%
                </span>
              ) : null}
            </div>
            <span
              className={cn(
                'text-xl sm:text-2xl font-bold font-mono mt-0.5 block leading-tight',
                (latestDrawdownComparison?.portDd ?? 0) >= -0.05
                  ? 'text-emerald-600 dark:text-emerald-400'
                  : 'text-rose-600 dark:text-rose-400'
              )}
            >
              {latestDrawdownComparison
                ? `${latestDrawdownComparison.portDd.toFixed(2)}%`
                : '—'}
            </span>
            <span className="text-[11px] text-slate-600 dark:text-slate-400 font-medium mt-0.5 flex items-center gap-1 truncate">
              <span>vs</span>
              <span className="text-amber-700 dark:text-amber-400 font-semibold">S&P 500:</span>
              <span className="font-mono font-bold text-slate-800 dark:text-slate-200">
                {latestDrawdownComparison ? `${latestDrawdownComparison.spDd.toFixed(2)}%` : '—'}
              </span>
            </span>
          </div>
        </div>
      </Card>

      {/* 2-Panel Charts Section: 65% (Main Benchmark Evolution) / 35% (Unified Panel: Distribution / Returns) */}
      <div className="grid grid-cols-1 lg:grid-cols-[65fr_35fr] gap-3.5">
        {/* 1. Main Benchmark Evolution (65% width) */}
        <Card className="flex flex-col justify-between" delay={0.2} loading={benchmarkFetching}>
          <CardHeader className="h-[58px] min-h-[58px] py-2 px-2 sm:px-3">
            <div className="flex items-center gap-2 sm:gap-2.5 min-w-0">
              <div className="p-1.5 rounded-lg bg-blue-500/10 text-blue-500 dark:text-blue-400 border border-blue-500/20 shrink-0">
                <BarChart3 className="w-4 h-4" />
              </div>
              <div className="min-w-0">
                <div className="flex items-center gap-2">
                  <CardTitle className="text-sm sm:text-[15px] truncate">Evolución vs Índices</CardTitle>
                </div>
                <p className="hidden sm:block text-xs text-slate-600 dark:text-slate-400 font-medium mt-0.5 truncate">
                  {benchmarkMode === 'percent'
                    ? 'Comparativa de rentabilidad ponderada en el tiempo (TWR) neutralizando aportaciones'
                    : 'Patrimonio total (€) frente al capital neto aportado'}
                </p>
              </div>
            </div>

              {/* Mode Switch between % TWR and € Total */}
              <div className="flex items-center gap-1.5 shrink-0">
                <div className="h-8 flex items-center rounded-lg border border-slate-200 dark:border-white/[0.08] bg-slate-100 dark:bg-[#252526] p-0.5 shrink-0">
                  {(['percent', 'currency'] as const).map((m) => (
                    <button
                      key={m}
                      onClick={() => setBenchmarkMode(m)}
                      className={`h-7 relative rounded-md px-2.5 flex items-center justify-center text-xs font-semibold transition-colors ${
                        benchmarkMode === m
                          ? 'text-slate-900 dark:text-white font-bold'
                          : 'text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-slate-200'
                      }`}
                      title={
                        m === 'percent'
                          ? 'Comparativa de rentabilidad ponderada en el tiempo (TWR) neutralizando aportaciones'
                          : 'Patrimonio total (€) y capital neto aportado'
                      }
                    >
                      {benchmarkMode === m && (
                        <motion.div
                          layoutId="benchmark-mode-indicator"
                          className="absolute inset-0 rounded-md bg-white dark:bg-[#333333] dark:border dark:border-white/10 shadow-xs"
                          transition={{ type: 'spring', stiffness: 500, damping: 35 }}
                        />
                      )}
                      <span className="relative z-10">
                        {m === 'percent' ? '% TWR' : '€ Total'}
                      </span>
                    </button>
                  ))}
                </div>
                <ExcelExportButton
                  type="performance"
                  title="Descargar serie histórica de rentabilidades y comparativa en Excel (.xlsx)"
                />
              </div>
          </CardHeader>

          <div className={cn("px-4 pb-3 pt-1.5 flex-1 flex flex-col justify-between min-h-0 transition-opacity duration-300", benchmarkFetching ? "opacity-65" : "opacity-100")}>
            <div className="flex-1 flex flex-col justify-center min-h-0 overflow-hidden">
              <BenchmarkEvolutionChart
                data={benchmarkData}
                height={260}
                mode={benchmarkMode}
                onModeChange={setBenchmarkMode}
                showModeSelector={false}
              />
            </div>
          </div>
        </Card>

        {/* 2. Combined Right Panel: Distribution or Returns by Period (35% width) */}
        <Card className="flex flex-col justify-between" delay={0.24} loading={secondaryView === 'returns' ? analyticsFetching : positionsFetching}>
          <CardHeader className="h-[58px] min-h-[58px] py-2 px-2 sm:px-3">
            <div className="flex items-center gap-2 sm:gap-2.5 min-w-0">
              <div className={cn(
                "p-1.5 rounded-lg border shrink-0 transition-colors",
                secondaryView === 'distribution'
                  ? "bg-violet-500/10 text-violet-500 dark:text-violet-400 border-violet-500/20"
                  : "bg-emerald-500/10 text-emerald-500 dark:text-emerald-400 border-emerald-500/20"
              )}>
                {secondaryView === 'distribution' ? <PieChart className="w-4 h-4" /> : <BarChart3 className="w-4 h-4" />}
              </div>
              <div className="min-w-0">
                <CardTitle className="text-sm sm:text-[15px] truncate">
                  {secondaryView === 'distribution' ? 'Distribución por Tipo' : 'Rentabilidad por Periodo'}
                </CardTitle>
                <p className="text-xs text-slate-600 dark:text-slate-400 font-medium mt-0.5 truncate">
                  {secondaryView === 'distribution' ? 'Desglose por clase de activo' : 'Retorno temporal continuo (TWR)'}
                </p>
              </div>
            </div>

            {/* Toggle Switch between Returns and Distribution */}
            <div className="flex items-center gap-1 rounded-xl border border-slate-200/80 dark:border-white/[0.08] bg-slate-100/90 dark:bg-white/[0.04] p-1 shrink-0">
              {(['returns', 'distribution'] as const).map((view) => {
                const active = secondaryView === view
                return (
                  <button
                    key={view}
                    type="button"
                    onClick={() => setSecondaryView(view)}
                    className={cn(
                      'inline-flex items-center justify-center px-3 py-1.5 rounded-lg text-xs font-semibold transition-all cursor-pointer whitespace-nowrap',
                      active
                        ? 'bg-emerald-600 text-white shadow-xs font-bold'
                        : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-200/60 dark:hover:bg-white/5'
                    )}
                  >
                    <span>{view === 'distribution' ? 'Distribución' : 'Rentabilidad'}</span>
                  </button>
                )
              })}
            </div>
          </CardHeader>

          <AnimatePresence mode="wait" initial={false}>
            {secondaryView === 'distribution' ? (
              <motion.div
                key="distribution"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                transition={{ duration: 0.18, ease: 'easeOut' }}
                className="px-4 pb-3 pt-1.5 flex flex-col justify-between flex-1 min-h-0 w-full"
              >
                <div className="flex flex-col justify-center flex-1 min-h-0 overflow-hidden">
                  {positions.length > 0 ? (
                    <AllocationChart
                      positions={positions}
                      mode="type"
                      showLegend={false}
                      height={260}
                    />
                  ) : (
                    <div className="flex h-full items-center justify-center text-slate-500 text-sm">
                      Sin posiciones registradas
                    </div>
                  )}
                </div>

                {/* Allocation Stats Strip */}
                {allocStats && (
                  <div className="grid grid-cols-2 gap-2 pt-2 border-t border-slate-100 dark:border-white/[0.06] text-xs shrink-0">
                    <div
                      className="flex items-center justify-between gap-1.5 px-3 py-1 rounded-xl h-[32px] sm:h-[34px] bg-slate-100/90 dark:bg-[#252526] border border-slate-200/90 dark:border-white/[0.08] shadow-2xs hover:border-slate-300 dark:hover:border-white/20 transition-colors min-w-0"
                      title={allocStats.box1Title}
                    >
                      <div className="flex items-center gap-1.5 min-w-0 shrink-0">
                        <div className="w-5 h-5 rounded-md flex items-center justify-center bg-violet-500/10 text-violet-600 dark:text-violet-400 shrink-0">
                          <PieChart size={12} />
                        </div>
                        <span className="text-slate-600 dark:text-slate-400 text-[11px] font-bold whitespace-nowrap">
                          {allocStats.box1Label}
                        </span>
                      </div>
                      <span data-private className="font-mono font-extrabold text-slate-950 dark:text-white text-[11px] sm:text-xs whitespace-nowrap shrink-0 pl-1">
                        {allocStats.box1Val}
                      </span>
                    </div>

                    <div
                      className="flex items-center justify-between gap-1.5 px-3 py-1 rounded-xl h-[32px] sm:h-[34px] bg-slate-100/90 dark:bg-[#252526] border border-slate-200/90 dark:border-white/[0.08] shadow-2xs hover:border-slate-300 dark:hover:border-white/20 transition-colors min-w-0"
                      title={allocStats.box2Title}
                    >
                      <div className="flex items-center gap-1.5 min-w-0 shrink-0">
                        <div className="w-5 h-5 rounded-md flex items-center justify-center bg-blue-500/10 text-blue-600 dark:text-blue-400 shrink-0">
                          <Layers size={12} />
                        </div>
                        <span className="text-slate-600 dark:text-slate-400 text-[11px] font-bold whitespace-nowrap">
                          {allocStats.box2Label}
                        </span>
                      </div>
                      <span data-private className="font-mono font-extrabold text-slate-950 dark:text-white text-[11px] sm:text-xs whitespace-nowrap shrink-0 pl-1">
                        {allocStats.box2Val}
                      </span>
                    </div>
                  </div>
                )}
              </motion.div>
            ) : (
              <motion.div
                key="returns"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                transition={{ duration: 0.18, ease: 'easeOut' }}
                className={cn("px-4 pb-3 pt-1.5 flex flex-col justify-between flex-1 min-h-0 w-full transition-opacity duration-300", analyticsFetching ? "opacity-65" : "opacity-100")}
              >
                <div data-private className="flex flex-col justify-center flex-1 min-h-0 overflow-hidden">
                  {analyticsFetching && !analytics ? (
                    <ReturnsChartSkeleton compact={false} height={260} />
                  ) : analytics ? (
                    <ReturnsChart analytics={analytics} compact={false} height={260} />
                  ) : (
                    <div className="flex h-full items-center justify-center text-slate-500 text-sm">
                      Sin datos de rentabilidad
                    </div>
                  )}
                </div>

              {/* Quick Stats Strip */}
              <div className="grid grid-cols-2 gap-2 pt-2 border-t border-slate-100 dark:border-white/[0.06] text-xs shrink-0">
                <div
                  className="flex items-center justify-between gap-1.5 px-3 py-1 rounded-xl h-[32px] sm:h-[34px] bg-slate-100/90 dark:bg-[#252526] border border-slate-200/90 dark:border-white/[0.08] shadow-2xs hover:border-slate-300 dark:hover:border-white/20 transition-colors min-w-0"
                  title={analytics?.return_1d !== undefined ? `Rentabilidad del día (1D): ${fmt.pct(analytics.return_1d)}` : 'Rentabilidad del día (1D)'}
                >
                  <div className="flex items-center gap-1.5 min-w-0 shrink-0">
                    <div className="w-5 h-5 rounded-md flex items-center justify-center bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 shrink-0">
                      <TrendingUp size={12} />
                    </div>
                    <span className="text-slate-600 dark:text-slate-400 text-[11px] font-bold whitespace-nowrap">1D:</span>
                  </div>
                  <span
                    data-private
                    className={cn(
                      'font-mono font-extrabold text-[11px] sm:text-xs whitespace-nowrap shrink-0 pl-1',
                      (analytics?.return_1d ?? 0) >= 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-rose-600 dark:text-rose-400'
                    )}
                  >
                    {analytics?.return_1d !== undefined ? fmt.pct(analytics.return_1d) : '—'}
                  </span>
                </div>

                <div
                  className="flex items-center justify-between gap-1.5 px-3 py-1 rounded-xl h-[32px] sm:h-[34px] bg-slate-100/90 dark:bg-[#252526] border border-slate-200/90 dark:border-white/[0.08] shadow-2xs hover:border-slate-300 dark:hover:border-white/20 transition-colors min-w-0"
                  title={analytics?.return_ytd !== undefined ? `Rentabilidad acumulada en el año (YTD): ${fmt.pct(analytics.return_ytd)}` : 'Rentabilidad acumulada en el año (YTD)'}
                >
                  <div className="flex items-center gap-1.5 min-w-0 shrink-0">
                    <div className="w-5 h-5 rounded-md flex items-center justify-center bg-blue-500/10 text-blue-600 dark:text-blue-400 shrink-0">
                      <Calendar size={12} />
                    </div>
                    <span className="text-slate-600 dark:text-slate-400 text-[11px] font-bold whitespace-nowrap">YTD:</span>
                  </div>
                  <span
                    data-private
                    className={cn(
                      'font-mono font-extrabold text-[11px] sm:text-xs whitespace-nowrap shrink-0 pl-1',
                      (analytics?.return_ytd ?? analytics?.return_1y ?? 0) >= 0
                        ? 'text-emerald-600 dark:text-emerald-400'
                        : 'text-rose-600 dark:text-rose-400'
                    )}
                  >
                    {analytics?.return_ytd !== undefined
                      ? fmt.pct(analytics.return_ytd)
                      : analytics?.return_1y !== undefined
                      ? fmt.pct(analytics.return_1y)
                      : '—'}
                  </span>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </Card>
      </div>

      {/* Matriz de Rendimientos Mensuales */}
      <MoneyWeightedReturnCard />

      <Card delay={0.28} loading={analyticsFetching}>
        <CardHeader>
          <div className="flex items-center gap-2">
            <Calendar className="w-4 h-4 text-blue-500 dark:text-blue-400" />
            <CardTitle>Matriz de Rendimientos Mensuales</CardTitle>
          </div>
          <span className="text-xs text-slate-600 dark:text-slate-400 font-medium">
            Rendimiento neto ponderado en el tiempo mes a mes y acumulación anual
          </span>
        </CardHeader>
        <div data-private className="p-5">
          <MonthlyReturnsHeatmap />
        </div>
      </Card>

      {/* Quantitative Underwater Drawdown & Institutional Risk Ratios */}
      <UnderwaterRiskCard
        analytics={analytics}
        performance={performance}
        totalValue={positions.reduce((acc, p) => acc + (p.current_value || 0), 0)}
        loading={analyticsFetching || perfFetching}
      />

      {/* ── SECCIÓN INSTITUCIONAL MORNINGSTAR MPT & CORRELACIONES ──────── */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 items-stretch">
        <RiskReturnScatterCard />
        <FundCorrelationMatrixCard />
      </div>

      <MptStatsCard />

      {/* Compound Wealth & Monte Carlo Cone Simulator */}
      {positions.length > 0 && (
        <CompoundProjectionCard
          currentValue={positions.reduce((acc, p) => acc + (p.current_value || 0), 0)}
          currentInvested={positions.reduce((acc, p) => acc + (p.invested_amount || 0), 0)}
          defaultMonthlyDca={1250}
          defaultAnnualReturn={analytics?.cagr ?? analytics?.annualized_return ?? 8.5}
          volatility={analytics?.volatility ?? 10.2}
        />
      )}

      {/* Position Breakdown Table */}
      <Card delay={0.35} className="overflow-hidden relative">
        <CardHeader>
          <div className="flex items-center gap-2">
            <Target className="w-4 h-4 text-emerald-500 dark:text-emerald-400" />
            <CardTitle>Rendimiento Relativo por Activo</CardTitle>
          </div>
          <span className="text-xs text-slate-600 dark:text-slate-400 font-medium">Ordenado por mayor plusvalía porcentual</span>
        </CardHeader>
        <div className="overflow-x-auto">
          <table className="w-full text-xs">
            <thead>
              <tr className="border-b border-slate-200/90 dark:border-white/[0.05] bg-slate-50/70 dark:bg-white/[0.01]">
                <th className="px-5 py-3 text-left text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300">
                  Activo
                </th>
                <th className="px-5 py-3 text-left text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300">
                  Tipo
                </th>
                <th className="px-5 py-3 text-right text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300">
                  Coste Medio
                </th>
                <th className="px-5 py-3 text-right text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300">
                  Precio NAV
                </th>
                <th className="px-5 py-3 text-right text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300">
                  P&L €
                </th>
                <th className="px-5 py-3 text-right text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300">
                  P&L %
                </th>
                <th className="px-5 py-3 text-right text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300">
                  Peso
                </th>
              </tr>
            </thead>
            <tbody>
              {positionsLoading && positions.length === 0 ? (
                <TableSkeletonRows rows={6} cols={7} />
              ) : (
                positions
                  .slice()
                  .sort((a, b) => b.unrealized_pnl_pct - a.unrealized_pnl_pct)
                  .map((p) => (
                    <tr data-private
                      key={p.isin}
                      onClick={() => setSelectedPosition(p)}
                      className="group border-b border-slate-100 dark:border-white/[0.03] transition-colors hover:bg-slate-50/80 dark:hover:bg-white/[0.035] cursor-pointer last:border-0"
                    >
                    <td className="px-5 py-3.5">
                      <div className="flex items-center gap-3">
                        <CompanyLogo
                          isin={p.isin}
                          ticker={p.ticker || p.isin.slice(0, 4)}
                          name={p.name}
                          domain={p.domain}
                          size="md"
                        />
                        <div className="min-w-0">
                          <div className="font-semibold text-slate-900 dark:text-slate-100 group-hover:text-blue-600 dark:group-hover:text-white transition-colors truncate max-w-[300px] text-[14.3px]">
                            {formatAssetDisplayName(p.name, true)}
                          </div>
                          <div className="font-mono text-xs font-medium text-slate-600 dark:text-slate-400 mt-0.5">{p.isin}</div>
                        </div>
                      </div>
                    </td>
                    <td className="px-5 py-3.5">
                      <AssetBadge type={p.asset_type} isin={p.isin} name={p.name} />
                    </td>
                    <td className="px-5 py-3.5 text-right font-mono text-slate-700 dark:text-slate-300 font-medium">
                      {fmt.currency(p.avg_cost)}
                    </td>
                    <td className="px-5 py-3.5 text-right font-mono font-bold text-slate-900 dark:text-slate-100">
                      {fmt.currency(p.current_price)}
                    </td>
                    <td className="px-5 py-3.5 text-right font-mono">
                      <PnlBadge value={p.unrealized_pnl} />
                    </td>
                    <td className="px-5 py-3.5 text-right font-mono">
                      <PnlBadge value={p.unrealized_pnl_pct} suffix="%" />
                    </td>
                    <td className="px-5 py-3.5 text-right">
                      <div className="flex items-center justify-end gap-2">
                        <div className="h-1.5 w-12 overflow-hidden rounded-full bg-slate-200 dark:bg-white/[0.08]">
                          <div
                            className="h-full rounded-full bg-gradient-to-r from-blue-500 to-indigo-500"
                            style={{ width: `${Math.min(p.weight, 100)}%` }}
                          />
                        </div>
                        <span className="w-10 text-right tabular-nums font-mono text-slate-500 dark:text-slate-400 font-medium">
                          {p.weight.toFixed(1)}%
                        </span>
                      </div>
                    </td>
                  </tr>
                )))}
            </tbody>
          </table>
        </div>
      </Card>
      </div>

      {/* Position Detail Modal */}
      <PositionDetailModal
        position={selectedPosition}
        onClose={() => setSelectedPosition(null)}
      />
    </div>
  )
}

export default AnalyticsPage
