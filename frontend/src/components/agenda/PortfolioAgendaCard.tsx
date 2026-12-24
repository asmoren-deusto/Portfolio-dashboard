import React, { useState, useMemo, useEffect } from 'react'
import {
  Calendar as CalendarIcon,
  ChevronDown,
  ChevronUp,
  Clock,
  Landmark,
  Wallet,
  Coins,
  AlertCircle,
  Plus,
  Trash2,
  CheckCircle2,
  TrendingUp,
  ShieldAlert,
  ArrowRight,
  Filter,
  Sparkles,
} from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import { Card, CardHeader, CardTitle } from '@/components/ui/Card'
import { cn, fmt } from '@/lib/utils'

export type EventCategory = 'all' | 'portfolio' | 'macro' | 'dividends'

export interface AgendaEvent {
  id: string
  title: string
  date: string // YYYY-MM-DD
  time?: string // HH:mm or 'Todo el día'
  category: 'portfolio' | 'macro' | 'dividends'
  impact: 'high' | 'medium' | 'portfolio'
  impactLabel: string
  description: string
  assetTag?: string
  assetIsin?: string
  badgeColor?: string
  isCustom?: boolean
}

// Eventos oficiales de bancos centrales 2027 (Fed / BCE)
const BASE_EVENTS: AgendaEvent[] = [
  // ── Reserva Federal (FOMC) 2027 — fechas oficiales tentativas ──
  {
    id: 'fed-rate-jan-27',
    date: '2027-01-27',
    time: '20:00 CET',
    title: 'Reserva Federal · Decisión de Tipos de Interés (FOMC)',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Alto Impacto',
    description: 'Primera reunión del año de la Fed y rueda de prensa de su presidente. Impacto directo en S&P 500, DNB Tech y EUR/USD.',
    assetTag: 'S&P 500 / DNB Tech',
    assetIsin: 'IE0032126645',
  },
  {
    id: 'fed-rate-mar-27',
    date: '2027-03-17',
    time: '19:00 CET',
    title: 'Reserva Federal · Decisión de Tipos y Dot Plot (FOMC)',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Alto Impacto',
    description: 'Decisión de tipos con actualización trimestral de proyecciones económicas (SEP / Dot Plot).',
    assetTag: 'S&P 500 / Oro / Dólar',
    assetIsin: 'IE0032126645',
  },
  {
    id: 'fed-rate-apr-27',
    date: '2027-04-28',
    time: '20:00 CEST',
    title: 'Reserva Federal · Decisión de Tipos de Interés (FOMC)',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Alto Impacto',
    description: 'Reunión ordinaria del FOMC sobre política monetaria estadounidense.',
    assetTag: 'Renta Variable USA',
    assetIsin: 'IE0032126645',
  },
  {
    id: 'fed-rate-jun-27',
    date: '2027-06-09',
    time: '20:00 CEST',
    title: 'Reserva Federal · Decisión de Tipos y Dot Plot (FOMC)',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Alto Impacto',
    description: 'Actualización de proyecciones macroeconómicas de mitad de año y conferencia de prensa.',
    assetTag: 'S&P 500 / DNB Tech',
    assetIsin: 'IE0032126645',
  },
  {
    id: 'fed-rate-jul-27',
    date: '2027-07-28',
    time: '20:00 CEST',
    title: 'Reserva Federal · Decisión de Tipos de Interés (FOMC)',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Alto Impacto',
    description: 'Decisión estival de tipos de interés de la Reserva Federal.',
    assetTag: 'Renta Variable USA',
  },
  {
    id: 'fed-rate-sep-27',
    date: '2027-09-15',
    time: '20:00 CEST',
    title: 'Reserva Federal · Decisión de Tipos y Dot Plot (FOMC)',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Alto Impacto',
    description: 'Proyecciones económicas actualizadas y hoja de ruta de tipos para el cierre de 2027.',
    assetTag: 'S&P 500 / Dólar',
  },
  {
    id: 'fed-rate-nov-27',
    date: '2027-11-17',
    time: '20:00 CET',
    title: 'Reserva Federal · Decisión de Tipos y Dot Plot (FOMC)',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Alto Impacto',
    description: 'Última reunión con proyecciones económicas (Dot Plot) de 2027.',
    assetTag: 'S&P 500 / Oro / Dólar',
  },
  // ── Banco Central Europeo (BCE) 2027 — fechas oficiales ──
  {
    id: 'ecb-rate-feb-27',
    date: '2027-02-04',
    time: '14:15 CET',
    title: 'BCE · Decisión de Tipos de Interés y Rueda de Prensa',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Alto Impacto',
    description: 'Primera decisión del año del Consejo de Gobierno del BCE sobre tipos de facilidad de depósito.',
    assetTag: 'Euro 50 / Bonos España',
    assetIsin: 'ES0000012411',
  },
  {
    id: 'ecb-rate-mar-27',
    date: '2027-03-18',
    time: '14:15 CET',
    title: 'BCE · Decisión de Tipos y Proyecciones Macro',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Alto Impacto',
    description: 'Actualización trimestral de previsiones de inflación y PIB de la eurozona.',
    assetTag: 'Euro 50 / Storm Bond',
    assetIsin: 'LU0840158819',
  },
  {
    id: 'ecb-rate-apr-27',
    date: '2027-04-29',
    time: '14:15 CEST',
    title: 'BCE · Decisión de Tipos de Interés y Rueda de Prensa',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Alto Impacto',
    description: 'Decisión de política monetaria del BCE con impacto en la curva de bonos soberanos y corporativos EUR.',
    assetTag: 'Bonos España / Renta Fija',
    assetIsin: 'ES0000012411',
  },
  {
    id: 'ecb-rate-jun-27',
    date: '2027-06-10',
    time: '14:15 CEST',
    title: 'BCE · Decisión de Tipos y Proyecciones Macro',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Alto Impacto',
    description: 'Nuevas proyecciones de inflación y crecimiento de la eurozona para 2027–2028.',
    assetTag: 'Euro 50 / Bonos España',
  },
  {
    id: 'ecb-rate-jul-27',
    date: '2027-07-22',
    time: '14:15 CEST',
    title: 'BCE · Decisión de Tipos de Interés y Rueda de Prensa',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Alto Impacto',
    description: 'Evaluación estival del BCE sobre la transmisión monetaria en la zona euro.',
    assetTag: 'Renta Fija EUR',
  },
  {
    id: 'ecb-rate-sep-27',
    date: '2027-09-09',
    time: '14:15 CEST',
    title: 'BCE · Decisión de Tipos y Proyecciones Macro',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Alto Impacto',
    description: 'Revisión trimestral de proyecciones macroeconómicas del BCE.',
    assetTag: 'Euro 50 / Renta Fija EUR',
  },
  {
    id: 'ecb-rate-oct-27',
    date: '2027-10-28',
    time: '14:15 CEST',
    title: 'BCE · Decisión de Tipos de Interés y Rueda de Prensa',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Alto Impacto',
    description: 'Anuncio de tipos del BCE de otoño y conferencia de prensa.',
    assetTag: 'Bonos España / Storm Bond',
  },
  {
    id: 'ecb-rate-dec-27',
    date: '2027-12-16',
    time: '14:15 CET',
    title: 'BCE · Decisión de Tipos y Proyecciones Macro',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Alto Impacto',
    description: 'Última reunión del año del BCE con previsiones actualizadas.',
    assetTag: 'Euro 50 / Bonos España',
  },
]

// Fechas de resultados trimestrales (Q4 2026 / FY2026) de empresas clave presentes en los fondos en cartera
const EARNINGS_EVENTS: AgendaEvent[] = [
  {
    id: 'earn-tsm-27q1',
    date: '2027-01-14',
    time: 'Antes apertura',
    title: 'Resultados TSMC (TSM) · Q4 2026',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Resultados',
    description: 'Referencia global de semiconductores e IA. Peso clave en Mercados Emergentes y DNB Technology.',
    assetTag: 'Emergentes / DNB Tech',
    assetIsin: 'IE000QAZP7L2',
  },
  {
    id: 'earn-lvmh-27q1',
    date: '2027-01-26',
    time: 'Tras cierre EU',
    title: 'Resultados LVMH (MC.PA) · FY 2026',
    category: 'macro',
    impact: 'medium',
    impactLabel: 'Resultados',
    description: 'Gigante del lujo europeo y termómetro del consumo global y asiático. Mayor peso del Euro Stoxx 50.',
    assetTag: 'Euro 50 Index',
    assetIsin: 'LU0261952682',
  },
  {
    id: 'earn-asml-27q1',
    date: '2027-01-27',
    time: '07:00 CET',
    title: 'Resultados ASML (ASML.AS) · Q4 2026',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Resultados',
    description: 'Líder europeo de litografía EUV. Impacto directo en Euro 50 y DNB Fund Technology.',
    assetTag: 'Euro 50 / DNB Tech',
    assetIsin: 'LU0261952682',
  },
  {
    id: 'earn-msft-27q1',
    date: '2027-01-27',
    time: 'Tras cierre US',
    title: 'Resultados Microsoft (MSFT) · Q2 FY27',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Resultados',
    description: 'Una de las mayores posiciones de Vanguard S&P 500, Indexa EPSV y DNB Tech (cloud Azure e IA).',
    assetTag: 'S&P 500 / DNB Tech',
    assetIsin: 'IE0032126645',
  },
  {
    id: 'earn-meta-27q1',
    date: '2027-01-27',
    time: 'Tras cierre US',
    title: 'Resultados Meta Platforms (META) · Q4 2026',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Resultados',
    description: 'Publicidad digital y gasto en infraestructura de IA. Peso relevante en S&P 500 y DNB Tech.',
    assetTag: 'S&P 500 / DNB Tech',
    assetIsin: 'IE0032126645',
  },
  {
    id: 'earn-tsla-27q1',
    date: '2027-01-27',
    time: 'Tras cierre US',
    title: 'Resultados Tesla (TSLA) · Q4 2026',
    category: 'macro',
    impact: 'medium',
    impactLabel: 'Resultados',
    description: 'Entregas, márgenes automotrices y avances en conducción autónoma/energía.',
    assetTag: 'S&P 500',
    assetIsin: 'IE0032126645',
  },
  {
    id: 'earn-sap-27q1',
    date: '2027-01-28',
    time: '07:00 CET',
    title: 'Resultados SAP (SAP.DE) · Q4 2026',
    category: 'macro',
    impact: 'medium',
    impactLabel: 'Resultados',
    description: 'Principal tecnológica europea y pilar del Euro Stoxx 50.',
    assetTag: 'Euro 50 / DNB Tech',
    assetIsin: 'LU0261952682',
  },
  {
    id: 'earn-aapl-27q1',
    date: '2027-01-28',
    time: 'Tras cierre US',
    title: 'Resultados Apple (AAPL) · Q1 FY27',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Resultados',
    description: 'Mayor temporada de ventas (campaña navideña). Impacto máximo en Vanguard S&P 500 y DNB Tech.',
    assetTag: 'S&P 500 / DNB Tech',
    assetIsin: 'IE0032126645',
  },
  {
    id: 'earn-googl-27q1',
    date: '2027-02-03',
    time: 'Tras cierre US',
    title: 'Resultados Alphabet (GOOGL) · Q4 2026',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Resultados',
    description: 'Buscador, YouTube y Google Cloud. Posición clave en S&P 500 y DNB Fund Technology.',
    assetTag: 'S&P 500 / DNB Tech',
    assetIsin: 'IE0032126645',
  },
  {
    id: 'earn-amzn-27q1',
    date: '2027-02-04',
    time: 'Tras cierre US',
    title: 'Resultados Amazon (AMZN) · Q4 2026',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Resultados',
    description: 'Crecimiento de AWS y resultados de campaña navideña en comercio electrónico.',
    assetTag: 'S&P 500 / Indexa EPSV',
    assetIsin: 'IE0032126645',
  },
  {
    id: 'earn-toyota-27q1',
    date: '2027-02-04',
    time: 'Sesión Asia',
    title: 'Resultados Toyota Motor (7203.T) · Q3 FY27',
    category: 'macro',
    impact: 'medium',
    impactLabel: 'Resultados',
    description: 'Mayor componente del índice japonés MSCI Japan.',
    assetTag: 'MSCI Japan Index',
    assetIsin: 'IE00BYX5NH74',
  },
  {
    id: 'earn-nvda-27q1',
    date: '2027-02-24',
    time: 'Tras cierre US',
    title: 'Resultados NVIDIA (NVDA) · Q4 FY27',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Resultados',
    description: 'El evento de resultados más seguido del mercado global (IA y centros de datos). Alto impacto en S&P 500 y DNB Tech.',
    assetTag: 'S&P 500 / DNB Tech',
    assetIsin: 'LU0302296495',
  },
  {
    id: 'earn-avgo-27q1',
    date: '2027-03-03',
    time: 'Tras cierre US',
    title: 'Resultados Broadcom (AVGO) · Q1 FY27',
    category: 'macro',
    impact: 'high',
    impactLabel: 'Resultados',
    description: 'Referente en chips personalizados de IA y software empresarial. Impacto en S&P 500 y DNB Tech.',
    assetTag: 'S&P 500 / DNB Tech',
    assetIsin: 'LU0302296495',
  },
]

const MONTH_NAMES_ES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']

function toYmd(d: Date): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

function getNextBusinessDay(d: Date): Date {
  const res = new Date(d.getFullYear(), d.getMonth(), d.getDate())
  while (res.getDay() === 0 || res.getDay() === 6) {
    res.setDate(res.getDate() + 1)
  }
  return res
}

function getLastBusinessDay(year: number, monthIdx: number): Date {
  const res = new Date(year, monthIdx + 1, 0)
  while (res.getDay() === 0 || res.getDay() === 6) {
    res.setDate(res.getDate() - 1)
  }
  return res
}

function getNthWeekday(year: number, monthIdx: number, weekday: number, n: number): Date {
  const first = new Date(year, monthIdx, 1)
  const offset = (weekday - first.getDay() + 7) % 7
  return new Date(year, monthIdx, 1 + offset + (n - 1) * 7)
}

/**
 * Genera eventos periódicos automáticos (DCA mensual, cierres mensuales, revisiones trimestrales,
 * NFP/CPI/Eurostat mensuales, límite fiscal anual EPSV y cupón anual Bono España) para que la
 * agenda nunca quede vacía al avanzar el calendario.
 */
function generateRecurringEvents(monthsAhead = 8): AgendaEvent[] {
  const events: AgendaEvent[] = []
  const now = new Date()
  const startYear = now.getFullYear()
  const startMonth = now.getMonth()

  for (let i = 0; i <= monthsAhead; i++) {
    const dt = new Date(startYear, startMonth + i, 1)
    const y = dt.getFullYear()
    const m = dt.getMonth()
    const mName = MONTH_NAMES_ES[m]
    const ym = `${y}-${String(m + 1).padStart(2, '0')}`

    // 1. Aportación mensual DCA Indexa EPSV (día 7 o siguiente hábil)
    const dcaDate = getNextBusinessDay(new Date(y, m, 7))
    events.push({
      id: `rec-dca-indexa-${ym}`,
      date: toYmd(dcaDate),
      time: '08:30 CET',
      title: `Aportación DCA · Indexa EPSV (${mName})`,
      category: 'portfolio',
      impact: 'portfolio',
      impactLabel: 'Periódico Mensual',
      description: `Ejecución automática de la aportación mensual programada de 416,66 € en Indexa Más Rentabilidad Acciones EPSV (tope foral 5.000 €/año).`,
      assetTag: 'Indexa EPSV (0192#0011)',
      assetIsin: '0192#0011',
    })

    // 2. EE. UU. · Informe de Empleo NFP (primer viernes de cada mes)
    const nfpDate = getNthWeekday(y, m, 5, 1)
    events.push({
      id: `rec-nfp-${ym}`,
      date: toYmd(nfpDate),
      time: '14:30 CET',
      title: `EE. UU. · Informe de Empleo (NFP) de ${mName}`,
      category: 'macro',
      impact: 'high',
      impactLabel: 'Alto Impacto',
      description: 'Dato mensual de creación de empleo no agrícola y paro en EE. UU. Guía clave para la Fed y el EUR/USD.',
      assetTag: 'S&P 500 / EUR-USD',
    })

    // 3. EE. UU. · Inflación IPC (CPI) (segundo miércoles de cada mes)
    const cpiDate = getNthWeekday(y, m, 3, 2)
    events.push({
      id: `rec-cpi-us-${ym}`,
      date: toYmd(cpiDate),
      time: '14:30 CET',
      title: `EE. UU. · Inflación IPC (Core CPI) — ${mName}`,
      category: 'macro',
      impact: 'high',
      impactLabel: 'Alto Impacto',
      description: 'Lectura mensual de inflación subyacente y general en EE. UU. Impacto directo en Vanguard S&P 500, DNB Tech y bonos.',
      assetTag: 'S&P 500 / DNB Tech',
    })

    // 4. Eurozona · IPC Preliminar Eurostat (último día hábil)
    const lastBiz = getLastBusinessDay(y, m)
    events.push({
      id: `rec-cpi-eu-${ym}`,
      date: toYmd(lastBiz),
      time: '11:00 CET',
      title: `Eurozona · IPC Preliminar Eurostat (${mName})`,
      category: 'macro',
      impact: 'medium',
      impactLabel: 'Impacto Medio',
      description: 'Estimación rápida mensual de inflación en la zona euro publicada por Eurostat.',
      assetTag: 'Euro 50 / Bonos EUR',
    })

    // 5. Cierre contable y valoración mensual de fondos (último día hábil)
    events.push({
      id: `rec-close-${ym}`,
      date: toYmd(lastBiz),
      time: '20:00 CET',
      title: `Cierre Mensual de Cartera y VLs (${mName})`,
      category: 'portfolio',
      impact: 'portfolio',
      impactLabel: 'Periódico Mensual',
      description: 'Foto contable de fin de mes con últimos valores liquidativos confirmados para todos los fondos y métricas TWR/TIR.',
      assetTag: 'Toda la Cartera',
    })

    // 6. Revisión y rebalanceo trimestral (marzo, junio, septiembre, diciembre)
    if (m === 2 || m === 5 || m === 8 || m === 11) {
      const qNum = m / 3 + 0.333
      const qLabel = `T${Math.round(qNum)}`
      events.push({
        id: `rec-rebal-${ym}`,
        date: toYmd(lastBiz),
        time: 'Todo el día',
        title: `Revisión y Rebalanceo Trimestral (${qLabel} ${y})`,
        category: 'portfolio',
        impact: 'portfolio',
        impactLabel: 'Periódico Trimestral',
        description: 'Ventana recomendada para revisar pesos geográficos, comisiones y decidir traspasos sin caer en exceso de rotación.',
        assetTag: 'Diversificación / Cartera',
      })
    }

    // 7. Límite fiscal anual IRPF País Vasco (diciembre)
    if (m === 11) {
      events.push({
        id: `rec-fiscal-epsv-${y}`,
        date: `${y}-12-31`,
        time: '23:59 CET',
        title: `Límite Fiscal Anual IRPF · EPSV ${y} (País Vasco)`,
        category: 'portfolio',
        impact: 'portfolio',
        impactLabel: 'Plazo Fiscal Anual',
        description: `Último día para computar aportaciones deducibles en la renta foral de ${y} (máximo anual 5.000 € en EPSV).`,
        assetTag: 'Fiscalidad / EPSV',
        assetIsin: '0192#0011',
      })
    }

    // 8. Cobro cupón anual 5,75% Bono España 2032 (30 de julio)
    if (m === 6) {
      events.push({
        id: `rec-coupon-es32-${y}`,
        date: `${y}-07-30`,
        time: '09:00 CET',
        title: 'Cobro Cupón Anual 5,75% · Bono España Jul 32',
        category: 'dividends',
        impact: 'portfolio',
        impactLabel: 'Cupón Anual',
        description: 'Abono anual del cupón del 5,75% sobre 3.546,79 € nominales (~203,94 € brutos en efectivo en Trade Republic).',
        assetTag: 'Bonos Gobierno (ES0000012411)',
        assetIsin: 'ES0000012411',
      })
    }
  }

  return events
}

function getDaysRemaining(targetDateStr: string): { days: number; label: string; isPast: boolean } {
  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  
  const [y, m, d] = targetDateStr.split('-').map(Number)
  const target = new Date(y, m - 1, d)

  const diffMs = target.getTime() - today.getTime()
  const days = Math.round(diffMs / (1000 * 60 * 60 * 24))

  if (days < 0) return { days, label: `Hace ${Math.abs(days)}d`, isPast: true }
  if (days === 0) return { days, label: 'HOY', isPast: false }
  if (days === 1) return { days, label: 'Mañana', isPast: false }
  if (days <= 6) return { days, label: `En ${days}d`, isPast: false }
  if (days <= 28) {
    const weeks = Math.round(days / 7)
    return { days, label: weeks === 1 ? 'En 1 sem' : `En ${weeks} sem`, isPast: false }
  }
  const months = Math.max(1, Math.round(days / 30.4))
  return { days, label: months === 1 ? 'En 1 mes' : `En ${months} meses`, isPast: false }
}

interface ParsedEventDate {
  day: number
  weekday: string
  month: string
  year: number
  isDifferentYear: boolean
  formattedFull: string
}

const SPANISH_MONTHS = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SEP', 'OCT', 'NOV', 'DIC']
const SPANISH_WEEKDAYS = ['DOM', 'LUN', 'MAR', 'MIÉ', 'JUE', 'VIE', 'SÁB']

function parseEventDate(dateStr: string): ParsedEventDate {
  const [y, m, d] = dateStr.split('-').map(Number)
  const date = new Date(y, m - 1, d)
  const now = new Date()
  const isDifferentYear = y !== now.getFullYear()

  const weekday = SPANISH_WEEKDAYS[date.getDay()] ?? 'DÍA'
  const month = SPANISH_MONTHS[m - 1] ?? 'MES'

  const formattedFull = `${weekday.toLowerCase()}, ${d} ${month.toLowerCase()}${isDifferentYear ? ` ${y}` : ''}`

  return { day: d, weekday, month, year: y, isDifferentYear, formattedFull }
}

export const PortfolioAgendaCard: React.FC<{
  className?: string
  defaultCollapsed?: boolean
}> = ({ className, defaultCollapsed = false }) => {
  const [isCollapsed, setIsCollapsed] = useState<boolean>(() => {
    try {
      const saved = localStorage.getItem('portfolio_agenda_collapsed')
      return saved !== null ? JSON.parse(saved) : defaultCollapsed
    } catch {
      return defaultCollapsed
    }
  })

  const [activeCategory, setActiveCategory] = useState<EventCategory>('all')
  const [showAddModal, setShowAddModal] = useState(false)
  const [customEvents, setCustomEvents] = useState<AgendaEvent[]>(() => {
    try {
      const raw = localStorage.getItem('portfolio_custom_agenda_events')
      return raw ? JSON.parse(raw) : []
    } catch {
      return []
    }
  })

  // New Event Form State
  const [newTitle, setNewTitle] = useState('')
  const [newDate, setNewDate] = useState('')
  const [newTime, setNewTime] = useState('09:00 CET')
  const [newCategory, setNewCategory] = useState<'portfolio' | 'macro' | 'dividends'>('portfolio')
  const [newDescription, setNewDescription] = useState('')
  const [newAssetTag, setNewAssetTag] = useState('')

  const toggleCollapse = () => {
    setIsCollapsed((prev) => {
      const next = !prev
      try {
        localStorage.setItem('portfolio_agenda_collapsed', JSON.stringify(next))
      } catch {}
      return next
    })
  }

  const handleAddCustomEvent = (e: React.FormEvent) => {
    e.preventDefault()
    if (!newTitle.trim() || !newDate) return

    const event: AgendaEvent = {
      id: `custom-${Date.now()}`,
      title: newTitle.trim(),
      date: newDate,
      time: newTime.trim() || 'Todo el día',
      category: newCategory,
      impact: newCategory === 'portfolio' ? 'portfolio' : 'medium',
      impactLabel: newCategory === 'portfolio' ? 'Mi Cartera' : 'Personal',
      description: newDescription.trim() || 'Recordatorio personalizado de cartera.',
      assetTag: newAssetTag.trim() || 'Cartera Personal',
      isCustom: true,
    }

    const updated = [...customEvents, event]
    setCustomEvents(updated)
    try {
      localStorage.setItem('portfolio_custom_agenda_events', JSON.stringify(updated))
    } catch {}

    setNewTitle('')
    setNewDate('')
    setNewDescription('')
    setNewAssetTag('')
    setShowAddModal(false)
  }

  const handleDeleteCustomEvent = (id: string) => {
    const updated = customEvents.filter((ev) => ev.id !== id)
    setCustomEvents(updated)
    try {
      localStorage.setItem('portfolio_custom_agenda_events', JSON.stringify(updated))
    } catch {}
  }

  // Combine official calendar + dynamic recurring events + custom reminders chronologically
  const allEvents = useMemo(() => {
    const recurring = generateRecurringEvents(8)
    const combined = [...BASE_EVENTS, ...EARNINGS_EVENTS, ...recurring, ...customEvents]
    return combined.sort((a, b) => a.date.localeCompare(b.date))
  }, [customEvents])

  // Filter out expired events past 7 days ago to keep view fresh
  const activeEvents = useMemo(() => {
    return allEvents.filter((ev) => {
      const { days } = getDaysRemaining(ev.date)
      return days >= -1 // Keep yesterday and future
    })
  }, [allEvents])

  const filteredEvents = useMemo(() => {
    if (activeCategory === 'all') return activeEvents
    if (activeCategory === 'portfolio') return activeEvents.filter((e) => e.category === 'portfolio')
    if (activeCategory === 'macro') return activeEvents.filter((e) => e.category === 'macro')
    if (activeCategory === 'dividends') return activeEvents.filter((e) => e.category === 'dividends')
    return activeEvents
  }, [activeEvents, activeCategory])

  // Count by category
  const portfolioCount = useMemo(() => activeEvents.filter((e) => e.category === 'portfolio').length, [activeEvents])
  const macroCount = useMemo(() => activeEvents.filter((e) => e.category === 'macro').length, [activeEvents])
  const dividendCount = useMemo(() => activeEvents.filter((e) => e.category === 'dividends').length, [activeEvents])

  // Nearest event summary for collapsed header
  const nextEvent = activeEvents[0]

  return (
    <Card className={cn('w-full overflow-hidden transition-all duration-300', className)}>
      <CardHeader className="py-2.5 px-3 sm:px-4 border-b border-slate-200/80 dark:border-white/[0.05] flex flex-row items-end justify-between gap-2.5">
        <div className="flex items-center gap-2 min-w-0">
          <div className="p-1.5 rounded-xl bg-indigo-500/10 text-indigo-600 dark:text-indigo-400 border border-indigo-500/20 shrink-0">
            <CalendarIcon className="w-3.5 h-3.5" />
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-1.5 flex-wrap">
              <CardTitle className="text-xs sm:text-sm font-bold text-slate-900 dark:text-white">
                Agenda Financiera & Próximos Eventos
              </CardTitle>
              <span className="text-[10px] font-mono font-semibold px-1.5 py-0.2 rounded-full bg-indigo-50 dark:bg-indigo-500/10 text-indigo-700 dark:text-indigo-300 border border-indigo-200/80 dark:border-indigo-500/20">
                {activeEvents.length} citas
              </span>
              {portfolioCount > 0 && (
                <span className="text-[10px] font-mono font-bold px-1.5 py-0.2 rounded-full bg-emerald-50 dark:bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border border-emerald-200/80 dark:border-emerald-500/20">
                  {portfolioCount} en cartera
                </span>
              )}
            </div>
            <p className="text-[11px] text-slate-500 dark:text-slate-400 truncate mt-0.5">
              Aportaciones DCA programadas, cupones y citas de política monetaria (BCE / Fed)
            </p>
          </div>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-1 shrink-0 self-end">
          <button
            type="button"
            onClick={() => setShowAddModal(true)}
            title="Añadir recordatorio o evento personalizado"
            className="hidden sm:inline-flex items-center gap-1 px-2 py-1 rounded-lg text-[11px] font-semibold text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white bg-slate-100/80 dark:bg-white/[0.04] hover:bg-slate-200/70 dark:hover:bg-white/[0.08] transition-colors"
          >
            <Plus className="w-3 h-3" />
            <span>Añadir</span>
          </button>

          <button
            type="button"
            onClick={toggleCollapse}
            aria-label={isCollapsed ? 'Desplegar agenda' : 'Colapsar agenda'}
            className="p-1 rounded-lg text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-white/[0.06] transition-colors"
          >
            {isCollapsed ? <ChevronDown className="w-4 h-4" /> : <ChevronUp className="w-4 h-4" />}
          </button>
        </div>
      </CardHeader>

      {/* Collapsed State Summary Pill */}
      {isCollapsed && nextEvent && (
        <div
          onClick={toggleCollapse}
          className="px-4 py-2.5 bg-slate-50/60 dark:bg-white/[0.01] hover:bg-slate-100/60 dark:hover:bg-white/[0.03] transition-colors cursor-pointer flex items-center justify-between text-xs"
        >
          <div className="flex items-center gap-2.5 min-w-0">
            <span className="font-mono font-bold text-indigo-600 dark:text-indigo-400 shrink-0">
              Próximo hito:
            </span>
            <span className="font-semibold text-slate-900 dark:text-white truncate">
              {nextEvent.title}
            </span>
            <span className="text-slate-500 dark:text-slate-400 shrink-0">
              ({parseEventDate(nextEvent.date).formattedFull})
            </span>
          </div>
          <span className="text-[11px] font-bold text-slate-500 hover:text-indigo-600 dark:text-slate-400 dark:hover:text-indigo-400 flex items-center gap-1 shrink-0">
            Ver agenda completa <ArrowRight className="w-3.5 h-3.5" />
          </span>
        </div>
      )}

      {/* Expanded Content */}
      <AnimatePresence initial={false}>
        {!isCollapsed && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="flex-1 flex flex-col min-h-0"
          >
            {/* Filter Tabs Header */}
            <div className="py-1.5 px-3 bg-slate-50/70 dark:bg-white/[0.015] border-b border-slate-200/70 dark:border-white/[0.04] flex flex-wrap items-center justify-between gap-2 shrink-0">
              {/* Category pills */}
              <div className="flex items-center gap-1 overflow-x-auto scrollbar-none">
                <button
                  type="button"
                  onClick={() => setActiveCategory('all')}
                  className={cn(
                    'px-2.5 py-1 rounded-lg text-[11px] font-semibold whitespace-nowrap transition-all',
                    activeCategory === 'all'
                      ? 'bg-white dark:bg-[#2e2e30] text-slate-950 dark:text-white shadow-xs border border-slate-200/90 dark:border-white/10'
                      : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
                  )}
                >
                  Todos ({activeEvents.length})
                </button>

                <button
                  type="button"
                  onClick={() => setActiveCategory('portfolio')}
                  className={cn(
                    'flex items-center gap-1 px-2.5 py-1 rounded-lg text-[11px] font-semibold whitespace-nowrap transition-all',
                    activeCategory === 'portfolio'
                      ? 'bg-emerald-500 text-white shadow-xs font-bold'
                      : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
                  )}
                >
                  <Wallet className="w-3 h-3" />
                  <span>Mi Cartera ({portfolioCount})</span>
                </button>

                <button
                  type="button"
                  onClick={() => setActiveCategory('macro')}
                  className={cn(
                    'flex items-center gap-1 px-2.5 py-1 rounded-lg text-[11px] font-semibold whitespace-nowrap transition-all',
                    activeCategory === 'macro'
                      ? 'bg-indigo-600 text-white shadow-xs font-bold'
                      : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
                  )}
                >
                  <Landmark className="w-3 h-3" />
                  <span>Macro & Tipos ({macroCount})</span>
                </button>

                <button
                  type="button"
                  onClick={() => setActiveCategory('dividends')}
                  className={cn(
                    'flex items-center gap-1 px-2.5 py-1 rounded-lg text-[11px] font-semibold whitespace-nowrap transition-all',
                    activeCategory === 'dividends'
                      ? 'bg-amber-500 text-white shadow-xs font-bold'
                      : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
                  )}
                >
                  <Coins className="w-3 h-3" />
                  <span>Cupones ({dividendCount})</span>
                </button>
              </div>


            </div>

            {/* Event List Timeline */}
            <div className="divide-y divide-slate-100 dark:divide-white/[0.03] flex-1 overflow-y-auto scrollbar-thin min-h-0">
              {filteredEvents.length === 0 ? (
                <div className="py-12 text-center text-slate-400">
                  <CalendarIcon className="w-8 h-8 mx-auto mb-2 opacity-40" />
                  <p className="text-xs">No hay eventos en esta categoría para las próximas semanas.</p>
                </div>
              ) : (
                filteredEvents.map((event) => {
                  const { days, label: countdownLabel, isPast } = getDaysRemaining(event.date)
                  const { day, weekday, month, year, isDifferentYear } = parseEventDate(event.date)
                  const isPortfolio = event.category === 'portfolio'
                  const isDividend = event.category === 'dividends'

                  return (
                    <div
                      key={event.id}
                      className={cn(
                        'py-2 px-3 sm:px-3.5 transition-colors flex items-center justify-between gap-2.5 group relative',
                        isPortfolio
                          ? 'bg-emerald-500/[0.02] hover:bg-emerald-500/[0.05] dark:bg-emerald-500/[0.03] dark:hover:bg-emerald-500/[0.06]'
                          : 'hover:bg-slate-50/80 dark:hover:bg-white/[0.02]'
                      )}
                    >
                      {/* Left accent stripe for Portfolio events */}
                      {isPortfolio && (
                        <span
                          aria-hidden="true"
                          className="absolute left-0 top-1.5 bottom-1.5 w-1 rounded-r-full bg-emerald-500"
                        />
                      )}

                      {/* Left: Date & Countdown badge */}
                      <div className="flex items-center gap-2.5 min-w-0">
                        <div
                          className={cn(
                            'w-11 sm:w-12 h-11 sm:h-12 rounded-xl flex flex-col items-center justify-center shrink-0 border transition-all text-center select-none shadow-xs',
                            days === 0
                              ? 'bg-emerald-500 text-white border-emerald-600 shadow-sm'
                              : days === 1
                              ? 'bg-blue-500 text-white border-blue-600 shadow-sm'
                              : isPortfolio
                              ? 'bg-emerald-50 dark:bg-emerald-500/10 border-emerald-200 dark:border-emerald-500/20 text-emerald-800 dark:text-emerald-300'
                              : isDividend
                              ? 'bg-amber-50 dark:bg-amber-500/10 border-amber-200 dark:border-amber-500/20 text-amber-800 dark:text-amber-300'
                              : 'bg-slate-100/80 dark:bg-white/[0.04] border-slate-200/90 dark:border-white/[0.08] text-slate-800 dark:text-slate-200'
                          )}
                        >
                          <span className="text-[9px] uppercase font-bold tracking-wider leading-none opacity-75">
                            {weekday}
                          </span>
                          <span className="text-sm sm:text-base font-black font-mono leading-none my-0.5">
                            {day}
                          </span>
                          <span className="text-[8.5px] uppercase font-extrabold tracking-wider leading-none opacity-85">
                            {month}{isDifferentYear ? ` '${String(year).slice(2)}` : ''}
                          </span>
                        </div>

                        {/* Title & Description */}
                        <div className="min-w-0">
                          <div className="flex items-center gap-1.5 flex-wrap">
                            <h4 className="font-bold text-xs text-slate-900 dark:text-white group-hover:text-indigo-600 dark:group-hover:text-indigo-300 transition-colors truncate max-w-xs sm:max-w-md">
                              {event.title}
                            </h4>

                            {/* Impact / Category Badges */}
                            <span
                              className={cn(
                                'text-[9px] font-bold px-1.5 py-0.2 rounded-full border uppercase tracking-wider',
                                isPortfolio
                                  ? 'bg-emerald-100/80 text-emerald-800 dark:bg-emerald-500/20 dark:text-emerald-300 border-emerald-200 dark:border-emerald-500/30'
                                  : isDividend
                                  ? 'bg-amber-100/80 text-amber-800 dark:bg-amber-500/20 dark:text-amber-300 border-amber-200 dark:border-amber-500/30'
                                  : event.impact === 'high'
                                  ? 'bg-rose-100/80 text-rose-800 dark:bg-rose-500/20 dark:text-rose-300 border-rose-200 dark:border-rose-500/30'
                                  : 'bg-slate-100 text-slate-700 dark:bg-white/[0.06] dark:text-slate-300 border-slate-200 dark:border-white/[0.08]'
                              )}
                            >
                              {event.impactLabel}
                            </span>

                            {event.assetTag && (
                              <span className="text-[9px] font-mono font-medium text-slate-500 dark:text-slate-400 bg-slate-100/90 dark:bg-white/[0.04] px-1.5 py-0.2 rounded-md border border-slate-200/80 dark:border-white/[0.05] truncate max-w-[130px]">
                                {event.assetTag}
                              </span>
                            )}
                          </div>

                          <p className="text-[11px] text-slate-600 dark:text-slate-400 mt-0.5 leading-tight truncate max-w-xs sm:max-w-lg">
                            {event.description}
                          </p>
                        </div>
                      </div>

                      {/* Right: Time & Countdown pill */}
                      <div className="flex sm:flex-col items-center sm:items-end justify-between shrink-0 pl-11 sm:pl-0">
                        <span
                          className={cn(
                            'text-[10px] font-mono font-bold px-2 py-0.5 rounded-lg border',
                            days === 0
                              ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-500/20 dark:text-emerald-300 border-emerald-300 dark:border-emerald-500/40'
                              : days === 1
                              ? 'bg-blue-100 text-blue-800 dark:bg-blue-500/20 dark:text-blue-300 border-blue-300 dark:border-blue-500/40'
                              : 'bg-slate-100/80 dark:bg-white/[0.04] text-slate-700 dark:text-slate-300 border-slate-200 dark:border-white/[0.08]'
                          )}
                        >
                          {countdownLabel}
                        </span>



                        {event.isCustom && (
                          <button
                            type="button"
                            onClick={() => handleDeleteCustomEvent(event.id)}
                            title="Eliminar evento personalizado"
                            className="text-slate-400 hover:text-rose-500 transition-colors p-1 mt-0.5"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        )}
                      </div>
                    </div>
                  )
                })
              )}
            </div>

            {/* Bottom Footer Action Bar */}
            <div className="p-2.5 px-4 bg-slate-50/70 dark:bg-white/[0.015] border-t border-slate-200/70 dark:border-white/[0.04] flex items-center justify-between text-[11px] text-slate-500 dark:text-slate-400 mt-auto shrink-0">
              <span className="font-mono text-[10px]">
                {filteredEvents.length} {filteredEvents.length === 1 ? 'evento visible' : 'eventos programados'}
              </span>
              <button
                type="button"
                onClick={() => setShowAddModal(true)}
                className="font-bold text-indigo-600 dark:text-indigo-400 hover:underline flex items-center gap-1 transition-colors"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>Añadir recordatorio</span>
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Add Custom Event Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-xs">
          <div className="w-full max-w-md p-5 rounded-2xl bg-white dark:bg-[#202022] border border-slate-200 dark:border-white/10 shadow-2xl">
            <div className="flex items-center justify-between pb-3 border-b border-slate-200 dark:border-white/10">
              <h3 className="font-bold text-sm text-slate-900 dark:text-white flex items-center gap-2">
                <Plus className="w-4 h-4 text-indigo-500" />
                <span>Nuevo Evento o Recordatorio</span>
              </h3>
              <button
                type="button"
                onClick={() => setShowAddModal(false)}
                className="text-slate-400 hover:text-slate-600 dark:hover:text-white text-xs font-bold"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleAddCustomEvent} className="space-y-3.5 pt-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Título del evento *
                </label>
                <input
                  type="text"
                  required
                  placeholder="Ej: Aportación extraordinaria MyInvestor"
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                  className="w-full px-3 py-2 text-xs rounded-xl bg-slate-50 dark:bg-white/[0.04] border border-slate-200 dark:border-white/10 text-slate-900 dark:text-white focus:outline-none focus:border-indigo-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    Fecha *
                  </label>
                  <input
                    type="date"
                    required
                    value={newDate}
                    onChange={(e) => setNewDate(e.target.value)}
                    className="w-full px-3 py-2 text-xs rounded-xl bg-slate-50 dark:bg-white/[0.04] border border-slate-200 dark:border-white/10 text-slate-900 dark:text-white focus:outline-none focus:border-indigo-500"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    Hora
                  </label>
                  <input
                    type="text"
                    placeholder="09:00 CET"
                    value={newTime}
                    onChange={(e) => setNewTime(e.target.value)}
                    className="w-full px-3 py-2 text-xs rounded-xl bg-slate-50 dark:bg-white/[0.04] border border-slate-200 dark:border-white/10 text-slate-900 dark:text-white focus:outline-none focus:border-indigo-500"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    Categoría
                  </label>
                  <select
                    value={newCategory}
                    onChange={(e) => setNewCategory(e.target.value as any)}
                    className="w-full px-3 py-2 text-xs rounded-xl bg-slate-50 dark:bg-white/[0.04] border border-slate-200 dark:border-white/10 text-slate-900 dark:text-white focus:outline-none focus:border-indigo-500"
                  >
                    <option value="portfolio">💼 Mi Cartera</option>
                    <option value="macro">🏛️ Macro & Tipos</option>
                    <option value="dividends">💰 Cupones / Dividendos</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    Etiqueta / Activo
                  </label>
                  <input
                    type="text"
                    placeholder="Ej: Vanguard S&P 500"
                    value={newAssetTag}
                    onChange={(e) => setNewAssetTag(e.target.value)}
                    className="w-full px-3 py-2 text-xs rounded-xl bg-slate-50 dark:bg-white/[0.04] border border-slate-200 dark:border-white/10 text-slate-900 dark:text-white focus:outline-none focus:border-indigo-500"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Descripción o notas
                </label>
                <textarea
                  rows={2}
                  placeholder="Detalles sobre el rebalanceo, aportación o importe previsto..."
                  value={newDescription}
                  onChange={(e) => setNewDescription(e.target.value)}
                  className="w-full px-3 py-2 text-xs rounded-xl bg-slate-50 dark:bg-white/[0.04] border border-slate-200 dark:border-white/10 text-slate-900 dark:text-white focus:outline-none focus:border-indigo-500 resize-none"
                />
              </div>

              <div className="flex items-center justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="px-3.5 py-2 text-xs font-semibold rounded-xl text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white transition-colors"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 text-xs font-bold rounded-xl bg-indigo-600 text-white hover:bg-indigo-500 shadow-sm transition-colors"
                >
                  Guardar Evento
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </Card>
  )
}

