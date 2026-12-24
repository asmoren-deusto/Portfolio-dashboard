/**
 * Asset metadata registry - Official names, clean display names, currency, and share class (ACC / DIST / ETC).
 */

export interface AssetMetaInfo {
  cleanName: string         // Short clean name requested by user
  officialName: string      // Full official prospectus name
  currency: string          // 'EUR' | 'USD' | etc.
  shareClass: 'ACC' | 'DIST' | 'ETC' | 'CASH' | 'BONO'
  shareClassLabel: string   // 'Acumulación' | 'Distribución' | etc.
}

export const ASSET_METADATA_BY_ISIN: Record<string, AssetMetaInfo> = {
  // 1. Vanguard U.S. 500
  'IE0032126645': {
    cleanName: 'Vanguard U.S. SP500 Index',
    officialName: 'Vanguard U.S. 500 Stock Index Fund EUR Acc',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación (Reinversión de dividendos)',
  },
  // 1b. Vanguard Pacific ex-Japan
  'IE0007201266': {
    cleanName: 'Pacific ex-Japan Stock Index',
    officialName: 'Vanguard Pacific ex-Japan Stock Index Fund EUR Acc',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación (Asia-Pacífico ex Japón)',
  },
  // 2. DNB Fund Technology
  'LU0302296495': {
    cleanName: 'DNB Fund Technology',
    officialName: 'DNB Fund - Technology retail A (EUR)',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación',
  },
  // 3. Azvalor Internacional FI
  'ES0112611001': {
    cleanName: 'Azvalor Internacional FI',
    officialName: 'Azvalor Internacional FI',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación',
  },
  // 4. MSCI Japan Index (Hedged)
  'IE00BYX5NH74': {
    cleanName: 'MSCI Japan Index (Hedged)',
    officialName: 'Fidelity MSCI Japan Index Fund EUR Hedged Acc',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación (Divisa Cubierta EUR)',
  },
  // 5. Euro 50 Index Fund
  'LU0261952682': {
    cleanName: 'Euro 50 Index Fund',
    officialName: 'Fidelity Euro 50 Index Fund A-ACC-EUR',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación',
  },
  // 6. Emerging Markets Index
  'IE000QAZP7L2': {
    cleanName: 'Emerging Markets Index',
    officialName: 'iShares Emerging Markets Index (IE) S Acc EUR',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación',
  },
  // 7. BGF World Healthscience
  'LU0171307068': {
    cleanName: 'BGF World Healthscience',
    officialName: 'BlackRock Global Funds - World Healthscience Fund A2 (EUR)',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación',
  },
  // 8. Indexa Más Rentabilidad Acciones
  '0192#0011': {
    cleanName: 'Indexa Más Rentabilidad EPSV',
    officialName: 'Indexa Más Rentabilidad Acciones EPSV',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Plan de Previsión / Acumulación',
  },
  // 9. Bonos Gobierno España Jul 32
  'ES0000012411': {
    cleanName: 'Bonos Gobierno España Jul 32',
    officialName: 'Bonos del Estado Español 5,75% Vto. 30/07/2032',
    currency: 'EUR',
    shareClass: 'DIST',
    shareClassLabel: 'Distribución (Cupón Anual 5,75%)',
  },
  // 9b. Cuenta Remunerada Trade Republic
  'CASH_TR_EUR': {
    cleanName: 'Cuenta Remunerada Trade Republic',
    officialName: 'Cuenta Remunerada Trade Republic EUR (2,50% TIN · Pago mensual día 1)',
    currency: 'EUR',
    shareClass: 'CASH',
    shareClassLabel: 'Cuenta Remunerada EUR (Interés Mensual)',
  },
  // 9c. Efectivo MyInvestor
  'CASH_MYINVESTOR_EUR': {
    cleanName: 'Efectivo MyInvestor',
    officialName: 'Cuenta Efectivo MyInvestor EUR',
    currency: 'EUR',
    shareClass: 'CASH',
    shareClassLabel: 'Liquidez Disponible EUR',
  },
  // 9d. Bitcoin (BTC)
  'BTC-EUR': {
    cleanName: 'Bitcoin (BTC)',
    officialName: 'Bitcoin Spot EUR (Coinbase)',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Criptoactivo Spot (Custodia Coinbase)',
  },
  // 11. Groupama Trésorerie IC
  'FR0000989626': {
    cleanName: 'Groupama Trésorerie IC',
    officialName: 'Groupama Trésorerie IC',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Fondo Monetario EUR (Acumulación)',
  },
  // 10. iShares Physical Gold ETC
  'IE00B4ND3602': {
    cleanName: 'iShares Physical Gold ETC',
    officialName: 'iShares Physical Gold ETC (Xetra PPFB.DE)',
    currency: 'EUR',
    shareClass: 'ETC',
    shareClassLabel: 'ETC Físico (Respaldo en Lingotes de Oro)',
  },
  // 11. NVIDIA Corporation
  'US67066G1040': {
    cleanName: 'NVIDIA Corporation',
    officialName: 'NVIDIA Corporation (Lang & Schwarz NVD.DE)',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Renta Variable Directa (Acciones EE.UU.)',
  },
  // 12. Core S&P 500 USD (Acc)
  'IE00B5BMR087': {
    cleanName: 'Core S&P 500 USD (Acc)',
    officialName: 'iShares Core S&P 500 UCITS ETF (Acc) (Lang & Schwarz SXR8.DE)',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'ETF Indexado Acumulación (Lang & Schwarz / Xetra)',
  },
  // 12. Storm Fund II - Storm Bond Fund RC EUR
  'LU0840158819': {
    cleanName: 'Storm Bond Fund RC EUR',
    officialName: 'Storm Fund II - Storm Bond Fund RC EUR Acc',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Renta Fija Corporativa EUR (Acumulación)',
  },

  // Historical & Traded Assets
  'IE000ZYRH0Q7': {
    cleanName: 'iShares Developed World Index',
    officialName: 'iShares Developed World Index (IE) S Acc EUR',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación',
  },
  'IE00BYX5NX33': {
    cleanName: 'MSCI World Index Fund',
    officialName: 'Fidelity MSCI World Index Fund EUR P Acc',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación',
  },
  'IE00BYX5M476': {
    cleanName: 'MSCI Emerging Markets Index',
    officialName: 'Fidelity MSCI Emerging Markets Index Fund EUR P Acc',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación',
  },
  'LU1372006947': {
    cleanName: 'Cobas Selection Fund',
    officialName: 'Cobas Lux SICAV - Cobas Selection Fund P EUR Acc',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación',
  },
  'ES0146309002': {
    cleanName: 'Horos Value Internacional',
    officialName: 'Horos Value Internacional FI',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Renta Variable Global Value (Acumulación)',
  },
  'ES0140794001': {
    cleanName: 'Gamma Global FI',
    officialName: 'Gamma Global FI (Singular Asset Management)',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Renta Fija Mixta & Crédito Global (Acumulación)',
  },
  'LU1598719752': {
    cleanName: 'Cobas International Fund',
    officialName: 'Cobas Lux SICAV - Cobas International Fund P EUR Acc',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación',
  },
  'LU0996182563': {
    cleanName: 'Amundi Index MSCI World',
    officialName: 'Amundi Index Solutions - Amundi Index MSCI World AE-C',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación',
  },
  'LU1623762843': {
    cleanName: 'Carmignac Portfolio Credit',
    officialName: 'Carmignac Portfolio Credit A EUR Acc',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación',
  },
  'LU2145461757': {
    cleanName: 'Robeco Smart Energy',
    officialName: 'Robeco Capital Growth - Robeco Smart Energy D EUR',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación',
  },
  'IE00BM95B621': {
    cleanName: 'Polar Capital Global Technology',
    officialName: 'Polar Capital Global Technology Fund R Acc',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación',
  },
  'IE00BKSBD942': {
    cleanName: 'Polar Capital Healthcare Opps',
    officialName: 'Polar Capital Healthcare Opportunities Fund R USD Acc',
    currency: 'USD',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación (Clase USD · Valorado en EUR)',
  },
  '0201G': {
    cleanName: 'Kutxabank Baskepensiones',
    officialName: 'Kutxabank Baskepensiones EPSV',
    currency: 'EUR',
    shareClass: 'ACC',
    shareClassLabel: 'Acumulación',
  },
  'TR_TRANSFER': {
    cleanName: 'Cartera Trade Republic',
    officialName: 'Cuenta Efectivo y Valores Trade Republic',
    currency: 'EUR',
    shareClass: 'CASH',
    shareClassLabel: 'Cuenta Corriente Remunerada',
  },
}

/**
 * Resolves the clean display name for an asset given its ISIN and/or current name.
 */
export function getAssetCleanName(isin?: string | null, rawName?: string | null): string {
  if (isin && ASSET_METADATA_BY_ISIN[isin]) {
    return ASSET_METADATA_BY_ISIN[isin].cleanName
  }

  if (!rawName) return isin || ''

  // Fallback pattern matching by name
  const nLower = rawName.toLowerCase()
  if (nLower.includes('vanguard') && (nLower.includes('500') || nLower.includes('sp500') || nLower.includes('s&p'))) {
    return 'Vanguard U.S. SP500 Index'
  }
  if (nLower.includes('dnb') && (nLower.includes('tech') || nLower.includes('tecnología'))) {
    return 'DNB Fund Technology'
  }
  if (nLower.includes('cobas') && (nLower.includes('selection') || nLower.includes('selección') || nLower.includes('seleccion'))) {
    return 'Cobas Selection Fund'
  }
  if (nLower.includes('horos')) {
    return 'Horos Value Internacional'
  }
  if (nLower.includes('azvalor')) {
    return 'Azvalor Internacional FI'
  }
  if (nLower.includes('msci japan') || (nLower.includes('japan') && nLower.includes('fidelity'))) {
    return 'MSCI Japan Index (Hedged)'
  }
  if (nLower.includes('euro 50') || nLower.includes('stoxx 50') || nLower.includes('euro50')) {
    return 'Euro 50 Index Fund'
  }
  if (nLower.includes('emerging') && (nLower.includes('ishares') || nLower.includes('fidelity') || nLower.includes('index'))) {
    return 'Emerging Markets Index'
  }
  if (nLower.includes('healthscience') || nLower.includes('health science') || nLower.includes('world health')) {
    return 'BGF World Healthscience'
  }
  if (nLower.includes('healthcare opport') || (nLower.includes('polar') && nLower.includes('health'))) {
    return 'Polar Capital Healthcare Opps'
  }
  if (nLower.includes('indexa') && (nLower.includes('acciones') || nLower.includes('rentabilidad'))) {
    return 'Indexa Más Rentabilidad EPSV'
  }
  if (nLower.includes('bonos') && (nLower.includes('gob') || nLower.includes('españa') || nLower.includes('2032') || nLower.includes('jul 32'))) {
    return 'Bonos Gobierno España Jul 32'
  }
  if (nLower.includes('gold') || nLower.includes('oro') || nLower.includes('physical gold')) {
    return 'iShares Physical Gold ETC'
  }
  if (nLower.includes('nvidia') || nLower.includes('nvda')) {
    return 'NVIDIA Corporation'
  }

  return rawName
}

/**
 * Returns full official details (official name, currency, share class) for modal display.
 */
export function getAssetOfficialDetails(
  isin?: string | null,
  rawName?: string | null,
  fallbackCurrency?: string | null
): AssetMetaInfo {
  if (isin && ASSET_METADATA_BY_ISIN[isin]) {
    return ASSET_METADATA_BY_ISIN[isin]
  }

  const clean = getAssetCleanName(isin, rawName)
  const currency = fallbackCurrency || 'EUR'

  const nLower = (rawName || clean).toLowerCase()
  let shareClass: AssetMetaInfo['shareClass'] = 'ACC'
  let shareClassLabel = 'Acumulación'

  if (nLower.includes('dist') || nLower.includes('reparto') || nLower.includes('bono') || isin === 'ES0000012411') {
    shareClass = 'DIST'
    shareClassLabel = 'Distribución'
  } else if (nLower.includes('etc') || nLower.includes('gold') || nLower.includes('oro') || isin === 'IE00B4ND3602') {
    shareClass = 'ETC'
    shareClassLabel = 'ETC Físico'
  }

  return {
    cleanName: clean,
    officialName: rawName || clean,
    currency,
    shareClass,
    shareClassLabel,
  }
}

/**
 * Approximate official NAV publication hours for funds (CET / Madrid time).
 * Used to indicate to users when an updated NAV is expected for pending assets.
 */
export const NAV_UPDATE_SCHEDULE_BY_ISIN: Record<string, string> = {
  // 1. Vanguard U.S. 500 Stock Index EUR (tras cierre Wall Street 22:00 CET)
  'IE0032126645': '23:00',
  'IE0007201266': '22:00',
  // 2. Azvalor Internacional FI (cierre diario gestora ~21:30 - 22:30 CET)
  'ES0112611001': '22:00',
  // 3. DNB Fund Technology (DNB Asset Management Lux ~20:30 - 21:30 CET)
  'LU0302296495': '21:00',
  // 4. Euro 50 Index Fund (Fidelity Euro 50 tras cierre europeo 17:30 CET)
  'LU0261952682': '20:30',
  // 5. MSCI Japan Index (Hedged) (Fidelity divisa cubierta)
  'IE00BYX5NH74': '21:30',
  // 6. Emerging Markets Index (iShares Dublin)
  'IE000QAZP7L2': '22:30',
  // 7. BGF World Healthscience (BlackRock Global Funds Lux)
  'LU0171307068': '21:30',
  // 8. Indexa Más Rentabilidad EPSV (Caser Pensiones por la tarde)
  '0192#0011': '16:00',
  // 9. Bonos Gobierno España Jul 32 (cierre mercado deuda)
  'ES0000012411': '17:30',
  // 10. iShares Physical Gold ETC (cierre fixing bolsa)
  'IE00B4ND3602': '17:30',
  // Otros fondos históricos y de seguimiento
  'IE000ZYRH0Q7': '22:00',
  'IE00BYX5NX33': '21:00',
  'IE00BYX5M476': '22:30',
  'LU1372006947': '22:00',
  'ES0146309002': '22:00',
  'ES0140794001': '21:00',
  'LU1598719752': '22:00',
  'LU0996182563': '21:00',
  'LU1623762843': '20:30',
  'LU2145461757': '21:00',
  'IE00BM95B621': '21:30',
  '0201G': '16:00',
}

/**
 * Returns the estimated NAV publication hour for an asset, or a default for funds if not explicitly mapped.
 */
export function getExpectedNavHour(isin?: string | null, assetType?: string | null): string | null {
  if (!isin || isin === 'TR_TRANSFER' || isin.startsWith('TR_')) return null
  if (NAV_UPDATE_SCHEDULE_BY_ISIN[isin]) {
    return NAV_UPDATE_SCHEDULE_BY_ISIN[isin]
  }
  // Generic fallback for mutual funds or pension plans
  if (assetType === 'fund' || assetType === 'epsv') {
    return '22:00'
  }
  return null
}

/**
 * Determines whether an asset is pending its latest official NAV update.
 * If today is a business day and the asset's price_date is older than today,
 * it is pending today's NAV update.
 * On weekends/holidays, it is pending if older than the latest expected closed session.
 */
export function isPositionPendingNavUpdate(
  pos: { price_date?: string | null; last_updated?: string | null; asset_type?: string | null; isin?: string },
  latestNavDate?: string | null,
  asOfDate?: Date
): boolean {
  if (!pos || pos.isin === 'TR_TRANSFER' || pos.isin?.startsWith('TR_')) return false
  if (
    pos.asset_type === 'stock' ||
    pos.asset_type === 'etc' ||
    pos.asset_type === 'etf' ||
    pos.asset_type === 'cash' ||
    pos.asset_type === 'crypto' ||
    pos.isin === 'IE00B4ND3602' ||
    pos.isin === 'US67066G1040' ||
    pos.isin === 'ES0000012411' ||
    pos.isin === 'BTC-EUR' ||
    pos.isin === 'CASH_TR_EUR' ||
    pos.isin === 'CASH_MYINVESTOR_EUR'
  ) return false

  const pDate = (pos.price_date || pos.last_updated)?.slice(0, 10)
  if (!pDate) return true

  const now = asOfDate || new Date()
  const todayYmd = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`

  // If already at or past today's date, it is definitely updated for today
  if (pDate >= todayYmd) {
    return false
  }

  // Indexa EPSV (0192#0011) publishes on T+1 afternoon (~16:00 CET) for the prior session,
  // so before 16:00 on a business day its latest published NAV is expected to be T-2.
  if (pos.isin === '0192#0011' || pos.isin?.startsWith('0192')) {
    const prevBiz = new Date(now.getFullYear(), now.getMonth(), now.getDate(), 12, 0, 0)
    const stepsBack = now.getHours() < 16 ? 2 : 1
    let counted = 0
    while (counted < stepsBack) {
      prevBiz.setDate(prevBiz.getDate() - 1)
      if (prevBiz.getDay() !== 0 && prevBiz.getDay() !== 6) counted++
    }
    const minExpected = `${prevBiz.getFullYear()}-${String(prevBiz.getMonth() + 1).padStart(2, '0')}-${String(prevBiz.getDate()).padStart(2, '0')}`
    if (pDate >= minExpected) {
      return false
    }
  }

  // If any other position or consensus has advanced to today (or latestNavDate), and this position is behind:
  if (latestNavDate && pDate < latestNavDate) {
    return true
  }

  // If today is a business day (Monday=1..Friday=5), today's session NAV is expected today
  const dayOfWeek = now.getDay()
  if (dayOfWeek >= 1 && dayOfWeek <= 5) {
    return pDate < todayYmd
  }

  // On weekends/holidays, compare against latest closed session
  return latestNavDate ? pDate < latestNavDate : false
}


