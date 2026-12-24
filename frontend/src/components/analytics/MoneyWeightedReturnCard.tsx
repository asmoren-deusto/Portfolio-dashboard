import React, { useMemo } from 'react'
import { Scale, Clock, Target } from 'lucide-react'
import { Card, CardHeader, CardTitle } from '@/components/ui/Card'
import { cn, fmt } from '@/lib/utils'
import { useTransactions, usePositions, useAnalytics } from '@/api/queries'

interface CashFlow {
  date: Date
  amount: number // negative = investor outflow (buy), positive = inflow (sell / terminal value)
}

/** Annualised XIRR (money-weighted IRR) via Newton-Raphson with bisection fallback. */
export function computeXirr(flows: CashFlow[]): number | null {
  if (flows.length < 2) return null
  const hasNeg = flows.some((f) => f.amount < 0)
  const hasPos = flows.some((f) => f.amount > 0)
  if (!hasNeg || !hasPos) return null

  const t0 = Math.min(...flows.map((f) => f.date.getTime()))
  const yrs = flows.map((f) => (f.date.getTime() - t0) / (1000 * 3600 * 24 * 365))

  const npv = (r: number) => flows.reduce((s, f, i) => s + f.amount / Math.pow(1 + r, yrs[i]), 0)
  const dnpv = (r: number) =>
    flows.reduce((s, f, i) => s - (yrs[i] * f.amount) / Math.pow(1 + r, yrs[i] + 1), 0)

  let r = 0.1
  for (let i = 0; i < 60; i++) {
    const f = npv(r)
    const d = dnpv(r)
    if (Math.abs(f) < 1e-6) return r
    if (!isFinite(d) || Math.abs(d) < 1e-12) break
    const next = r - f / d
    if (!isFinite(next) || next <= -0.999) break
    if (Math.abs(next - r) < 1e-9) return next
    r = next
  }

  // Bisection fallback
  let lo = -0.95
  let hi = 10
  let fLo = npv(lo)
  const fHi = npv(hi)
  if (fLo * fHi > 0) return null
  for (let i = 0; i < 200; i++) {
    const mid = (lo + hi) / 2
    const fm = npv(mid)
    if (Math.abs(fm) < 1e-6) return mid
    if (fLo * fm < 0) {
      hi = mid
    } else {
      lo = mid
      fLo = fm
    }
  }
  return (lo + hi) / 2
}

export const MoneyWeightedReturnCard: React.FC = () => {
  const { data: transactions = [], isFetching: txFetching } = useTransactions()
  const { data: positions = [] } = usePositions()
  const { data: analytics } = useAnalytics()

  const result = useMemo(() => {
    const valid = positions.filter(
      (p) => p.isin !== 'TR_TRANSFER' && !p.isin.startsWith('TR_') && p.name !== 'Cartera Trade Republic'
    )
    const terminalValue = valid.reduce((s, p) => s + (p.current_value || 0), 0)
    if (terminalValue <= 0 || transactions.length === 0) return null

    const flows: CashFlow[] = []
    let totalIn = 0
    let totalOut = 0
    let firstDate: Date | null = null

    for (const t of transactions) {
      if (!t.date || !t.amount) continue
      if (t.isin === 'TR_TRANSFER' || t.isin?.startsWith('TR_')) continue
      const d = new Date(`${t.date.slice(0, 10)}T12:00:00`)
      if (isNaN(d.getTime())) continue
      const fees = t.fees || 0
      if (t.type === 'buy') {
        flows.push({ date: d, amount: -(Math.abs(t.amount) + 0) })
        totalIn += Math.abs(t.amount)
        if (fees) totalIn += 0
      } else if (t.type === 'sell') {
        flows.push({ date: d, amount: Math.abs(t.amount) })
        totalOut += Math.abs(t.amount)
      } else if (t.type === 'dividend') {
        flows.push({ date: d, amount: Math.abs(t.amount) })
        totalOut += Math.abs(t.amount)
      } else {
        continue
      }
      if (!firstDate || d < firstDate) firstDate = d
    }

    if (flows.length === 0 || !firstDate) return null

    flows.push({ date: new Date(), amount: terminalValue })
    const xirr = computeXirr(flows)
    const days = Math.max(1, Math.round((Date.now() - firstDate.getTime()) / (1000 * 3600 * 24)))
    const netContributed = totalIn - totalOut
    const absGain = terminalValue - netContributed
    const simpleReturnPct = netContributed > 0 ? (absGain / netContributed) * 100 : 0

    return {
      xirrPct: xirr !== null ? xirr * 100 : null,
      days,
      totalIn,
      totalOut,
      netContributed,
      terminalValue,
      absGain,
      simpleReturnPct,
      firstDate,
    }
  }, [transactions, positions])

  if (!result) return null

  const twr = analytics?.twr
  const cagr = analytics?.cagr
  // TWR annualised for apples-to-apples comparison against XIRR (use CAGR when provided)
  const twrAnnual = typeof cagr === 'number' ? cagr : typeof twr === 'number' ? twr : null
  const timingGap = result.xirrPct !== null && twrAnnual !== null ? result.xirrPct - twrAnnual : null

  return (
    <Card loading={txFetching}>
      <CardHeader className="flex-wrap gap-2">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-xl bg-indigo-500/10 text-indigo-600 dark:text-indigo-400 border border-indigo-500/20 shrink-0">
            <Scale className="w-4 h-4" />
          </div>
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <CardTitle className="text-sm sm:text-base">Rentabilidad Real de tu Dinero (MWR / XIRR)</CardTitle>
              <span className="text-[10.5px] font-mono font-bold px-2 py-0.5 rounded-full bg-indigo-500/10 text-indigo-700 dark:text-indigo-300 border border-indigo-500/25">
                Money-Weighted
              </span>
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Mide el efecto de tus aportaciones y su timing frente a la rentabilidad pura de los activos (TWR)
            </p>
          </div>
        </div>
      </CardHeader>

      <div data-private className="p-4 pt-1 grid grid-cols-2 lg:grid-cols-5 gap-2.5">
        <div className="p-3 rounded-xl bg-indigo-500/[0.05] dark:bg-indigo-500/[0.08] border border-indigo-500/25">
          <span className="text-[10.5px] font-bold uppercase tracking-wider text-indigo-700 dark:text-indigo-300 block">
            XIRR Anualizada (MWR)
          </span>
          <span
            className={cn(
              'text-xl font-extrabold font-mono mt-0.5 block',
              (result.xirrPct ?? 0) >= 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-rose-600 dark:text-rose-400'
            )}
          >
            {result.xirrPct !== null ? fmt.pct(result.xirrPct) : '—'}
          </span>
          <span className="text-[11px] text-slate-500 dark:text-slate-400">Pondera cuándo aportaste</span>
        </div>

        <div className="p-3 rounded-xl bg-slate-50 dark:bg-white/[0.03] border border-slate-200/80 dark:border-white/[0.06]">
          <span className="text-[10.5px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 block">
            TWR / CAGR de los activos
          </span>
          <span className="text-xl font-extrabold font-mono text-slate-900 dark:text-white mt-0.5 block">
            {twrAnnual !== null ? fmt.pct(twrAnnual) : '—'}
          </span>
          <span className="text-[11px] text-slate-500 dark:text-slate-400">Elimina el efecto de flujos</span>
        </div>

        <div
          className={cn(
            'p-3 rounded-xl border',
            timingGap === null
              ? 'bg-slate-50 dark:bg-white/[0.03] border-slate-200/80 dark:border-white/[0.06]'
              : timingGap >= 0
                ? 'bg-emerald-500/[0.05] border-emerald-500/25'
                : 'bg-amber-500/[0.05] border-amber-500/25'
          )}
        >
          <span className="text-[10.5px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-300 block flex items-center gap-1">
            <Clock size={11} /> Efecto Timing
          </span>
          <span
            className={cn(
              'text-xl font-extrabold font-mono mt-0.5 block',
              timingGap === null
                ? 'text-slate-500'
                : timingGap >= 0
                  ? 'text-emerald-600 dark:text-emerald-400'
                  : 'text-amber-600 dark:text-amber-400'
            )}
          >
            {timingGap !== null ? `${timingGap >= 0 ? '+' : ''}${timingGap.toFixed(2)} pp` : '—'}
          </span>
          <span className="text-[11px] text-slate-500 dark:text-slate-400">
            {timingGap === null
              ? 'Datos insuficientes'
              : timingGap >= 0
                ? 'Tus aportes aciertan el momento'
                : 'Aportas más justo antes de caídas'}
          </span>
        </div>

        <div className="p-3 rounded-xl bg-slate-50 dark:bg-white/[0.03] border border-slate-200/80 dark:border-white/[0.06]">
          <span className="text-[10.5px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 block">
            Capital Neto Aportado
          </span>
          <span className="text-xl font-extrabold font-mono text-slate-900 dark:text-white mt-0.5 block">
            {fmt.currency(result.netContributed)}
          </span>
          <span className="text-[11px] text-slate-500 dark:text-slate-400">
            Desde {result.firstDate.toLocaleDateString('es-ES', { month: 'short', year: 'numeric' })} ({result.days} días)
          </span>
        </div>

        <div className="p-3 rounded-xl bg-slate-50 dark:bg-white/[0.03] border border-slate-200/80 dark:border-white/[0.06]">
          <span className="text-[10.5px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 block flex items-center gap-1">
            <Target size={11} /> Ganancia Real
          </span>
          <span
            className={cn(
              'text-xl font-extrabold font-mono mt-0.5 block',
              result.absGain >= 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-rose-600 dark:text-rose-400'
            )}
          >
            {result.absGain >= 0 ? '+' : ''}
            {fmt.currency(result.absGain)}
          </span>
          <span className="text-[11px] text-slate-500 dark:text-slate-400">
            {fmt.pct(result.simpleReturnPct)} sobre lo aportado
          </span>
        </div>
      </div>
    </Card>
  )
}
