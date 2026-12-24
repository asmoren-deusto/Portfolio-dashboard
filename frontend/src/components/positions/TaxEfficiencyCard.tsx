import React, { useMemo, useState } from 'react'
import {
  ShieldCheck,
  Scale,
  ArrowLeftRight,
  PiggyBank,
  Sparkles,
  ChevronDown,
  CheckCircle2,
  AlertCircle,
} from 'lucide-react'
import { Card, CardHeader, CardTitle } from '@/components/ui/Card'
import { CompanyLogo } from '@/components/ui/CompanyLogo'
import { cn, fmt, formatAssetDisplayName } from '@/lib/utils'
import {
  calculateBasqueSavingsTax,
  classifyPositionTaxRegime,
} from '@/lib/taxAndBondEngine'
import type { Position } from '@/lib/mockData'

interface TaxEfficiencyCardProps {
  positions: Position[]
  onSelectPosition?: (pos: Position) => void
}

type TaxTab = 'shield' | 'simulator' | 'epsv'

export const TaxEfficiencyCard: React.FC<TaxEfficiencyCardProps> = ({
  positions,
  onSelectPosition,
}) => {
  const [expanded, setExpanded] = useState(true)
  const [activeTab, setActiveTab] = useState<TaxTab>('shield')
  const [simIsin, setSimIsin] = useState<string>('')
  const [sellFractionPct, setSellFractionPct] = useState<number>(100)
  const [marginalIrpfRate, setMarginalIrpfRate] = useState<number>(37)

  const validPositions = useMemo(
    () =>
      positions.filter(
        (p) =>
          p.isin !== 'TR_TRANSFER' &&
          !p.isin.startsWith('TR_') &&
          p.name !== 'Cartera Trade Republic' &&
          (p.current_value ?? 0) > 0
      ),
    [positions]
  )

  const summary = useMemo(() => {
    let switchableGain = 0
    let switchableValue = 0
    let epsvGain = 0
    let epsvValue = 0
    let directGain = 0
    let directValue = 0
    const harvestableLosses: Array<{ pos: Position; lossEur: number; creditEur: number }> = []

    for (const p of validPositions) {
      const { regime } = classifyPositionTaxRegime(p)
      const pnl = p.unrealized_pnl || 0
      const val = p.current_value || 0

      if (regime === 'traspasable') {
        switchableValue += val
        if (pnl > 0) switchableGain += pnl
      } else if (regime === 'epsv') {
        epsvValue += val
        if (pnl > 0) epsvGain += pnl
      } else if (regime === 'direct_tax') {
        directValue += val
        if (pnl > 0) directGain += pnl
      }

      if (pnl < -5 && regime !== 'epsv' && regime !== 'cash') {
        harvestableLosses.push({
          pos: p,
          lossEur: Math.abs(pnl),
          creditEur: Math.round(Math.abs(pnl) * 0.20 * 100) / 100,
        })
      }
    }

    // Peaje fiscal que estarías pagando si esos fondos traspasables hubieran sido ETFs vendidos hoy
    const deferredTaxSaved = calculateBasqueSavingsTax(switchableGain, switchableValue).taxAmount
    const directLatentTax = calculateBasqueSavingsTax(directGain, directValue).taxAmount
    const totalValue = validPositions.reduce((s, p) => s + (p.current_value || 0), 0)
    const shieldedSharePct = totalValue > 0 ? ((switchableValue + epsvValue) / totalValue) * 100 : 0

    return {
      switchableGain,
      switchableValue,
      epsvGain,
      epsvValue,
      directGain,
      directValue,
      deferredTaxSaved,
      directLatentTax,
      shieldedSharePct,
      harvestableLosses: harvestableLosses.sort((a, b) => b.lossEur - a.lossEur),
    }
  }, [validPositions])

  const selectedSimPos = useMemo(() => {
    const candidates = validPositions.filter((p) => classifyPositionTaxRegime(p).regime !== 'cash')
    if (candidates.length === 0) return null
    return candidates.find((p) => p.isin === simIsin) || candidates[0]
  }, [validPositions, simIsin])

  const simCalc = useMemo(() => {
    if (!selectedSimPos) return null
    const frac = sellFractionPct / 100
    const grossSale = (selectedSimPos.current_value || 0) * frac
    const proportionalGain = (selectedSimPos.unrealized_pnl || 0) * frac
    const regimeInfo = classifyPositionTaxRegime(selectedSimPos)
    const basqueTax = calculateBasqueSavingsTax(proportionalGain, grossSale)
    return {
      grossSale,
      proportionalGain,
      regimeInfo,
      basqueTax,
    }
  }, [selectedSimPos, sellFractionPct])

  // EPSV Basque Country Annual Cap Analysis (5.000 €/año individual limit; DCA 416,66 €/mes = 4.999,92 €)
  const epsvAnnualDca = 416.66 * 12 // 4.999,92 €
  const basqueEpsvCap = 5000
  const epsvTaxRefund = Math.round(Math.min(epsvAnnualDca, basqueEpsvCap) * (marginalIrpfRate / 100) * 100) / 100

  if (validPositions.length === 0) return null

  return (
    <Card className="overflow-hidden">
      <CardHeader className="flex-wrap gap-2.5 py-3">
        <div className="flex items-center gap-2.5 min-w-0">
          <div className="p-2 rounded-xl bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20 shrink-0">
            <Scale className="w-4 h-4" />
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <CardTitle className="text-sm sm:text-base">
                Inteligencia Fiscal & Régimen de Traspasos
              </CardTitle>
              <span className="text-[10.5px] font-mono font-bold px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border border-emerald-500/25">
                Hacienda Foral País Vasco (20%–25%)
              </span>
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5 truncate">
              Escudo fiscal diferido en fondos UCITS, simulador FIFO de reembolso vs traspaso y optimización anual EPSV
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 ml-auto">
          {expanded && (
            <div className="hidden sm:flex items-center h-8 rounded-lg border border-slate-200/90 dark:border-white/[0.08] bg-slate-100/90 dark:bg-[#202022] p-0.5">
              {(
                [
                  { id: 'shield', label: 'Escudo Fiscal' },
                  { id: 'simulator', label: 'Venta vs Traspaso' },
                  { id: 'epsv', label: 'Deducción EPSV' },
                ] as const
              ).map((t) => (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => setActiveTab(t.id)}
                  className={cn(
                    'h-7 px-2.5 text-xs font-semibold rounded-md transition-colors cursor-pointer',
                    activeTab === t.id
                      ? 'bg-white dark:bg-[#323235] text-slate-900 dark:text-white font-bold shadow-2xs'
                      : 'text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-slate-200'
                  )}
                >
                  {t.label}
                </button>
              ))}
            </div>
          )}

          <button
            type="button"
            onClick={() => setExpanded((v) => !v)}
            className="h-8 px-2.5 rounded-lg border border-slate-200 dark:border-white/[0.08] bg-slate-50 dark:bg-white/[0.03] text-xs font-semibold text-slate-600 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white inline-flex items-center gap-1 cursor-pointer transition-colors"
          >
            <span>{expanded ? 'Ocultar' : 'Abrir'}</span>
            <ChevronDown className={cn('w-3.5 h-3.5 transition-transform', expanded && 'rotate-180')} />
          </button>
        </div>
      </CardHeader>

      {expanded && (
        <div className="p-4 pt-2 border-t border-slate-100 dark:border-white/[0.05]">
          {/* Mobile Tab Switcher */}
          <div className="flex sm:hidden items-center gap-1 mb-3 p-1 rounded-xl bg-slate-100 dark:bg-[#202022]">
            {(
              [
                { id: 'shield', label: 'Escudo' },
                { id: 'simulator', label: 'Simulador' },
                { id: 'epsv', label: 'EPSV' },
              ] as const
            ).map((t) => (
              <button
                key={t.id}
                type="button"
                onClick={() => setActiveTab(t.id)}
                className={cn(
                  'flex-1 py-1.5 text-xs font-semibold rounded-lg transition-colors',
                  activeTab === t.id
                    ? 'bg-white dark:bg-[#323235] text-slate-900 dark:text-white font-bold shadow-2xs'
                    : 'text-slate-500 dark:text-slate-400'
                )}
              >
                {t.label}
              </button>
            ))}
          </div>

          {activeTab === 'shield' && (
            <div data-private className="space-y-3">
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5">
                <div className="p-3 rounded-xl bg-emerald-500/[0.05] dark:bg-emerald-500/[0.08] border border-emerald-500/25">
                  <span className="text-[10.5px] font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-300 block">
                    Peaje Fiscal Ahorrado (Traspasos)
                  </span>
                  <span className="text-xl font-extrabold font-mono text-emerald-600 dark:text-emerald-400 mt-0.5 block">
                    {fmt.currency(summary.deferredTaxSaved)}
                  </span>
                  <span className="text-[11px] text-slate-600 dark:text-slate-400">
                    Sobre {fmt.currency(summary.switchableGain)} de plusvalía en fondos
                  </span>
                </div>

                <div className="p-3 rounded-xl bg-blue-500/[0.05] dark:bg-blue-500/[0.08] border border-blue-500/20">
                  <span className="text-[10.5px] font-bold uppercase tracking-wider text-blue-700 dark:text-blue-300 block">
                    Patrimonio con Escudo Fiscal
                  </span>
                  <span className="text-xl font-extrabold font-mono text-slate-900 dark:text-white mt-0.5 block">
                    {summary.shieldedSharePct.toFixed(1)}%
                  </span>
                  <span className="text-[11px] text-slate-600 dark:text-slate-400">
                    Fondos traspasables + Previsión EPSV
                  </span>
                </div>

                <div className="p-3 rounded-xl bg-violet-500/[0.05] dark:bg-violet-500/[0.08] border border-violet-500/20">
                  <span className="text-[10.5px] font-bold uppercase tracking-wider text-violet-700 dark:text-violet-300 block">
                    Plusvalía Acumulada en EPSV
                  </span>
                  <span className="text-xl font-extrabold font-mono text-violet-600 dark:text-violet-400 mt-0.5 block">
                    +{fmt.currency(summary.epsvGain)}
                  </span>
                  <span className="text-[11px] text-slate-600 dark:text-slate-400">
                    Rescate en capital integrable al 60%
                  </span>
                </div>

                <div className="p-3 rounded-xl bg-amber-500/[0.05] dark:bg-amber-500/[0.08] border border-amber-500/20">
                  <span className="text-[10.5px] font-bold uppercase tracking-wider text-amber-700 dark:text-amber-300 block">
                    Cuota Latente Activos Directos
                  </span>
                  <span className="text-xl font-extrabold font-mono text-amber-600 dark:text-amber-400 mt-0.5 block">
                    {fmt.currency(summary.directLatentTax)}
                  </span>
                  <span className="text-[11px] text-slate-600 dark:text-slate-400">
                    Bono España + Cripto si vendieras hoy
                  </span>
                </div>
              </div>

              {/* Tax-Loss Harvesting detector */}
              {summary.harvestableLosses.length > 0 ? (
                <div className="p-3 rounded-xl bg-slate-50 dark:bg-white/[0.025] border border-slate-200/80 dark:border-white/[0.06] flex flex-col sm:flex-row sm:items-center justify-between gap-2.5">
                  <div className="flex items-start sm:items-center gap-2.5">
                    <AlertCircle className="w-4 h-4 text-amber-500 shrink-0 mt-0.5 sm:mt-0" />
                    <div className="text-xs text-slate-600 dark:text-slate-300">
                      <strong className="text-slate-900 dark:text-white">
                        Compensación de Minusvalías (Tax-Loss Harvesting):
                      </strong>{' '}
                      Tienes{' '}
                      {summary.harvestableLosses.map((h, i) => (
                        <button
                          key={h.pos.isin}
                          type="button"
                          onClick={() => onSelectPosition?.(h.pos)}
                          className="font-semibold text-blue-600 dark:text-blue-400 hover:underline cursor-pointer mx-0.5"
                        >
                          {formatAssetDisplayName(h.pos.name, true, h.pos.isin)} (-{fmt.currency(h.lossEur)})
                          {i < summary.harvestableLosses.length - 1 ? ',' : ''}
                        </button>
                      ))}{' '}
                      compensables durante 4 ejercicios fiscales (crédito fiscal mín.{' '}
                      <strong className="font-mono text-emerald-600 dark:text-emerald-400">
                        {fmt.currency(
                          summary.harvestableLosses.reduce((s, x) => s + x.creditEur, 0)
                        )}
                      </strong>
                      ).
                    </div>
                  </div>
                </div>
              ) : (
                <div className="p-2.5 px-3 rounded-xl bg-emerald-500/[0.04] border border-emerald-500/15 flex items-center gap-2 text-xs text-emerald-700 dark:text-emerald-300">
                  <CheckCircle2 className="w-4 h-4 shrink-0" />
                  <span>
                    Sin posiciones con minusvalías relevantes pendientes de aflorar para compensación fiscal.
                  </span>
                </div>
              )}
            </div>
          )}

          {activeTab === 'simulator' && selectedSimPos && simCalc && (
            <div data-private className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-center">
              <div className="lg:col-span-5 space-y-3">
                <div>
                  <label className="text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 block mb-1">
                    Posición a Simular
                  </label>
                  <select
                    value={selectedSimPos.isin}
                    onChange={(e) => setSimIsin(e.target.value)}
                    className="w-full h-9 px-3 rounded-xl bg-slate-50 dark:bg-[#252526] border border-slate-200 dark:border-white/10 text-xs font-semibold text-slate-800 dark:text-slate-100 focus:outline-none focus:border-blue-500"
                  >
                    {validPositions
                      .filter((p) => classifyPositionTaxRegime(p).regime !== 'cash')
                      .map((p) => (
                        <option key={p.isin} value={p.isin}>
                          {formatAssetDisplayName(p.name, false, p.isin)} ({fmt.currency(p.current_value)} · P&L{' '}
                          {p.unrealized_pnl >= 0 ? '+' : ''}
                          {fmt.currency(p.unrealized_pnl)})
                        </option>
                      ))}
                  </select>
                </div>

                <div>
                  <div className="flex items-center justify-between text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">
                    <span>Porcentaje de la Posición</span>
                    <span className="font-mono text-blue-600 dark:text-blue-400">{sellFractionPct}%</span>
                  </div>
                  <div className="grid grid-cols-4 gap-1.5">
                    {[25, 50, 75, 100].map((pct) => (
                      <button
                        key={pct}
                        type="button"
                        onClick={() => setSellFractionPct(pct)}
                        className={cn(
                          'py-1.5 rounded-lg text-xs font-mono font-bold border transition-colors cursor-pointer',
                          sellFractionPct === pct
                            ? 'bg-blue-600 text-white border-blue-600'
                            : 'bg-slate-50 dark:bg-white/[0.03] border-slate-200 dark:border-white/10 text-slate-600 dark:text-slate-300 hover:border-blue-400'
                        )}
                      >
                        {pct}%
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              <div className="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 gap-3">
                {/* Opción A: Traspaso */}
                <div
                  className={cn(
                    'p-3.5 rounded-xl border',
                    simCalc.regimeInfo.regime === 'traspasable'
                      ? 'bg-emerald-500/[0.06] border-emerald-500/30'
                      : 'bg-slate-50/70 dark:bg-white/[0.02] border-slate-200/70 dark:border-white/[0.06] opacity-75'
                  )}
                >
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="text-xs font-bold text-slate-900 dark:text-white flex items-center gap-1.5">
                      <ArrowLeftRight size={13} className="text-emerald-500" />
                      Opción Traspaso
                    </span>
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-700 dark:text-emerald-300">
                      {simCalc.regimeInfo.regime === 'traspasable' ? 'Disponible' : 'No traspasable'}
                    </span>
                  </div>
                  {simCalc.regimeInfo.regime === 'traspasable' ? (
                    <>
                      <div className="text-xl font-extrabold font-mono text-emerald-600 dark:text-emerald-400">
                        {fmt.currency(simCalc.grossSale)}
                      </div>
                      <div className="text-[11px] text-slate-600 dark:text-slate-300 mt-1">
                        Impuesto hoy: <strong className="font-mono">0,00 € (0%)</strong> · El 100% sigue capitalizando compuesto.
                      </div>
                    </>
                  ) : (
                    <div className="text-xs text-slate-500 dark:text-slate-400 mt-2 leading-relaxed">
                      {simCalc.regimeInfo.shortDesc}
                    </div>
                  )}
                </div>

                {/* Opción B: Venta / Reembolso a Liquidez */}
                <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-white/[0.03] border border-slate-200/90 dark:border-white/10">
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="text-xs font-bold text-slate-900 dark:text-white">
                      Reembolso a Cuenta (€)
                    </span>
                    <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-700 dark:text-amber-300">
                      Tipo ef. {simCalc.basqueTax.effectiveRatePct.toFixed(1)}%
                    </span>
                  </div>
                  <div className="text-xl font-extrabold font-mono text-slate-900 dark:text-white">
                    {fmt.currency(simCalc.basqueTax.netProceedsAfterTax)}
                  </div>
                  <div className="text-[11px] text-slate-600 dark:text-slate-300 mt-1">
                    {simCalc.proportionalGain >= 0 ? (
                      <>
                        Plusvalía {fmt.currency(simCalc.proportionalGain)} → IRPF Ahorro:{' '}
                        <strong className="font-mono text-rose-600 dark:text-rose-400">
                          -{fmt.currency(simCalc.basqueTax.taxAmount)}
                        </strong>
                      </>
                    ) : (
                      <>
                        Minusvalía {fmt.currency(simCalc.proportionalGain)} → Crédito compensable:{' '}
                        <strong className="font-mono text-emerald-600 dark:text-emerald-400">
                          +{fmt.currency(simCalc.basqueTax.lossCarryForwardCredit)}
                        </strong>
                      </>
                    )}
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'epsv' && (
            <div data-private className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-center">
              <div className="lg:col-span-7 space-y-2.5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <PiggyBank className="w-4 h-4 text-violet-500" />
                    <span className="text-xs sm:text-sm font-bold text-slate-900 dark:text-white">
                      Cupo Anual de Deducción EPSV País Vasco (5.000 €/año)
                    </span>
                  </div>
                  <span className="font-mono text-xs font-extrabold text-violet-600 dark:text-violet-400">
                    {fmt.currency(epsvAnnualDca)} / {fmt.currency(basqueEpsvCap)} (100%)
                  </span>
                </div>

                <div className="w-full h-2.5 rounded-full bg-slate-200/80 dark:bg-white/10 overflow-hidden">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-violet-500 to-fuchsia-500"
                    style={{ width: `${Math.min(100, (epsvAnnualDca / basqueEpsvCap) * 100)}%` }}
                  />
                </div>

                <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                  Tu DCA programado de <strong className="font-mono">416,66 €/mes</strong> (día 7 en Indexa EPSV) suma{' '}
                  <strong className="font-mono">4.999,92 €/año</strong>, clavando al céntimo el límite máximo anual deducible en Base Imponible General en las Haciendas Forales vascas sin excederte.
                </p>
              </div>

              <div className="lg:col-span-5 p-3.5 rounded-xl bg-violet-500/[0.06] border border-violet-500/25 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-bold uppercase tracking-wider text-violet-700 dark:text-violet-300">
                    Tu Tipo Marginal IRPF:
                  </span>
                  <div className="flex items-center gap-1">
                    {[32, 37, 42, 45].map((r) => (
                      <button
                        key={r}
                        type="button"
                        onClick={() => setMarginalIrpfRate(r)}
                        className={cn(
                          'px-2 py-0.5 rounded text-[11px] font-mono font-bold cursor-pointer transition-colors',
                          marginalIrpfRate === r
                            ? 'bg-violet-600 text-white'
                            : 'bg-white/70 dark:bg-white/10 text-slate-600 dark:text-slate-300'
                        )}
                      >
                        {r}%
                      </button>
                    ))}
                  </div>
                </div>

                <div className="flex items-baseline justify-between pt-1 border-t border-violet-500/15">
                  <span className="text-xs font-semibold text-slate-700 dark:text-slate-200 flex items-center gap-1">
                    <Sparkles size={12} className="text-violet-500" />
                    Ahorro / Devolución IRPF anual:
                  </span>
                  <span className="text-xl font-extrabold font-mono text-emerald-600 dark:text-emerald-400">
                    +{fmt.currency(epsvTaxRefund)}
                  </span>
                </div>
                <div className="text-[10.5px] text-slate-500 dark:text-slate-400">
                  Coste neto real de tus 4.999,92 € invertidos: <strong className="font-mono">{fmt.currency(epsvAnnualDca - epsvTaxRefund)}</strong>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </Card>
  )
}
