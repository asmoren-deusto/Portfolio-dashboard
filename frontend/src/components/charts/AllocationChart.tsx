import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { PieChart, Pie, Cell, ResponsiveContainer } from 'recharts'
import { PALETTE_LIGHT, PALETTE_DARK, fmt, getAssetColorMap, getAssetTypeColor, getAssetFamily, formatAssetDisplayName } from '@/lib/utils'
import { useAppStore } from '@/store/appStore'
import type { Position } from '@/lib/mockData'
import { analyzePortfolioDiversification, resolveAssetTaxonomy } from '@/lib/diversificationEngine'

interface AllocationChartProps {
  positions: Position[]
  mode?: 'asset' | 'type' | 'broker' | 'geo'
  showLegend?: boolean
  compactLegendMax?: number
  hoveredIsin?: string | null
  onHoverIsin?: (isin: string | null) => void
  height?: number
}

const TYPE_LABELS: Record<string, string> = {
  equity_fund: 'Fondos RV',
  epsv: 'EPSV',
  fixed_income: 'Renta Fija',
  cash: 'Liquidez',
  crypto: 'Cripto',
  commodity: 'ETC Oro',
  stock: 'Acciones',
  fund: 'Fondos RV',
  etf: 'ETFs',
  etc: 'ETC Oro',
  bond: 'Bonos',
}

export function AllocationChart({
  positions,
  mode = 'asset',
  showLegend = false,
  compactLegendMax,
  hoveredIsin = null,
  onHoverIsin,
  height,
}: AllocationChartProps) {
  const [hoveredIndex, setHoveredIndex] = useState<number | null>(null)
  const theme = useAppStore((s) => s.theme)
  const selectedBroker = useAppStore((s) => s.selectedBroker)
  const refreshAnimKey = useAppStore((s) => s.refreshAnimKey)
  const palette = theme === 'dark' ? PALETTE_DARK : PALETTE_LIGHT
  const assetColorMap = getAssetColorMap(positions, theme)

  const chartHeight = height ?? (showLegend ? 235 : 295)
  const isCompact = chartHeight <= 265
  const isLarge = chartHeight >= 295
  const innerRadius = showLegend ? 68 : (isLarge ? 90 : (isCompact ? 76 : 86))
  const outerRadius = showLegend ? 98 : (isLarge ? 128 : (isCompact ? 108 : 122))
  const centerMaxW = showLegend ? 'max-w-[120px]' : (isLarge ? 'max-w-[148px]' : (isCompact ? 'max-w-[126px]' : 'max-w-[140px]'))

  if (!positions || positions.length === 0) {
    return (
      <div
        style={{ height: chartHeight }}
        className="flex items-center justify-center text-slate-400 dark:text-slate-500 text-sm"
      >
        Sin datos de asignación
      </div>
    )
  }

  let data: {
    isin?: string
    key?: string
    name: string
    fullName: string
    value: number
    pct: number
    color?: string
  }[]

  if (mode === 'type') {
    const groups: Record<string, number> = {}
    positions.forEach((p) => {
      const fam = getAssetFamily(p)
      groups[fam] = (groups[fam] ?? 0) + (p.current_value ?? 0)
    })
    const totalGroup = Object.values(groups).reduce((s, v) => s + v, 0)
    data = Object.entries(groups)
      .sort((a, b) => b[1] - a[1])
      .map(([k, v]) => {
        const label = TYPE_LABELS[k] ?? k
        return {
          key: k,
          name: label,
          fullName: label,
          value: v,
          pct: totalGroup > 0 ? (v / totalGroup) * 100 : 0,
          color: getAssetTypeColor(k, theme),
        }
      })
  } else if (mode === 'broker') {
    const groups: Record<string, number> = {}
    positions.forEach((p) => {
      const broker = p.broker || 'Otros'
      groups[broker] = (groups[broker] ?? 0) + (p.current_value ?? 0)
    })
    const totalGroup = Object.values(groups).reduce((s, v) => s + v, 0)
    data = Object.entries(groups).map(([k, v]) => ({
      key: k,
      name: k,
      fullName: k,
      value: v,
      pct: totalGroup > 0 ? (v / totalGroup) * 100 : 0,
    }))
  } else if (mode === 'geo') {
    const diagnosis = analyzePortfolioDiversification(positions)
    const totalGroup = diagnosis.totalPortfolioValue || positions.reduce((s, p) => s + (p.current_value ?? 0), 0)
    data = diagnosis.geographicBreakdown
      .filter((g) => g.portfolioValue > 0.01)
      .map((g) => ({
        key: g.region.id,
        name: g.region.shortName,
        fullName: `${g.region.flag} ${g.region.name}`,
        value: g.portfolioValue,
        pct: totalGroup > 0 ? (g.portfolioValue / totalGroup) * 100 : 0,
        color: g.region.color,
      }))
  } else {
    data = positions.map((p) => ({
      isin: p.isin,
      name: p.name || p.isin,
      fullName: p.name || p.isin,
      value: p.current_value ?? 0,
      pct: p.weight ?? 0,
      color: assetColorMap[p.isin],
    }))
  }

  const total = data.reduce((s, d) => s + (d.value ?? 0), 0)
  if (total <= 0) {
    return (
      <div
        style={{ height: chartHeight }}
        className="flex items-center justify-center text-slate-400 dark:text-slate-500 text-sm"
      >
        Sin datos de asignación
      </div>
    )
  }

  // Resolve external hovered index from hoveredIsin
  let externalIndex = -1
  if (hoveredIsin) {
    if (mode === 'asset') {
      externalIndex = data.findIndex((d) => d.isin === hoveredIsin)
    } else if (mode === 'geo') {
      const pos = positions.find((p) => p.isin === hoveredIsin)
      if (pos) {
        const tax = resolveAssetTaxonomy(pos)
        const topReg = Object.entries(tax.geo).sort((a, b) => b[1] - a[1])[0]
        if (topReg) {
          externalIndex = data.findIndex((d) => d.key === topReg[0])
        }
      }
    } else {
      const pos = positions.find((p) => p.isin === hoveredIsin)
      const targetType = pos ? getAssetFamily(pos) : 'equity_fund'
      externalIndex = data.findIndex((d) => d.key === targetType)
    }
  }

  const activeIndex = hoveredIndex !== null ? hoveredIndex : (externalIndex >= 0 ? externalIndex : null)
  const hoveredItem = activeIndex !== null && data[activeIndex] ? data[activeIndex] : null

  return (
    <div className="flex flex-col gap-3 min-w-0 w-full">
      {/* Donut Chart Container */}
      <div
        key={`alloc-wrapper-${selectedBroker}-${refreshAnimKey}-${mode}`}
        style={{ height: chartHeight }}
        className="relative flex items-center justify-center w-full min-w-0"
      >
        <ResponsiveContainer width="100%" height={chartHeight}>
          <PieChart key={`alloc-pie-${mode}-${selectedBroker}-${refreshAnimKey}-${data.length}-${Math.round(total)}`}>
            <Pie
              data={data}
              cx="50%"
              cy="50%"
              innerRadius={innerRadius}
              outerRadius={outerRadius}
              paddingAngle={2.5}
              dataKey="value"
              strokeWidth={0}
              isAnimationActive={true}
              animationBegin={0}
              animationDuration={550}
              animationEasing="ease-out"
              onMouseEnter={(_, index) => {
                setHoveredIndex(index)
                if (onHoverIsin && data[index]) {
                  onHoverIsin(data[index].isin ?? null)
                }
              }}
              onMouseLeave={() => {
                setHoveredIndex(null)
                if (onHoverIsin) {
                  onHoverIsin(null)
                }
              }}
            >
              {data.map((d, i) => (
                <Cell
                  key={d.key || d.isin || d.name || i}
                  fill={d.color || palette[i % palette.length]}
                  opacity={activeIndex === null || activeIndex === i ? 1 : 0.4}
                  style={{
                    cursor: 'pointer',
                    transition: 'opacity 0.1s ease',
                    filter: activeIndex === i ? 'drop-shadow(0 2px 8px rgba(0,0,0,0.18))' : 'none',
                  }}
                />
              ))}
            </Pie>
          </PieChart>
        </ResponsiveContainer>

        {/* Center label */}
        <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-center px-3 z-10">
          <div className={`${centerMaxW} flex flex-col items-center justify-center min-h-[72px]`}>
            <AnimatePresence mode="wait" initial={false}>
              {hoveredItem ? (
                <motion.div
                  key={hoveredItem.isin || hoveredItem.name}
                  initial={{ opacity: 0, scale: 0.96 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.96 }}
                  transition={{ duration: 0.07, ease: 'easeOut' }}
                  className="flex flex-col items-center justify-center w-full"
                >
                  <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 truncate w-full">
                    {hoveredItem.name}
                  </span>
                  <span data-private className="text-xl font-bold text-slate-950 dark:text-white tabular-nums tracking-tight my-0.5">
                    {fmt.currency(hoveredItem.value)}
                  </span>
                  <span data-private className="text-xs font-bold font-mono text-blue-600 dark:text-blue-400 mt-0.5">
                    {(hoveredItem.pct ?? 0).toFixed(1)}%
                  </span>
                </motion.div>
              ) : (
                <motion.div
                  key="total"
                  initial={{ opacity: 0, scale: 0.96 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.96 }}
                  transition={{ duration: 0.07, ease: 'easeOut' }}
                  className="flex flex-col items-center justify-center w-full"
                >
                  <span className="text-[11px] uppercase tracking-wider text-slate-500 dark:text-slate-400 font-bold">
                    Total
                  </span>
                  <span data-private className="text-2xl font-bold text-slate-950 dark:text-slate-100 tabular-nums tracking-tight my-0.5">
                    {fmt.currency(total)}
                  </span>
                  <span data-private className="text-[11px] font-medium text-slate-500 dark:text-slate-400 mt-0.5">
                    {data.length} {mode === 'asset' ? 'posiciones' : mode === 'geo' ? 'regiones' : 'tipos'}
                  </span>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </div>
      </div>

      {/* Compact Mini-Legend for Overview Card */}
      {!showLegend && compactLegendMax && compactLegendMax > 0 && (
        <div className="grid grid-cols-2 gap-x-2 gap-y-1 px-0.5 pt-1 border-t border-slate-100/80 dark:border-white/[0.05]">
          {[...data]
            .map((d, originalIdx) => ({ ...d, originalIdx }))
            .sort((a, b) => b.value - a.value)
            .slice(0, compactLegendMax)
            .map((d) => {
              const isHovered = activeIndex === d.originalIdx
              const shortLabel = d.isin ? formatAssetDisplayName(d.name, true, d.isin) : d.name
              return (
                <div
                  key={d.key || d.isin || d.name}
                  onMouseEnter={() => {
                    setHoveredIndex(d.originalIdx)
                    if (onHoverIsin && d.isin) onHoverIsin(d.isin)
                  }}
                  onMouseLeave={() => {
                    setHoveredIndex(null)
                    if (onHoverIsin) onHoverIsin(null)
                  }}
                  className={`flex items-center gap-1.5 py-0.5 px-1.5 rounded-md transition-colors cursor-pointer min-w-0 ${
                    isHovered
                      ? 'bg-slate-100 dark:bg-white/10'
                      : 'hover:bg-slate-50 dark:hover:bg-white/[0.04]'
                  }`}
                >
                  <span
                    className="w-2 h-2 rounded-full shrink-0"
                    style={{ backgroundColor: d.color || palette[d.originalIdx % palette.length] }}
                  />
                  <span
                    title={shortLabel}
                    className="flex-1 truncate text-[10.5px] font-medium text-slate-600 dark:text-slate-300"
                  >
                    {shortLabel}
                  </span>
                  <span className="font-mono text-[10.5px] font-bold text-slate-800 dark:text-slate-200 tabular-nums shrink-0">
                    {(d.pct ?? 0).toFixed(0)}%
                  </span>
                </div>
              )
            })}
        </div>
      )}

      {/* Legend in 2 columns */}
      {showLegend && (
        <div className="grid grid-cols-2 gap-x-3 gap-y-1.5 px-0.5 pt-0.5">
          {data.map((d, i) => {
            const isHovered = activeIndex === i
            const isOtherHovered = activeIndex !== null && !isHovered

            return (
              <div
                key={d.name + i}
                onMouseEnter={() => {
                  setHoveredIndex(i)
                  if (onHoverIsin && d.isin) onHoverIsin(d.isin)
                }}
                onMouseLeave={() => {
                  setHoveredIndex(null)
                  if (onHoverIsin) onHoverIsin(null)
                }}
                style={{ opacity: isOtherHovered ? 0.45 : 1, transition: 'opacity 0.08s ease' }}
                className={`flex items-center gap-1.5 py-1 px-1.5 rounded-lg transition-colors cursor-pointer ${
                  isHovered
                    ? 'bg-slate-100/90 dark:bg-white/10 ring-1 ring-slate-200/90 dark:ring-white/10'
                    : 'hover:bg-slate-50 dark:hover:bg-white/[0.04]'
                }`}
              >
                <div
                  className="h-2 w-2 flex-shrink-0 rounded-full transition-transform"
                  style={{
                    background: d.color || palette[i % palette.length],
                    transform: isHovered ? 'scale(1.25)' : 'scale(1)',
                  }}
                />
                <span
                  title={d.fullName || d.name}
                  className={`flex-1 truncate text-xs transition-colors ${
                    isHovered
                      ? 'font-bold text-slate-900 dark:text-white'
                      : 'font-medium text-slate-700 dark:text-slate-300'
                  }`}
                >
                  {d.name}
                </span>
                <span
                  className={`tabular-nums font-mono text-xs shrink-0 transition-colors ${
                    isHovered
                      ? 'font-bold text-slate-950 dark:text-white'
                      : 'font-semibold text-slate-800 dark:text-slate-200'
                  }`}
                >
                  {(d.pct ?? 0).toFixed(1)}%
                </span>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}

export function AllocationChartSkeleton({ height = 260 }: { height?: number }) {
  return (
    <div style={{ height }} className="w-full flex flex-col items-center justify-center p-4 gap-4 animate-pulse">
      <div className="w-36 h-36 rounded-full border-[18px] border-slate-200/60 dark:border-white/[0.06]" />
      <div className="w-full flex justify-center gap-3">
        <div className="w-16 h-2.5 bg-slate-200/60 dark:bg-white/[0.04] rounded" />
        <div className="w-16 h-2.5 bg-slate-200/60 dark:bg-white/[0.04] rounded" />
        <div className="w-16 h-2.5 bg-slate-200/60 dark:bg-white/[0.04] rounded" />
      </div>
    </div>
  )
}

