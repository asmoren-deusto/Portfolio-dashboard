import React, { useMemo, useState, useEffect } from 'react'
import {
  Sliders,
  ArrowLeftRight,
  PlusCircle,
  RotateCcw,
  CheckCircle2,
  ArrowRight,
  ShieldCheck,
} from 'lucide-react'
import { Card, CardHeader, CardTitle } from '@/components/ui/Card'
import { CompanyLogo } from '@/components/ui/CompanyLogo'
import { AssetBadge } from '@/components/ui/Badge'
import { cn, fmt, formatAssetDisplayName, getAssetColorMap } from '@/lib/utils'
import { classifyPositionTaxRegime } from '@/lib/taxAndBondEngine'
import { useAppStore } from '@/store/appStore'
import type { Position } from '@/lib/mockData'

interface TargetPortfolioRebalancerCardProps {
  positions: Position[]
}

const STORAGE_KEY = 'portfolio_custom_target_weights_v1'

/**
 * Pesos objetivo institucionales recomendados por ISIN para una cartera diversificada a largo plazo.
 * Si hay otros activos o faltan algunos, se normalizan dinámicamente al 100%.
 */
const INSTITUTIONAL_MODEL_HINTS: Record<string, number> = {
  'IE0032126645': 21.0, // Vanguard US S&P 500 (moderando concentración USA)
  '0192#0011': 16.5,    // Indexa Más Rentabilidad EPSV
  'LU0261952682': 10.0, // Fidelity Euro 50 Index
  'IE000QAZP7L2': 9.0,  // iShares Emerging Markets Index
  'IE00BYX5NH74': 8.0,  // Fidelity MSCI Japan Hedged
  'LU0302296495': 7.5,  // DNB Fund Technology (satélite temático controlado)
  'LU1372006947': 7.5,  // Cobas Selection Fund (satélite value)
  'ES0146309002': 2.5,  // Horos Value Internacional
  'IE0007201266': 4.5,  // Vanguard Pacific ex-Japan
  'LU0840158819': 6.0,  // Storm Bond Fund RC EUR
  'ES0000012411': 5.0,  // Bono Gobierno España 5.75% Jul 32
  'BTC-EUR': 2.5,       // Bitcoin (satélite asimétrico acotado <=3%)
}

function buildInstitutionalTargets(positions: Position[]): Record<string, number> {
  const raw: Record<string, number> = {}
  let sum = 0
  for (const p of positions) {
    const hint = INSTITUTIONAL_MODEL_HINTS[p.isin]
    const w = hint !== undefined ? hint : Math.max(0.5, Number((p.weight || 1).toFixed(1)))
    raw[p.isin] = w
    sum += w
  }
  const normalized: Record<string, number> = {}
  if (sum <= 0) return normalized
  let running = 0
  positions.forEach((p, idx) => {
    if (idx === positions.length - 1) {
      normalized[p.isin] = Math.max(0, Number((100 - running).toFixed(1)))
    } else {
      const val = Number(((raw[p.isin] / sum) * 100).toFixed(1))
      normalized[p.isin] = val
      running += val
    }
  })
  return normalized
}

export const TargetPortfolioRebalancerCard: React.FC<TargetPortfolioRebalancerCardProps> = ({
  positions,
}) => {
  const theme = useAppStore((s) => s.theme)
  const validPositions = useMemo(
    () =>
      positions
        .filter(
          (p) =>
            p.isin !== 'TR_TRANSFER' &&
            !p.isin.startsWith('TR_') &&
            p.name !== 'Cartera Trade Republic' &&
            (p.current_value ?? 0) > 0
        )
        .sort((a, b) => (b.current_value ?? 0) - (a.current_value ?? 0)),
    [positions]
  )

  const assetColorMap = useMemo(() => getAssetColorMap(validPositions, theme), [validPositions, theme])

  const [execMode, setExecMode] = useState<'inflow' | 'switch'>('inflow')
  const [inflowEur, setInflowEur] = useState<number>(1500)
  const [targets, setTargets] = useState<Record<string, number>>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY)
      if (saved) return JSON.parse(saved)
    } catch {
      // ignore
    }
    return {}
  })

  // Initialize targets with institutional preset once positions load
  useEffect(() => {
    if (validPositions.length === 0) return
    const missingAny = validPositions.some((p) => targets[p.isin] === undefined)
    if (Object.keys(targets).length === 0 || missingAny) {
      const preset = buildInstitutionalTargets(validPositions)
      setTargets((prev) => {
        const merged = { ...preset, ...prev }
        // Only keep current active ISINs
        const clean: Record<string, number> = {}
        for (const p of validPositions) {
          clean[p.isin] = merged[p.isin] ?? preset[p.isin] ?? Number(p.weight.toFixed(1))
        }
        return clean
      })
    }
  }, [validPositions])

  const applyPreset = (type: 'institutional' | 'current') => {
    const next: Record<string, number> =
      type === 'institutional'
        ? buildInstitutionalTargets(validPositions)
        : Object.fromEntries(validPositions.map((p) => [p.isin, Number(p.weight.toFixed(1))]))
    setTargets(next)
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next))
    } catch {
      // ignore
    }
  }

  const updateTarget = (isin: string, delta: number) => {
    setTargets((prev) => {
      const cur = prev[isin] ?? 0
      const nextVal = Math.max(0, Math.min(100, Number((cur + delta).toFixed(1))))
      const updated = { ...prev, [isin]: nextVal }
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(updated))
      } catch {
        // ignore
      }
      return updated
    })
  }

  const totalValue = useMemo(
    () => validPositions.reduce((s, p) => s + (p.current_value || 0), 0),
    [validPositions]
  )

  const targetSum = useMemo(
    () => validPositions.reduce((s, p) => s + (targets[p.isin] ?? p.weight ?? 0), 0),
    [validPositions, targets]
  )

  const rows = useMemo(() => {
    const normFactor = targetSum > 0 ? 100 / targetSum : 1
    return validPositions.map((p) => {
      const rawTarget = targets[p.isin] ?? p.weight ?? 0
      const effTargetPct = rawTarget * normFactor
      const curPct = totalValue > 0 ? ((p.current_value || 0) / totalValue) * 100 : p.weight
      const diffPct = curPct - effTargetPct // positive = overweight, negative = underweight
      const targetEur = totalValue * (effTargetPct / 100)
      const diffEur = (p.current_value || 0) - targetEur
      const isSwitchable = classifyPositionTaxRegime(p).regime === 'traspasable'
      return {
        pos: p,
        rawTarget,
        effTargetPct,
        curPct,
        diffPct,
        targetEur,
        diffEur,
        isSwitchable,
      }
    })
  }, [validPositions, targets, targetSum, totalValue])

  // 1. Optimal Cash-Inflow Orders (only buys underweight positions proportionally to post-inflow gap)
  const inflowOrders = useMemo(() => {
    if (inflowEur <= 0 || totalValue <= 0) return []
    const futureTotal = totalValue + inflowEur
    const normFactor = targetSum > 0 ? 100 / targetSum : 1
    const deficits = rows
      .filter((r) => classifyPositionTaxRegime(r.pos).regime !== 'cash')
      .map((r) => {
        const futureTargetEur = futureTotal * (((targets[r.pos.isin] ?? r.curPct) * normFactor) / 100)
        const needEur = Math.max(0, futureTargetEur - (r.pos.current_value || 0))
        return { ...r, needEur }
      })
      .filter((r) => r.needEur > 15)
      .sort((a, b) => b.needEur - a.needEur)

    const totalNeed = deficits.reduce((s, d) => s + d.needEur, 0)
    if (totalNeed <= 0) return []

    return deficits
      .map((d) => {
        const buyEur = Math.round((d.needEur / totalNeed) * inflowEur)
        const newWeight = ((d.pos.current_value + buyEur) / futureTotal) * 100
        return {
          pos: d.pos,
          buyEur,
          shareOfInflowPct: (buyEur / inflowEur) * 100,
          curPct: d.curPct,
          newWeight,
          effTargetPct: d.effTargetPct,
        }
      })
      .filter((o) => o.buyEur >= 25)
  }, [rows, inflowEur, totalValue, targets, targetSum])

  // 2. Tax-Free Switch Orders (Traspasos Internos MyInvestor: ONLY switchable UCITS/FI funds!)
  const switchPairs = useMemo(() => {
    const donors = rows
      .filter((r) => r.isSwitchable && r.diffEur > 250)
      .map((r) => ({ ...r, rem: r.diffEur }))
      .sort((a, b) => b.rem - a.rem)

    const receivers = rows
      .filter((r) => r.isSwitchable && r.diffEur < -250)
      .map((r) => ({ ...r, rem: Math.abs(r.diffEur) }))
      .sort((a, b) => b.rem - a.rem)

    const pairs: Array<{ from: Position; to: Position; amountEur: number }> = []
    let i = 0
    let j = 0
    while (i < donors.length && j < receivers.length) {
      const amt = Math.min(donors[i].rem, receivers[j].rem)
      if (amt >= 200) {
        pairs.push({
          from: donors[i].pos,
          to: receivers[j].pos,
          amountEur: Math.round(amt / 10) * 10,
        })
      }
      donors[i].rem -= amt
      receivers[j].rem -= amt
      if (donors[i].rem < 100) i++
      if (receivers[j].rem < 100) j++
    }
    return pairs
  }, [rows])

  if (validPositions.length === 0) return null

  return (
    <Card className="p-4 sm:p-6">
      <CardHeader className="px-0 pt-0 pb-4 mb-4 border-b border-slate-100 dark:border-white/[0.06] flex-wrap gap-3">
        <div className="flex items-center gap-3 min-w-0">
          <div className="p-2 rounded-xl bg-blue-500/10 text-blue-600 dark:text-blue-400 border border-blue-500/20 shrink-0">
            <Sliders className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <CardTitle className="text-sm sm:text-base font-bold">
                Asistente de Pesos Objetivo y Órdenes de Rebalanceo por Fondo
              </CardTitle>
              <span className="text-[10.5px] font-mono font-bold px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border border-emerald-500/25">
                Ejecución Real por ISIN · 0% IRPF
              </span>
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Ajusta el peso objetivo de cada activo concreto y obtén las órdenes exactas de compra o traspaso exento
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 ml-auto flex-wrap">
          <button
            type="button"
            onClick={() => applyPreset('institutional')}
            className="h-8 px-3 rounded-lg bg-blue-500/10 hover:bg-blue-500/20 text-blue-700 dark:text-blue-300 border border-blue-500/25 text-xs font-semibold transition-colors cursor-pointer"
            title="Aplicar cartera modelo institucional equilibrada"
          >
            Modelo Institucional
          </button>
          <button
            type="button"
            onClick={() => applyPreset('current')}
            className="h-8 px-2.5 rounded-lg bg-slate-100 hover:bg-slate-200/80 dark:bg-white/[0.05] dark:hover:bg-white/[0.1] text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-white/10 text-xs font-semibold inline-flex items-center gap-1 transition-colors cursor-pointer"
            title="Igualar objetivos a tus pesos actuales como punto de partida"
          >
            <RotateCcw size={12} />
            <span>Igualar Actual</span>
          </button>
        </div>
      </CardHeader>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        {/* Left Table: Target Weights vs Actual Weights per Asset (7 cols) */}
        <div className="xl:col-span-7 overflow-x-auto">
          <div className="flex items-center justify-between text-xs mb-2">
            <span className="font-bold text-slate-700 dark:text-slate-300">
              Asignación por Posición ({rows.length} activos)
            </span>
            <span
              className={cn(
                'font-mono font-bold px-2 py-0.5 rounded-md border text-[11px]',
                Math.abs(targetSum - 100) < 0.2
                  ? 'bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border-emerald-500/25'
                  : 'bg-amber-500/10 text-amber-700 dark:text-amber-300 border-amber-500/25'
              )}
            >
              Suma objetivos: {targetSum.toFixed(1)}% {Math.abs(targetSum - 100) >= 0.2 ? '(auto-normalizado a 100%)' : ''}
            </span>
          </div>

          <table className="w-full text-xs border-collapse">
            <thead>
              <tr className="border-b border-slate-200/80 dark:border-white/[0.08] text-[10.5px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                <th className="py-2 text-left">Activo</th>
                <th className="py-2 text-right">Actual</th>
                <th className="py-2 text-center">Objetivo %</th>
                <th className="py-2 text-right">Desviación</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-white/[0.04]">
              {rows.map((r) => {
                const color = assetColorMap[r.pos.isin] || '#3b82f6'
                return (
                  <tr key={r.pos.isin} className="hover:bg-slate-50/70 dark:hover:bg-white/[0.02] transition-colors">
                    <td className="py-2 pr-2">
                      <div className="flex items-center gap-2 min-w-0">
                        <span className="w-2 h-2 rounded-full shrink-0" style={{ backgroundColor: color }} />
                        <CompanyLogo
                          isin={r.pos.isin}
                          ticker={r.pos.ticker || r.pos.isin.slice(0, 4)}
                          name={r.pos.name}
                          domain={r.pos.domain}
                          size="xs"
                        />
                        <span className="font-semibold text-slate-900 dark:text-slate-100 truncate max-w-[165px] sm:max-w-[210px]">
                          {formatAssetDisplayName(r.pos.name, true, r.pos.isin)}
                        </span>
                        <AssetBadge type={r.pos.asset_type} isin={r.pos.isin} name={r.pos.name} className="hidden sm:inline-flex" />
                      </div>
                    </td>

                    <td className="py-2 px-2 text-right font-mono font-bold text-slate-800 dark:text-slate-200 whitespace-nowrap">
                      {r.curPct.toFixed(1)}%
                    </td>

                    <td className="py-2 px-2">
                      <div className="flex items-center justify-center gap-1">
                        <button
                          type="button"
                          onClick={() => updateTarget(r.pos.isin, -0.5)}
                          className="w-5 h-5 rounded bg-slate-100 hover:bg-slate-200 dark:bg-white/[0.06] dark:hover:bg-white/15 font-mono font-bold text-slate-700 dark:text-slate-200 flex items-center justify-center cursor-pointer"
                        >
                          -
                        </button>
                        <span className="w-12 text-center font-mono font-extrabold text-blue-600 dark:text-blue-400">
                          {r.effTargetPct.toFixed(1)}%
                        </span>
                        <button
                          type="button"
                          onClick={() => updateTarget(r.pos.isin, 0.5)}
                          className="w-5 h-5 rounded bg-slate-100 hover:bg-slate-200 dark:bg-white/[0.06] dark:hover:bg-white/15 font-mono font-bold text-slate-700 dark:text-slate-200 flex items-center justify-center cursor-pointer"
                        >
                          +
                        </button>
                      </div>
                    </td>

                    <td data-private className="py-2 pl-2 text-right font-mono whitespace-nowrap">
                      <span
                        className={cn(
                          'font-bold',
                          Math.abs(r.diffPct) < 1.0
                            ? 'text-slate-500 dark:text-slate-400'
                            : r.diffPct > 0
                              ? 'text-amber-600 dark:text-amber-400'
                              : 'text-blue-600 dark:text-blue-400'
                        )}
                      >
                        {r.diffPct > 0 ? '+' : ''}
                        {r.diffPct.toFixed(1)} pp
                      </span>
                      <span className="block text-[10.5px] text-slate-400">
                        {r.diffEur > 0 ? '+' : ''}
                        {fmt.currency(r.diffEur)}
                      </span>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>

        {/* Right Action Plan Panel: Inflow Orders vs Tax-Free MyInvestor Switches (5 cols) */}
        <div className="xl:col-span-5 flex flex-col justify-between rounded-2xl bg-slate-50/90 dark:bg-white/[0.025] border border-slate-200/80 dark:border-white/[0.06] p-4 space-y-3.5">
          <div>
            <div className="flex items-center justify-between gap-2 mb-3">
              <span className="text-xs font-extrabold uppercase tracking-wider text-slate-700 dark:text-slate-200">
                Plan de Ejecución Sugerido
              </span>

              <div className="inline-flex items-center rounded-lg border border-slate-200 dark:border-white/10 bg-white dark:bg-[#202022] p-0.5">
                <button
                  type="button"
                  onClick={() => setExecMode('inflow')}
                  className={cn(
                    'px-2.5 py-1 rounded-md text-xs font-semibold inline-flex items-center gap-1 cursor-pointer transition-colors',
                    execMode === 'inflow'
                      ? 'bg-blue-600 text-white font-bold'
                      : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
                  )}
                >
                  <PlusCircle size={12} />
                  <span>Aportación</span>
                </button>
                <button
                  type="button"
                  onClick={() => setExecMode('switch')}
                  className={cn(
                    'px-2.5 py-1 rounded-md text-xs font-semibold inline-flex items-center gap-1 cursor-pointer transition-colors',
                    execMode === 'switch'
                      ? 'bg-emerald-600 text-white font-bold'
                      : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
                  )}
                >
                  <ArrowLeftRight size={12} />
                  <span>Traspasos</span>
                </button>
              </div>
            </div>

            {execMode === 'inflow' ? (
              <div data-private className="space-y-3">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-semibold text-slate-600 dark:text-slate-400">
                    Importe a aportar:
                  </span>
                  <div className="flex items-center gap-1">
                    {[500, 1000, 1500, 3000].map((amt) => (
                      <button
                        key={amt}
                        type="button"
                        onClick={() => setInflowEur(amt)}
                        className={cn(
                          'px-2 py-1 rounded-lg text-[11px] font-mono font-bold border cursor-pointer transition-colors',
                          inflowEur === amt
                            ? 'bg-blue-600 text-white border-blue-600'
                            : 'bg-white dark:bg-[#252526] border-slate-200 dark:border-white/10 text-slate-700 dark:text-slate-300'
                        )}
                      >
                        +{amt}€
                      </button>
                    ))}
                  </div>
                </div>

                {inflowOrders.length > 0 ? (
                  <div className="space-y-2">
                    {inflowOrders.map((o) => (
                      <div
                        key={o.pos.isin}
                        className="p-2.5 rounded-xl bg-white dark:bg-[#1e1e20] border border-slate-200/80 dark:border-white/[0.08] flex items-center justify-between gap-2"
                      >
                        <div className="flex items-center gap-2 min-w-0">
                          <CompanyLogo
                            isin={o.pos.isin}
                            ticker={o.pos.ticker || o.pos.isin.slice(0, 4)}
                            name={o.pos.name}
                            domain={o.pos.domain}
                            size="xs"
                          />
                          <div className="min-w-0">
                            <div className="text-xs font-bold text-slate-900 dark:text-white truncate">
                              {formatAssetDisplayName(o.pos.name, true, o.pos.isin)}
                            </div>
                            <div className="text-[10.5px] font-mono text-slate-500 dark:text-slate-400">
                              {o.curPct.toFixed(1)}% →{' '}
                              <strong className="text-blue-600 dark:text-blue-400">
                                {o.newWeight.toFixed(1)}%
                              </strong>{' '}
                              (obj. {o.effTargetPct.toFixed(1)}%)
                            </div>
                          </div>
                        </div>

                        <div className="text-right shrink-0">
                          <span className="font-mono text-sm font-extrabold text-emerald-600 dark:text-emerald-400 block">
                            +{fmt.currency(o.buyEur)}
                          </span>
                          <span className="text-[10px] font-mono text-slate-400">
                            {o.shareOfInflowPct.toFixed(0)}% del aporte
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="p-4 rounded-xl bg-emerald-500/8 border border-emerald-500/20 text-xs text-emerald-700 dark:text-emerald-300 flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 shrink-0" />
                    <span>Tu cartera ya está perfectamente alineada con los pesos objetivo seleccionados.</span>
                  </div>
                )}
              </div>
            ) : (
              <div data-private className="space-y-2.5">
                <p className="text-[11px] text-slate-500 dark:text-slate-400 leading-relaxed">
                  Órdenes exclusivas entre <strong>fondos de inversión traspasables</strong> (excluye EPSV, Bono y Cripto para garantizar <strong>0,00 € de impacto en IRPF</strong>):
                </p>

                {switchPairs.length > 0 ? (
                  <div className="space-y-2">
                    {switchPairs.map((pair, idx) => (
                      <div
                        key={`${pair.from.isin}-${pair.to.isin}-${idx}`}
                        className="p-3 rounded-xl bg-white dark:bg-[#1e1e20] border border-emerald-500/25 space-y-2"
                      >
                        <div className="flex items-center justify-between text-xs">
                          <span className="font-mono text-[10.5px] font-bold uppercase tracking-wider text-emerald-600 dark:text-emerald-400">
                            Traspaso Exento #{idx + 1}
                          </span>
                          <span className="font-mono text-sm font-extrabold text-slate-900 dark:text-white">
                            {fmt.currency(pair.amountEur)}
                          </span>
                        </div>

                        <div className="flex items-center gap-1.5 text-xs">
                          <span className="px-2 py-1 rounded-lg bg-rose-500/8 border border-rose-500/20 text-rose-700 dark:text-rose-300 font-semibold truncate flex-1">
                            {formatAssetDisplayName(pair.from.name, true, pair.from.isin)}
                          </span>
                          <ArrowRight size={14} className="text-slate-400 shrink-0" />
                          <span className="px-2 py-1 rounded-lg bg-emerald-500/8 border border-emerald-500/20 text-emerald-700 dark:text-emerald-300 font-semibold truncate flex-1">
                            {formatAssetDisplayName(pair.to.name, true, pair.to.isin)}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="p-4 rounded-xl bg-emerald-500/8 border border-emerald-500/20 text-xs text-emerald-700 dark:text-emerald-300 flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 shrink-0" />
                    <span>
                      Ningún fondo traspasable supera el umbral mínimo de desviación (±250 €) frente a tu objetivo.
                    </span>
                  </div>
                )}
              </div>
            )}
          </div>

          <div className="pt-2.5 border-t border-slate-200/70 dark:border-white/[0.06] flex items-center gap-2 text-[11px] text-slate-500 dark:text-slate-400">
            <ShieldCheck size={14} className="text-emerald-500 shrink-0" />
            <span>
              Tus pesos personalizados se guardan automáticamente en este navegador.
            </span>
          </div>
        </div>
      </div>
    </Card>
  )
}
