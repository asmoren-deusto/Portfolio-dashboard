import json

ASSETS = json.loads(r'''[
  {
    "isin": "ES0112611001",
    "name": "Azvalor Internacional FI",
    "ticker": "0P00016YQ5.F",
    "asset_type": "fund",
    "currency": "EUR",
    "category": null,
    "ter": 1.85
  },
  {
    "isin": "LU0261952682",
    "name": "Euro 50 Index Fund",
    "ticker": "0P00006DA4.F",
    "asset_type": "fund",
    "currency": "EUR",
    "category": null,
    "ter": 0.3
  },
  {
    "isin": "IE000ZYRH0Q7",
    "name": "iShares Developed World Index (IE) S Acc EUR",
    "ticker": null,
    "asset_type": "fund",
    "currency": "EUR",
    "category": null,
    "ter": 0.12
  },
  {
    "isin": "IE000QAZP7L2",
    "name": "Emerging Markets Index",
    "ticker": "0P0001XF3Z.F",
    "asset_type": "fund",
    "currency": "EUR",
    "category": null,
    "ter": 0.2
  },
  {
    "isin": "LU2145461757",
    "name": "Robeco Capital Growth - Robeco Smart Energy D EUR",
    "ticker": null,
    "asset_type": "fund",
    "currency": "EUR",
    "category": null,
    "ter": 1.5
  },
  {
    "isin": "IE00BM95B621",
    "name": "Polar Capital Global Technology Fund R Acc",
    "ticker": null,
    "asset_type": "fund",
    "currency": "EUR",
    "category": null,
    "ter": 1.65
  },
  {
    "isin": "IE00BYX5NH74",
    "name": "MSCI Japan Index (Hedged)",
    "ticker": "0P0001CJGR.F",
    "asset_type": "fund",
    "currency": "EUR",
    "category": null,
    "ter": 0.15
  },
  {
    "isin": "LU0302296495",
    "name": "DNB Fund Technology",
    "ticker": "0P00009PQ4.F",
    "asset_type": "fund",
    "currency": "EUR",
    "category": null,
    "ter": 1.5
  },
  {
    "isin": "LU1623762843",
    "name": "Carmignac Portfolio Credit A EUR Acc",
    "ticker": null,
    "asset_type": "fund",
    "currency": "EUR",
    "category": null,
    "ter": 1.15
  },
  {
    "isin": "IE00BYX5NX33",
    "name": "Fidelity MSCI World Index Fund EUR P Acc",
    "ticker": "0P000184UV.F",
    "asset_type": "fund",
    "currency": "EUR",
    "category": null,
    "ter": 0.12
  },
  {
    "isin": "IE00BYX5M476",
    "name": "Fidelity MSCI Emerging Markets Index Fund EUR P Acc",
    "ticker": "0P000184UW.F",
    "asset_type": "fund",
    "currency": "EUR",
    "category": null,
    "ter": 0.2
  },
  {
    "isin": "LU1598719752",
    "name": "Cobas Lux SICAV - Cobas International Fund P EUR Acc",
    "ticker": "0P0001AZ4C",
    "asset_type": "fund",
    "currency": "EUR",
    "category": null,
    "ter": 1.85
  },
  {
    "isin": "LU0996182563",
    "name": "Amundi Index Solutions - Amundi Index MSCI World AE-C",
    "ticker": "0P0000XW13.F",
    "asset_type": "fund",
    "currency": "EUR",
    "category": null,
    "ter": 0.3
  },
  {
    "isin": "0192#0011",
    "name": "Indexa Más Rentabilidad Acciones",
    "ticker": "0P0001FTQ7.F",
    "morningstar_id": "0P0001FTQ7",
    "asset_type": "epsv",
    "currency": "EUR",
    "category": "Renta Variable Global (EPSV)",
    "ter": 0.52
  },
  {
    "isin": "0201G",
    "name": "Kutxabank Baskepensiones EPSV",
    "ticker": null,
    "asset_type": "epsv",
    "currency": "EUR",
    "category": "Renta Variable Mixta (EPSV)",
    "ter": 1.2
  },
  {
    "isin": "TR_TRANSFER",
    "name": "Cartera Trade Republic",
    "ticker": null,
    "asset_type": "stock",
    "currency": "EUR",
    "category": null,
    "ter": 0.0
  },
  {
    "isin": "LU0171307068",
    "name": "BGF World Healthscience",
    "ticker": null,
    "asset_type": "fund",
    "currency": "EUR",
    "category": "Renta Variable Sectorial Salud",
    "ter": 1.81
  },
  {
    "isin": "ES0000012411",
    "name": "Bonos Gobierno España Jul 32",
    "ticker": null,
    "asset_type": "bond",
    "currency": "EUR",
    "category": "Renta Fija Soberana (España)",
    "ter": 0.0
  },
  {
    "isin": "IE00B4ND3602",
    "name": "iShares Physical Gold ETC",
    "ticker": "PPFB.DE",
    "asset_type": "etc",
    "currency": "EUR",
    "category": "Materias Primas Metales Preciosos - Oro",
    "ter": 0.12
  },
  {
    "isin": "IE0032126645",
    "name": "Vanguard U.S. SP500 Index",
    "ticker": "0P00000SUJ.F",
    "asset_type": "fund",
    "currency": "EUR",
    "category": "Renta Variable USA - S&P 500",
    "ter": 0.1
  },
  {
    "isin": "FR0000989626",
    "name": "Groupama Trésorerie IC",
    "ticker": "0P00000LRT.F",
    "asset_type": "fund",
    "currency": "EUR",
    "category": "Monetario EUR",
    "ter": 0.06
  },
  {
    "isin": "US67066G1040",
    "name": "NVIDIA Corporation",
    "ticker": "NVD.DE",
    "asset_type": "stock",
    "currency": "EUR",
    "category": "Tecnología / Semiconductores & IA",
    "ter": 0.0
  },
  {
    "isin": "IE00B5BMR087",
    "name": "Core S&P 500 USD (Acc)",
    "ticker": "SXR8.DE",
    "asset_type": "etf",
    "currency": "EUR",
    "category": "Renta Variable USA - S&P 500",
    "ter": 0.07
  },
  {
    "isin": "LU0840158819",
    "name": "Storm Fund II - Storm Bond Fund RC EUR",
    "ticker": "0P0000YW76.F",
    "asset_type": "fund",
    "currency": "EUR",
    "morningstar_id": "F00000PKY4",
    "category": "Renta Fija Corporativa EUR",
    "ter": 0.84
  },
  {
    "isin": "LU1372006947",
    "name": "Cobas Lux SICAV - Cobas Selection Fund P EUR Acc",
    "ticker": "0P0001AZ4D.F",
    "asset_type": "fund",
    "currency": "EUR",
    "morningstar_id": "0P0001AZ4D",
    "category": "Renta Variable Global Value",
    "ter": 1.85
  },
  {
    "isin": "ES0146309002",
    "name": "Horos Value Internacional FI",
    "ticker": "0P0001DFE8.F",
    "asset_type": "fund",
    "currency": "EUR",
    "morningstar_id": "0P0001DFE8",
    "category": "Renta Variable Global Value",
    "ter": 1.80
  },
  {
    "isin": "ES0140794001",
    "name": "Gamma Global FI",
    "ticker": "0P0001MABK.F",
    "asset_type": "fund",
    "currency": "EUR",
    "morningstar_id": "0P0001MABK",
    "category": "Renta Fija Mixta / Crédito Global",
    "ter": 1.15
  },
  {
    "isin": "CASH_TR_EUR",
    "name": "Cuenta Remunerada Trade Republic",
    "ticker": "CASH_TR",
    "asset_type": "cash",
    "currency": "EUR",
    "category": "Liquidez / Cuenta Remunerada EUR",
    "ter": 0.0
  },
  {
    "isin": "IE00BKSBD942",
    "name": "Polar Capital Healthcare Opps",
    "ticker": "0P0001JDIB",
    "asset_type": "fund",
    "currency": "EUR",
    "morningstar_id": "0P0001JDIB",
    "category": "Renta Variable Sector Salud Global",
    "ter": 1.58
  },
  {
    "isin": "IE0007201266",
    "name": "Vanguard Pacific ex-Japan Stock Index",
    "ticker": "0P00012I6P.F",
    "asset_type": "fund",
    "currency": "EUR",
    "morningstar_id": "0P00012I6P",
    "category": "Renta Variable Asia-Pacífico ex-Japón",
    "ter": 0.16
  },
  {
    "isin": "CASH_MYINVESTOR_EUR",
    "name": "Liquidez MyInvestor (Pendiente)",
    "ticker": "CASH_MYINV",
    "asset_type": "cash",
    "currency": "EUR",
    "category": "Liquidez / Cuenta Corriente EUR",
    "ter": 0.0
  },
  {
    "isin": "BTC-EUR",
    "name": "Bitcoin (BTC)",
    "ticker": "BTC-EUR",
    "asset_type": "crypto",
    "currency": "EUR",
    "morningstar_id": null,
    "category": "Criptoactivos",
    "ter": 0.0
  }
]''')

PRICES = json.loads(r'''[
  {
    "isin": "ES0140794001",
    "date": "2026-11-23",
    "price": 14.084699,
    "currency": "EUR"
  },
  {
    "isin": "ES0140794001",
    "date": "2026-11-20",
    "price": 14.057657,
    "currency": "EUR"
  },
  {
    "isin": "ES0146309002",
    "date": "2026-11-18",
    "price": 215.353067,
    "currency": "EUR"
  },
  {
    "isin": "LU1372006947",
    "date": "2026-11-16",
    "price": 38736.47,
    "currency": "EUR"
  },
  {
    "isin": "LU0840158819",
    "date": "2026-11-16",
    "price": 158.52,
    "currency": "EUR"
  },
  {
    "isin": "US67066G1040",
    "date": "2026-11-13",
    "price": 147.78,
    "currency": "EUR"
  },
  {
    "isin": "IE00B4ND3602",
    "date": "2026-11-13",
    "price": 68.305,
    "currency": "EUR"
  },
  {
    "isin": "IE00B4ND3602",
    "date": "2026-10-27",
    "price": 70.66,
    "currency": "EUR"
  },
  {
    "isin": "IE00B4ND3602",
    "date": "2026-10-26",
    "price": 69.685,
    "currency": "EUR"
  },
  {
    "isin": "IE00B4ND3602",
    "date": "2026-10-23",
    "price": 69.225,
    "currency": "EUR"
  },
  {
    "isin": "IE00B4ND3602",
    "date": "2026-10-22",
    "price": 70.2,
    "currency": "EUR"
  },
  {
    "isin": "IE00B4ND3602",
    "date": "2026-10-21",
    "price": 71.51,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-08-21",
    "price": 23.204167,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-08-24",
    "price": 23.300846,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-08-25",
    "price": 23.274784,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-08-26",
    "price": 23.386426,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-08-27",
    "price": 23.384103,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-08-28",
    "price": 23.477611,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-08-31",
    "price": 23.468231,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-01",
    "price": 23.444313,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-02",
    "price": 23.321594,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-03",
    "price": 23.360542,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-04",
    "price": 23.53456,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-07",
    "price": 23.518815,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-08",
    "price": 23.546892,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-09",
    "price": 23.456745,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-10",
    "price": 23.241818,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-11",
    "price": 23.106705,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-14",
    "price": 23.306249,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-15",
    "price": 23.233525,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-16",
    "price": 23.136482,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-17",
    "price": 23.123892,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-18",
    "price": 23.456122,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-21",
    "price": 23.362666,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-22",
    "price": 23.633129,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-23",
    "price": 23.692619,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-24",
    "price": 23.580837,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-25",
    "price": 23.576068,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-28",
    "price": 23.59304,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-29",
    "price": 23.58877,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-09-30",
    "price": 23.532,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-01",
    "price": 23.52249,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-02",
    "price": 23.81108,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-05",
    "price": 24.00942,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-06",
    "price": 24.018,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-07",
    "price": 23.984,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-08",
    "price": 23.817,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-09",
    "price": 23.817,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-12",
    "price": 24.0088,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-13",
    "price": 23.971,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-14",
    "price": 23.971,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-15",
    "price": 23.782,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-16",
    "price": 23.6044,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-19",
    "price": 23.604,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-20",
    "price": 23.6939,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-21",
    "price": 23.694,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-22",
    "price": 23.552,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-23",
    "price": 23.552,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-09-23",
    "price": 348.4,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-09-24",
    "price": 351.64,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-09-25",
    "price": 350.05,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-09-28",
    "price": 347.93,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-09-29",
    "price": 345.65,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-01",
    "price": 344.28,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-02",
    "price": 345.2,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-05",
    "price": 354.593476,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-06",
    "price": 355.22,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-07",
    "price": 354.3736,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-08",
    "price": 357.17831,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-09",
    "price": 360.9787,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-12",
    "price": 364.248664,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-13",
    "price": 364.78095,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-14",
    "price": 364.54,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-15",
    "price": 361.83522,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-16",
    "price": 367.05665,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-19",
    "price": 367.89523,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-20",
    "price": 366.95938,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-21",
    "price": 369.21,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-10-22",
    "price": 365.68543,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-09-23",
    "price": 14.3787,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-09-24",
    "price": 14.36,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-09-28",
    "price": 14.19,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-09-29",
    "price": 14.17,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-09-30",
    "price": 14.17,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-10-01",
    "price": 14.33,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-10-02",
    "price": 14.31,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-10-05",
    "price": 14.648,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-10-06",
    "price": 14.615,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-10-07",
    "price": 14.555,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-10-08",
    "price": 14.31,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-10-12",
    "price": 14.34,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-10-13",
    "price": 14.004,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-10-14",
    "price": 14.08,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-10-15",
    "price": 13.548,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-10-16",
    "price": 13.593,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-10-19",
    "price": 13.616,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-10-20",
    "price": 13.427,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-10-21",
    "price": 13.59,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-10-22",
    "price": 13.287,
    "currency": "EUR"
  },
  {
    "isin": "IE000ZYRH0Q7",
    "date": "2026-09-24",
    "price": 12.35,
    "currency": "EUR"
  },
  {
    "isin": "IE000ZYRH0Q7",
    "date": "2026-09-25",
    "price": 12.39,
    "currency": "EUR"
  },
  {
    "isin": "IE000ZYRH0Q7",
    "date": "2026-09-28",
    "price": 12.34,
    "currency": "EUR"
  },
  {
    "isin": "IE000ZYRH0Q7",
    "date": "2026-09-29",
    "price": 12.34,
    "currency": "EUR"
  },
  {
    "isin": "IE000ZYRH0Q7",
    "date": "2026-09-30",
    "price": 12.3,
    "currency": "EUR"
  },
  {
    "isin": "IE000ZYRH0Q7",
    "date": "2026-10-01",
    "price": 12.38,
    "currency": "EUR"
  },
  {
    "isin": "IE000ZYRH0Q7",
    "date": "2026-10-02",
    "price": 12.45,
    "currency": "EUR"
  },
  {
    "isin": "IE000ZYRH0Q7",
    "date": "2026-10-05",
    "price": 12.596,
    "currency": "EUR"
  },
  {
    "isin": "IE000ZYRH0Q7",
    "date": "2026-10-06",
    "price": 12.625,
    "currency": "EUR"
  },
  {
    "isin": "IE000ZYRH0Q7",
    "date": "2026-10-07",
    "price": 12.627,
    "currency": "EUR"
  },
  {
    "isin": "IE000ZYRH0Q7",
    "date": "2026-10-08",
    "price": 12.543,
    "currency": "EUR"
  },
  {
    "isin": "IE00BM95B621",
    "date": "2026-09-25",
    "price": 41.8,
    "currency": "EUR"
  },
  {
    "isin": "IE00BM95B621",
    "date": "2026-09-28",
    "price": 41.27,
    "currency": "EUR"
  },
  {
    "isin": "IE00BM95B621",
    "date": "2026-09-29",
    "price": 41.51,
    "currency": "EUR"
  },
  {
    "isin": "IE00BM95B621",
    "date": "2026-09-30",
    "price": 41.61,
    "currency": "EUR"
  },
  {
    "isin": "IE00BM95B621",
    "date": "2026-10-01",
    "price": 42.55,
    "currency": "EUR"
  },
  {
    "isin": "IE00BM95B621",
    "date": "2026-10-02",
    "price": 42.78,
    "currency": "EUR"
  },
  {
    "isin": "IE00BM95B621",
    "date": "2026-10-05",
    "price": 43.54,
    "currency": "EUR"
  },
  {
    "isin": "IE00BM95B621",
    "date": "2026-10-06",
    "price": 43.44,
    "currency": "EUR"
  },
  {
    "isin": "IE00BM95B621",
    "date": "2026-10-07",
    "price": 43.34,
    "currency": "EUR"
  },
  {
    "isin": "IE00BM95B621",
    "date": "2026-10-08",
    "price": 42.200001,
    "currency": "EUR"
  },
  {
    "isin": "IE00BM95B621",
    "date": "2026-10-09",
    "price": 42.4,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-09-24",
    "price": 9.1697,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-09-25",
    "price": 9.21,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-09-28",
    "price": 9.12,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-09-29",
    "price": 9.11,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-09-30",
    "price": 9.12,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-02",
    "price": 9.2,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-05",
    "price": 9.437,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-06",
    "price": 9.4,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-07",
    "price": 9.3588,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-08",
    "price": 9.2017,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-09",
    "price": 9.2689,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-12",
    "price": 9.2315,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-13",
    "price": 9.02,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-14",
    "price": 9.06,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-15",
    "price": 8.7152,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-16",
    "price": 8.7431,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-19",
    "price": 8.76,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-20",
    "price": 8.64,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-21",
    "price": 8.7389,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-22",
    "price": 8.5454,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5M476",
    "date": "2026-10-23",
    "price": 8.5541,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-09-24",
    "price": 14.544,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-09-25",
    "price": 14.75,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-09-28",
    "price": 14.67,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-09-29",
    "price": 14.54,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-09-30",
    "price": 14.81,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-02",
    "price": 14.79,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-05",
    "price": 15.015,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-06",
    "price": 15.149,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-07",
    "price": 15.0164,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-08",
    "price": 14.7923,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-09",
    "price": 14.8227,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-12",
    "price": 14.823,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-13",
    "price": 14.78,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-14",
    "price": 14.74,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-15",
    "price": 14.321,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-16",
    "price": 14.5672,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-19",
    "price": 14.57,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-20",
    "price": 14.37,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-21",
    "price": 14.5123,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-22",
    "price": 14.3193,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-10-23",
    "price": 14.2069,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-09-24",
    "price": 14.5392,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-09-25",
    "price": 14.42,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-09-28",
    "price": 14.36,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-09-29",
    "price": 14.36,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-09-30",
    "price": 14.32,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-02",
    "price": 14.49,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-05",
    "price": 14.659,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-06",
    "price": 14.692,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-07",
    "price": 14.6948,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-08",
    "price": 14.5975,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-09",
    "price": 14.7063,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-12",
    "price": 14.7388,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-13",
    "price": 14.72,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-14",
    "price": 14.67,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-15",
    "price": 14.6143,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-16",
    "price": 14.472,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-19",
    "price": 14.53,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-20",
    "price": 14.53,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-21",
    "price": 14.643,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-22",
    "price": 14.5065,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NX33",
    "date": "2026-10-23",
    "price": 14.4379,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-09-24",
    "price": 29.1,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-09-25",
    "price": 29.25,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-09-28",
    "price": 29.24,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-09-29",
    "price": 29.31,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-09-30",
    "price": 29.08,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-02",
    "price": 28.94,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-05",
    "price": 28.96,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-06",
    "price": 29.1,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-07",
    "price": 28.78,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-08",
    "price": 28.46,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-09",
    "price": 28.67,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-12",
    "price": 28.81,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-13",
    "price": 28.68,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-14",
    "price": 28.78,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-15",
    "price": 28.69,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-16",
    "price": 28.86,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-19",
    "price": 28.57,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-20",
    "price": 28.46,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-21",
    "price": 28.85,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-22",
    "price": 28.3,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-10-23",
    "price": 28.21,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-09-23",
    "price": 2030.9108,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-09-24",
    "price": 2023.18,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-09-25",
    "price": 2023.1774,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-09-28",
    "price": 2010.5,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-09-29",
    "price": 2019.77,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-09-30",
    "price": 2016.21,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-01",
    "price": 2036.31,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-02",
    "price": 2049.66,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-05",
    "price": 2088.277344,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-06",
    "price": 2093.196,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-07",
    "price": 2102.87,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-08",
    "price": 2084.162842,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-09",
    "price": 2099.065,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-12",
    "price": 2101.6707,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-13",
    "price": 2105.105,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-14",
    "price": 2091.616,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-15",
    "price": 2097.3822,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-16",
    "price": 2067.47,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-19",
    "price": 2087.611,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-20",
    "price": 2087.578,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-21",
    "price": 2105.0782,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-22",
    "price": 2080.7676,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-10-23",
    "price": 2074.17,
    "currency": "EUR"
  },
  {
    "isin": "LU0996182563",
    "date": "2026-09-25",
    "price": 434.15,
    "currency": "EUR"
  },
  {
    "isin": "LU0996182563",
    "date": "2026-09-28",
    "price": 432.5,
    "currency": "EUR"
  },
  {
    "isin": "LU0996182563",
    "date": "2026-09-29",
    "price": 432.38,
    "currency": "EUR"
  },
  {
    "isin": "LU0996182563",
    "date": "2026-09-30",
    "price": 431.16,
    "currency": "EUR"
  },
  {
    "isin": "LU0996182563",
    "date": "2026-10-02",
    "price": 436.29,
    "currency": "EUR"
  },
  {
    "isin": "LU0996182563",
    "date": "2026-10-05",
    "price": 441.36,
    "currency": "EUR"
  },
  {
    "isin": "LU0996182563",
    "date": "2026-10-06",
    "price": 442.14,
    "currency": "EUR"
  },
  {
    "isin": "LU0996182563",
    "date": "2026-10-07",
    "price": 442.27,
    "currency": "EUR"
  },
  {
    "isin": "LU0996182563",
    "date": "2026-10-08",
    "price": 439.519989,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-09-23",
    "price": 176.16,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-09-24",
    "price": 175.79,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-09-25",
    "price": 175.63,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-09-28",
    "price": 176.84,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-09-29",
    "price": 175.94,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-09-30",
    "price": 175.22,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-10-01",
    "price": 174.81,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-10-02",
    "price": 173.93,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-10-05",
    "price": 175.65,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-10-06",
    "price": 176.410004,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-10-07",
    "price": 176.89,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-10-08",
    "price": 176.009995,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-10-09",
    "price": 178.37,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-10-12",
    "price": 179.13,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-10-13",
    "price": 180.19,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-10-14",
    "price": 180.65,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-10-15",
    "price": 179.51,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-10-16",
    "price": 181.58,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-10-19",
    "price": 180.91,
    "currency": "EUR"
  },
  {
    "isin": "LU1598719752",
    "date": "2026-10-20",
    "price": 180.91,
    "currency": "EUR"
  },
  {
    "isin": "LU1623762843",
    "date": "2026-09-24",
    "price": 155.78,
    "currency": "EUR"
  },
  {
    "isin": "LU1623762843",
    "date": "2026-09-25",
    "price": 155.74,
    "currency": "EUR"
  },
  {
    "isin": "LU1623762843",
    "date": "2026-09-28",
    "price": 155.17,
    "currency": "EUR"
  },
  {
    "isin": "LU1623762843",
    "date": "2026-09-29",
    "price": 155.16,
    "currency": "EUR"
  },
  {
    "isin": "LU1623762843",
    "date": "2026-10-01",
    "price": 155.1,
    "currency": "EUR"
  },
  {
    "isin": "LU1623762843",
    "date": "2026-10-02",
    "price": 154.85,
    "currency": "EUR"
  },
  {
    "isin": "LU1623762843",
    "date": "2026-10-05",
    "price": 154.79,
    "currency": "EUR"
  },
  {
    "isin": "LU1623762843",
    "date": "2026-10-06",
    "price": 155.34,
    "currency": "EUR"
  },
  {
    "isin": "LU1623762843",
    "date": "2026-10-07",
    "price": 155.27,
    "currency": "EUR"
  },
  {
    "isin": "LU1623762843",
    "date": "2026-10-08",
    "price": 155.229996,
    "currency": "EUR"
  },
  {
    "isin": "LU2145461757",
    "date": "2026-09-25",
    "price": 96.35,
    "currency": "EUR"
  },
  {
    "isin": "LU2145461757",
    "date": "2026-09-28",
    "price": 94.51,
    "currency": "EUR"
  },
  {
    "isin": "LU2145461757",
    "date": "2026-09-29",
    "price": 96.19,
    "currency": "EUR"
  },
  {
    "isin": "LU2145461757",
    "date": "2026-09-30",
    "price": 95.98,
    "currency": "EUR"
  },
  {
    "isin": "LU2145461757",
    "date": "2026-10-01",
    "price": 97.28,
    "currency": "EUR"
  },
  {
    "isin": "LU2145461757",
    "date": "2026-10-02",
    "price": 99.97,
    "currency": "EUR"
  },
  {
    "isin": "LU2145461757",
    "date": "2026-10-05",
    "price": 100.36,
    "currency": "EUR"
  },
  {
    "isin": "LU2145461757",
    "date": "2026-10-06",
    "price": 100.95,
    "currency": "EUR"
  },
  {
    "isin": "LU2145461757",
    "date": "2026-10-07",
    "price": 98.85,
    "currency": "EUR"
  },
  {
    "isin": "LU2145461757",
    "date": "2026-10-08",
    "price": 96.93,
    "currency": "EUR"
  },
  {
    "isin": "LU2145461757",
    "date": "2026-10-09",
    "price": 97.31,
    "currency": "EUR"
  },
  {
    "isin": "TR_TRANSFER",
    "date": "2025-08-01",
    "price": 0.0,
    "currency": "EUR"
  },
  {
    "isin": "TR_TRANSFER",
    "date": "2025-10-29",
    "price": 0.0,
    "currency": "EUR"
  },
  {
    "isin": "TR_TRANSFER",
    "date": "2026-01-15",
    "price": 0.0,
    "currency": "EUR"
  },
  {
    "isin": "TR_TRANSFER",
    "date": "2026-10-07",
    "price": 0.0,
    "currency": "EUR"
  },
  {
    "isin": "LU0171307068",
    "date": "2026-10-26",
    "price": 73.44,
    "currency": "EUR"
  },
  {
    "isin": "LU0171307068",
    "date": "2026-10-27",
    "price": 73.68,
    "currency": "EUR"
  },
  {
    "isin": "LU0171307068",
    "date": "2026-10-28",
    "price": 74.41,
    "currency": "EUR"
  },
  {
    "isin": "ES0000012411",
    "date": "2026-10-26",
    "price": 1.12806,
    "currency": "EUR"
  },
  {
    "isin": "IE0032126645",
    "date": "2026-10-27",
    "price": 84.688,
    "currency": "EUR"
  },
  {
    "isin": "IE0032126645",
    "date": "2026-10-28",
    "price": 84.961,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-26",
    "price": 23.587,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-27",
    "price": 23.587,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-28",
    "price": 23.781269,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-29",
    "price": 23.871,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-10-30",
    "price": 23.870689,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-11-02",
    "price": 23.871,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-11-03",
    "price": 23.37834,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-11-04",
    "price": 23.39571,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-11-05",
    "price": 23.027,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-11-06",
    "price": 23.026739,
    "currency": "EUR"
  },
  {
    "isin": "FR0000989626",
    "date": "2026-10-27",
    "price": 44797.3333,
    "currency": "EUR"
  },
  {
    "isin": "FR0000989626",
    "date": "2026-10-28",
    "price": 44699.2109,
    "currency": "EUR"
  },
  {
    "isin": "FR0000989626",
    "date": "2026-10-29",
    "price": 44702.2383,
    "currency": "EUR"
  },
  {
    "isin": "FR0000989626",
    "date": "2026-11-02",
    "price": 44716.25,
    "currency": "EUR"
  },
  {
    "isin": "IE0032126645",
    "date": "2026-11-11",
    "price": 83.9335,
    "currency": "EUR"
  },
  {
    "isin": "IE0032126645",
    "date": "2026-11-12",
    "price": 83.8676,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-11-12",
    "price": 29.77,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-11-12",
    "price": 14.0517,
    "currency": "EUR"
  },
  {
    "isin": "LU0171307068",
    "date": "2026-11-12",
    "price": 77.37,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-11-12",
    "price": 23.84379,
    "currency": "EUR"
  },
  {
    "isin": "ES0112611001",
    "date": "2026-11-17",
    "price": 344.159664,
    "currency": "EUR"
  },
  {
    "isin": "IE0032126645",
    "date": "2026-11-19",
    "price": 79.9032,
    "currency": "EUR"
  },
  {
    "isin": "IE00B5BMR087",
    "date": "2026-11-20",
    "price": 694.06,
    "currency": "EUR"
  },
  {
    "isin": "IE00B5BMR087",
    "date": "2026-11-23",
    "price": 695.88,
    "currency": "EUR"
  },
  {
    "isin": "CASH_TR_EUR",
    "date": "2026-11-24",
    "price": 1.0,
    "currency": "EUR"
  },
  {
    "isin": "IE00BKSBD942",
    "date": "2026-11-20",
    "price": 79.1334,
    "currency": "EUR"
  },
  {
    "isin": "IE00BKSBD942",
    "date": "2026-11-23",
    "price": 81.192,
    "currency": "EUR"
  },
  {
    "isin": "IE0032126645",
    "date": "2026-11-26",
    "price": 80.0408,
    "currency": "EUR"
  },
  {
    "isin": "IE0032126645",
    "date": "2026-11-27",
    "price": 81.5766,
    "currency": "EUR"
  },
  {
    "isin": "IE0032126645",
    "date": "2026-12-01",
    "price": 83.2675,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-11-25",
    "price": 1939.0984,
    "currency": "EUR"
  },
  {
    "isin": "LU0302296495",
    "date": "2026-11-27",
    "price": 1996.2002,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-11-26",
    "price": 13.3464,
    "currency": "EUR"
  },
  {
    "isin": "IE00BYX5NH74",
    "date": "2026-11-27",
    "price": 13.5942,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-11-26",
    "price": 28.04,
    "currency": "EUR"
  },
  {
    "isin": "LU0261952682",
    "date": "2026-11-27",
    "price": 28.38,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-11-26",
    "price": 12.399,
    "currency": "EUR"
  },
  {
    "isin": "IE000QAZP7L2",
    "date": "2026-11-27",
    "price": 12.7,
    "currency": "EUR"
  },
  {
    "isin": "IE00BKSBD942",
    "date": "2026-11-25",
    "price": 83.348502,
    "currency": "EUR"
  },
  {
    "isin": "IE00BKSBD942",
    "date": "2026-11-27",
    "price": 84.490193,
    "currency": "EUR"
  },
  {
    "isin": "LU1372006947",
    "date": "2026-11-26",
    "price": 37812.37,
    "currency": "EUR"
  },
  {
    "isin": "LU1372006947",
    "date": "2026-11-27",
    "price": 38102.29,
    "currency": "EUR"
  },
  {
    "isin": "ES0146309002",
    "date": "2026-11-26",
    "price": 214.4997,
    "currency": "EUR"
  },
  {
    "isin": "ES0146309002",
    "date": "2026-11-27",
    "price": 217.95,
    "currency": "EUR"
  },
  {
    "isin": "ES0140794001",
    "date": "2026-11-26",
    "price": 14.0984,
    "currency": "EUR"
  },
  {
    "isin": "ES0140794001",
    "date": "2026-11-27",
    "price": 14.108659,
    "currency": "EUR"
  },
  {
    "isin": "LU0840158819",
    "date": "2026-11-26",
    "price": 158.8,
    "currency": "EUR"
  },
  {
    "isin": "LU0840158819",
    "date": "2026-11-27",
    "price": 158.78,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-11-26",
    "price": 22.70484,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-11-27",
    "price": 22.75894,
    "currency": "EUR"
  },
  {
    "isin": "IE0007201266",
    "date": "2026-12-09",
    "price": 375.3488,
    "currency": "EUR"
  },
  {
    "isin": "IE0007201266",
    "date": "2026-12-10",
    "price": 374.4627,
    "currency": "EUR"
  },
  {
    "isin": "IE0032126645",
    "date": "2026-12-10",
    "price": 79.9459,
    "currency": "EUR"
  },
  {
    "isin": "IE0007201266",
    "date": "2026-12-16",
    "price": 359.311,
    "currency": "EUR"
  },
  {
    "isin": "CASH_MYINVESTOR_EUR",
    "date": "2026-12-16",
    "price": 1.0,
    "currency": "EUR"
  },
  {
    "isin": "IE0032126645",
    "date": "2026-12-14",
    "price": 79.561,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-12-07",
    "price": 23.3049,
    "currency": "EUR"
  },
  {
    "isin": "ES0146309002",
    "date": "2026-12-15",
    "price": 216.481574,
    "currency": "EUR"
  },
  {
    "isin": "LU1372006947",
    "date": "2026-12-18",
    "price": 38087.45,
    "currency": "EUR"
  },
  {
    "isin": "ES0146309002",
    "date": "2026-12-16",
    "price": 215.608837,
    "currency": "EUR"
  },
  {
    "isin": "0192#0011",
    "date": "2026-12-23",
    "price": 23.75746,
    "currency": "EUR"
  },
  {
    "isin": "ES0146309002",
    "date": "2026-12-21",
    "price": 219.374145,
    "currency": "EUR"
  },
  {
    "isin": "LU1372006947",
    "date": "2026-12-21",
    "price": 38446.76,
    "currency": "EUR"
  }
]''')

TRANSACTIONS = json.loads(r'''[
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.0,
    "price": 10.0,
    "amount": 30.0,
    "fees": 0.0,
    "date": "2021-10-28",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (1)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.0,
    "price": 10.0,
    "amount": 30.0,
    "fees": 0.0,
    "date": "2021-12-07",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (2)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.0,
    "price": 10.0,
    "amount": 30.0,
    "fees": 0.0,
    "date": "2022-01-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (3)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.195,
    "price": 10.0,
    "amount": 31.95,
    "fees": 0.0,
    "date": "2022-02-07",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (4)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.195,
    "price": 10.0,
    "amount": 31.95,
    "fees": 0.0,
    "date": "2022-03-07",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (5)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.195,
    "price": 10.0,
    "amount": 31.95,
    "fees": 0.0,
    "date": "2022-04-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (6)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.195,
    "price": 10.0,
    "amount": 31.95,
    "fees": 0.0,
    "date": "2022-05-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (7)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.195,
    "price": 10.0,
    "amount": 31.95,
    "fees": 0.0,
    "date": "2022-06-06",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (8)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.195,
    "price": 10.0,
    "amount": 31.95,
    "fees": 0.0,
    "date": "2022-07-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (9)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.195,
    "price": 10.0,
    "amount": 31.95,
    "fees": 0.0,
    "date": "2022-08-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (10)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.195,
    "price": 10.0,
    "amount": 31.95,
    "fees": 0.0,
    "date": "2022-09-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (11)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.195,
    "price": 10.0,
    "amount": 31.95,
    "fees": 0.0,
    "date": "2022-10-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (12)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.195,
    "price": 10.0,
    "amount": 31.95,
    "fees": 0.0,
    "date": "2022-11-07",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (13)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.195,
    "price": 10.0,
    "amount": 31.95,
    "fees": 0.0,
    "date": "2022-12-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (14)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.195,
    "price": 10.0,
    "amount": 31.95,
    "fees": 0.0,
    "date": "2023-01-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (15)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.377,
    "price": 10.0,
    "amount": 33.77,
    "fees": 0.0,
    "date": "2023-02-06",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (16)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.377,
    "price": 10.0,
    "amount": 33.77,
    "fees": 0.0,
    "date": "2023-03-06",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (17)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.377,
    "price": 10.0,
    "amount": 33.77,
    "fees": 0.0,
    "date": "2023-04-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (18)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.377,
    "price": 10.0,
    "amount": 33.77,
    "fees": 0.0,
    "date": "2023-05-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (19)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.377,
    "price": 10.0,
    "amount": 33.77,
    "fees": 0.0,
    "date": "2023-06-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (20)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.377,
    "price": 10.0,
    "amount": 33.77,
    "fees": 0.0,
    "date": "2023-07-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (21)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.377,
    "price": 10.0,
    "amount": 33.77,
    "fees": 0.0,
    "date": "2023-08-07",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (22)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.377,
    "price": 10.0,
    "amount": 33.77,
    "fees": 0.0,
    "date": "2023-09-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (23)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.377,
    "price": 10.0,
    "amount": 33.77,
    "fees": 0.0,
    "date": "2023-10-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (24)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.377,
    "price": 10.0,
    "amount": 33.77,
    "fees": 0.0,
    "date": "2023-11-06",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (25)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.377,
    "price": 10.0,
    "amount": 33.77,
    "fees": 0.0,
    "date": "2023-12-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (26)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 111.9,
    "price": 10.0,
    "amount": 1119.0,
    "fees": 0.0,
    "date": "2023-12-30",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (27)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 16.666,
    "price": 10.0,
    "amount": 166.66,
    "fees": 0.0,
    "date": "2024-01-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (28)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 3.333,
    "price": 10.0,
    "amount": 33.33,
    "fees": 0.0,
    "date": "2024-01-29",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (29)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2024-02-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (30)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2024-03-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (31)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2024-04-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (32)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2024-05-06",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (33)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2024-06-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (34)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2024-07-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (35)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2024-08-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (36)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2024-09-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (37)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2024-10-07",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (38)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2024-11-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (39)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2024-12-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (40)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2025-01-07",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (41)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2025-02-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (42)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2025-03-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (43)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2025-04-07",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (44)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2025-05-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (45)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2025-06-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (46)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2025-07-07",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (47)"
  },
  {
    "user_id": "asier",
    "isin": "TR_TRANSFER",
    "type": "buy",
    "shares": 20000.0,
    "price": 1.0,
    "amount": 20000.0,
    "fees": 0.0,
    "date": "2025-08-01",
    "broker": "trade_republic",
    "notes": "Saldo consolidado Trade Republic"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2025-08-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (48)"
  },
  {
    "user_id": "asier",
    "isin": "LU0996182563",
    "type": "buy",
    "shares": 0.876395,
    "price": 342.3112,
    "amount": 300.0,
    "fees": 0.0,
    "date": "2025-08-28",
    "broker": "bbva",
    "notes": "Aportación inicial (compra cuenta corriente)"
  },
  {
    "user_id": "asier",
    "isin": "LU0996182563",
    "type": "buy",
    "shares": 28.573998,
    "price": 339.4694,
    "amount": 9700.0,
    "fees": 0.0,
    "date": "2025-09-02",
    "broker": "bbva",
    "notes": "Aportación (compra cuenta corriente)"
  },
  {
    "user_id": "asier",
    "isin": "LU0996182563",
    "type": "buy",
    "shares": 29.546095,
    "price": 338.4542,
    "amount": 10000.0,
    "fees": 0.0,
    "date": "2025-09-04",
    "broker": "bbva",
    "notes": "Aportación (compra cuenta corriente)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2025-09-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (49)"
  },
  {
    "user_id": "asier",
    "isin": "LU0996182563",
    "type": "buy",
    "shares": 6.285367,
    "price": 318.1994,
    "amount": 2000.0,
    "fees": 0.0,
    "date": "2025-09-23",
    "broker": "bbva",
    "notes": "Aportación (compra cuenta corriente)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2025-10-06",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (50)"
  },
  {
    "user_id": "asier",
    "isin": "IE000ZYRH0Q7",
    "type": "buy",
    "shares": 1679.74,
    "price": 10.7159,
    "amount": 18000.0,
    "fees": 0.0,
    "date": "2025-10-29",
    "broker": "myinvestor",
    "notes": "Traspaso de Entrada desde Trade Republic"
  },
  {
    "user_id": "asier",
    "isin": "IE000ZYRH0Q7",
    "type": "buy",
    "shares": 186.63,
    "price": 10.7164,
    "amount": 2000.0,
    "fees": 0.0,
    "date": "2025-10-29",
    "broker": "myinvestor",
    "notes": "Traspaso de Entrada desde Trade Republic"
  },
  {
    "user_id": "asier",
    "isin": "TR_TRANSFER",
    "type": "sell",
    "shares": 20000.0,
    "price": 1.0,
    "amount": 20000.0,
    "fees": 0.0,
    "date": "2025-10-29",
    "broker": "trade_republic",
    "notes": "Traspaso de Salida a MyInvestor"
  },
  {
    "user_id": "asier",
    "isin": "IE000ZYRH0Q7",
    "type": "sell",
    "shares": 466.63,
    "price": 10.715,
    "amount": 4999.94,
    "fees": 0.0,
    "date": "2025-11-03",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE000ZYRH0Q7",
    "type": "sell",
    "shares": 466.64,
    "price": 10.715,
    "amount": 5000.05,
    "fees": 0.0,
    "date": "2025-11-03",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2025-11-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (51)"
  },
  {
    "user_id": "asier",
    "isin": "IE000ZYRH0Q7",
    "type": "sell",
    "shares": 233.8,
    "price": 10.692,
    "amount": 2499.79,
    "fees": 0.0,
    "date": "2025-11-06",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NH74",
    "type": "buy",
    "shares": 430.118,
    "price": 11.5996,
    "amount": 4989.2,
    "fees": 0.0,
    "date": "2025-11-06",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE000QAZP7L2",
    "type": "buy",
    "shares": 445.71,
    "price": 11.1941,
    "amount": 4989.31,
    "fees": 0.0,
    "date": "2025-11-06",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE000ZYRH0Q7",
    "type": "sell",
    "shares": 70.04,
    "price": 10.7,
    "amount": 749.43,
    "fees": 0.0,
    "date": "2025-11-11",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE000ZYRH0Q7",
    "type": "sell",
    "shares": 175.1,
    "price": 10.7,
    "amount": 1873.57,
    "fees": 0.0,
    "date": "2025-11-11",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU0261952682",
    "type": "buy",
    "shares": 94.92,
    "price": 26.3517,
    "amount": 2501.3,
    "fees": 0.0,
    "date": "2025-11-11",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE000ZYRH0Q7",
    "type": "sell",
    "shares": 206.3,
    "price": 10.703,
    "amount": 2208.03,
    "fees": 0.0,
    "date": "2025-11-13",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU0261952682",
    "type": "buy",
    "shares": 28.78,
    "price": 25.6727,
    "amount": 738.86,
    "fees": 0.0,
    "date": "2025-11-14",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU0261952682",
    "type": "buy",
    "shares": 71.95,
    "price": 25.6728,
    "amount": 1847.16,
    "fees": 0.0,
    "date": "2025-11-14",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NH74",
    "type": "buy",
    "shares": 189.446,
    "price": 11.3938,
    "amount": 2158.51,
    "fees": 0.0,
    "date": "2025-11-18",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NH74",
    "type": "sell",
    "shares": 17.52,
    "price": 11.4127,
    "amount": 199.95,
    "fees": 0.0,
    "date": "2025-11-20",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE000QAZP7L2",
    "type": "sell",
    "shares": 55.3,
    "price": 10.849,
    "amount": 599.95,
    "fees": 0.0,
    "date": "2025-11-20",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE000ZYRH0Q7",
    "type": "sell",
    "shares": 247.86,
    "price": 10.362,
    "amount": 2568.33,
    "fees": 0.0,
    "date": "2025-11-20",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU0261952682",
    "type": "buy",
    "shares": 30.57,
    "price": 25.1881,
    "amount": 770.0,
    "fees": 0.0,
    "date": "2025-11-21",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "LU0261952682",
    "type": "buy",
    "shares": 9.13,
    "price": 25.1917,
    "amount": 230.0,
    "fees": 0.0,
    "date": "2025-11-22",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NH74",
    "type": "sell",
    "shares": 173.103,
    "price": 11.5538,
    "amount": 2000.0,
    "fees": 0.0,
    "date": "2025-11-24",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE000QAZP7L2",
    "type": "buy",
    "shares": 235.83,
    "price": 10.9292,
    "amount": 2577.44,
    "fees": 0.0,
    "date": "2025-11-24",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU0261952682",
    "type": "buy",
    "shares": 8.03,
    "price": 25.208,
    "amount": 202.42,
    "fees": 0.0,
    "date": "2025-11-24",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU0302296495",
    "type": "buy",
    "shares": 1.199,
    "price": 1597.7231,
    "amount": 1915.67,
    "fees": 0.0,
    "date": "2025-11-25",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU0261952682",
    "type": "buy",
    "shares": 23.01,
    "price": 25.7649,
    "amount": 592.85,
    "fees": 0.0,
    "date": "2025-11-25",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE000QAZP7L2",
    "type": "sell",
    "shares": 155.43,
    "price": 10.707,
    "amount": 1664.19,
    "fees": 0.0,
    "date": "2025-11-25",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU0261952682",
    "type": "sell",
    "shares": 75.45,
    "price": 25.18,
    "amount": 1899.83,
    "fees": 0.0,
    "date": "2025-11-25",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU0302296495",
    "type": "buy",
    "shares": 1.0625,
    "price": 1597.7412,
    "amount": 1697.6,
    "fees": 0.0,
    "date": "2025-11-27",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU0302296495",
    "type": "buy",
    "shares": 1.2748,
    "price": 1597.6153,
    "amount": 2036.64,
    "fees": 0.0,
    "date": "2025-11-27",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2025-12-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (52)"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 1.906,
    "price": 157.3977,
    "amount": 300.0,
    "fees": 0.0,
    "date": "2025-12-16",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 9.215,
    "price": 157.3521,
    "amount": 1450.0,
    "fees": 0.0,
    "date": "2025-12-18",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "LU0261952682",
    "type": "buy",
    "shares": 40.12,
    "price": 26.1715,
    "amount": 1050.0,
    "fees": 0.0,
    "date": "2025-12-18",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NH74",
    "type": "buy",
    "shares": 84.376,
    "price": 11.8517,
    "amount": 1000.0,
    "fees": 0.0,
    "date": "2025-12-18",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "LU0302296495",
    "type": "buy",
    "shares": 0.3154,
    "price": 1585.2885,
    "amount": 500.0,
    "fees": 0.0,
    "date": "2025-12-18",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 1.585,
    "price": 157.7287,
    "amount": 250.0,
    "fees": 0.0,
    "date": "2025-12-23",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "IE000QAZP7L2",
    "type": "buy",
    "shares": 84.32,
    "price": 11.4919,
    "amount": 969.0,
    "fees": 0.0,
    "date": "2025-12-30",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2026-01-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (53)"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 2.356,
    "price": 158.3149,
    "amount": 372.99,
    "fees": 0.0,
    "date": "2026-01-07",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "IE000QAZP7L2",
    "type": "sell",
    "shares": 26.46,
    "price": 11.4811,
    "amount": 303.79,
    "fees": 0.0,
    "date": "2026-01-07",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NH74",
    "type": "sell",
    "shares": 26.392,
    "price": 12.456,
    "amount": 328.74,
    "fees": 0.0,
    "date": "2026-01-07",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 2.034,
    "price": 158.5103,
    "amount": 322.41,
    "fees": 0.0,
    "date": "2026-01-09",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NH74",
    "type": "buy",
    "shares": 2.336,
    "price": 12.8425,
    "amount": 30.0,
    "fees": 0.0,
    "date": "2026-01-12",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 1.927,
    "price": 158.4795,
    "amount": 305.39,
    "fees": 0.0,
    "date": "2026-01-12",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 1.971,
    "price": 158.7265,
    "amount": 312.85,
    "fees": 0.0,
    "date": "2026-01-13",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE000QAZP7L2",
    "type": "sell",
    "shares": 6.31,
    "price": 11.5594,
    "amount": 72.94,
    "fees": 0.0,
    "date": "2026-01-13",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU0261952682",
    "type": "sell",
    "shares": 11.36,
    "price": 27.4903,
    "amount": 312.29,
    "fees": 0.0,
    "date": "2026-01-13",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 0.467,
    "price": 158.8009,
    "amount": 74.16,
    "fees": 0.0,
    "date": "2026-01-15",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 3.145,
    "price": 158.9825,
    "amount": 500.0,
    "fees": 0.0,
    "date": "2026-01-27",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NH74",
    "type": "sell",
    "shares": 3.382,
    "price": 12.7439,
    "amount": 43.1,
    "fees": 0.0,
    "date": "2026-01-27",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NH74",
    "type": "sell",
    "shares": 4.838,
    "price": 12.7429,
    "amount": 61.65,
    "fees": 0.0,
    "date": "2026-01-27",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 0.264,
    "price": 159.2045,
    "amount": 42.03,
    "fees": 0.0,
    "date": "2026-01-29",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 0.377,
    "price": 159.496,
    "amount": 60.13,
    "fees": 0.0,
    "date": "2026-01-29",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 3.141,
    "price": 159.185,
    "amount": 500.0,
    "fees": 0.0,
    "date": "2026-02-02",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2026-02-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (54)"
  },
  {
    "user_id": "asier",
    "isin": "IE000QAZP7L2",
    "type": "sell",
    "shares": 9.82,
    "price": 12.0509,
    "amount": 118.34,
    "fees": 0.0,
    "date": "2026-02-11",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NH74",
    "type": "sell",
    "shares": 19.942,
    "price": 13.5774,
    "amount": 270.76,
    "fees": 0.0,
    "date": "2026-02-11",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NH74",
    "type": "sell",
    "shares": 7.977,
    "price": 13.5778,
    "amount": 108.31,
    "fees": 0.0,
    "date": "2026-02-11",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 0.746,
    "price": 160.0938,
    "amount": 119.43,
    "fees": 0.0,
    "date": "2026-02-16",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 1.676,
    "price": 159.8986,
    "amount": 267.99,
    "fees": 0.0,
    "date": "2026-02-16",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 0.67,
    "price": 160.0,
    "amount": 107.2,
    "fees": 0.0,
    "date": "2026-02-16",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "buy",
    "shares": 6.262,
    "price": 159.6934,
    "amount": 1000.0,
    "fees": 0.0,
    "date": "2026-03-02",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2026-03-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (55)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2026-04-06",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (56)"
  },
  {
    "user_id": "asier",
    "isin": "LU1623762843",
    "type": "sell",
    "shares": 37.742,
    "price": 158.0001,
    "amount": 5963.24,
    "fees": 0.0,
    "date": "2026-04-20",
    "broker": "myinvestor",
    "notes": "Reembolso Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NH74",
    "type": "buy",
    "shares": 3.749,
    "price": 13.3369,
    "amount": 50.0,
    "fees": 0.0,
    "date": "2026-04-23",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "LU0261952682",
    "type": "buy",
    "shares": 1.84,
    "price": 27.1739,
    "amount": 50.0,
    "fees": 0.0,
    "date": "2026-04-23",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "IE000QAZP7L2",
    "type": "buy",
    "shares": 35.09,
    "price": 12.8242,
    "amount": 450.0,
    "fees": 0.0,
    "date": "2026-04-23",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "LU0302296495",
    "type": "buy",
    "shares": 0.3298,
    "price": 1667.6774,
    "amount": 550.0,
    "fees": 0.0,
    "date": "2026-04-23",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NH74",
    "type": "buy",
    "shares": 67.991,
    "price": 13.237,
    "amount": 900.0,
    "fees": 0.0,
    "date": "2026-04-23",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "LU0261952682",
    "type": "buy",
    "shares": 36.87,
    "price": 27.1223,
    "amount": 1000.0,
    "fees": 0.0,
    "date": "2026-04-23",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2026-05-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (57)"
  },
  {
    "user_id": "asier",
    "isin": "LU0996182563",
    "type": "sell",
    "shares": 15.648356,
    "price": 386.9135,
    "amount": 5273.5,
    "fees": 0.0,
    "date": "2026-05-08",
    "broker": "bbva",
    "notes": "Traspaso fondo en contra (a Cobas Lux)"
  },
  {
    "user_id": "asier",
    "isin": "LU1598719752",
    "type": "buy",
    "shares": 34.5975,
    "price": 152.4243,
    "amount": 5273.5,
    "fees": 0.0,
    "date": "2026-05-08",
    "broker": "bbva",
    "notes": "Traspaso fondos a favor (desde Amundi, coste fiscal originario 5.273,50 € de valor 6.054,56 €)"
  },
  {
    "user_id": "asier",
    "isin": "LU0261952682",
    "type": "sell",
    "shares": 35.13,
    "price": 27.0401,
    "amount": 949.92,
    "fees": 0.0,
    "date": "2026-05-18",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU2145461757",
    "type": "buy",
    "shares": 13.172,
    "price": 102.4901,
    "amount": 1350.0,
    "fees": 0.0,
    "date": "2026-05-18",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "LU0302296495",
    "type": "buy",
    "shares": 0.3642,
    "price": 1784.7337,
    "amount": 650.0,
    "fees": 0.0,
    "date": "2026-05-18",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "IE00BM95B621",
    "type": "buy",
    "shares": 23.701,
    "price": 40.3308,
    "amount": 955.88,
    "fees": 0.0,
    "date": "2026-05-19",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NH74",
    "type": "sell",
    "shares": 80.104,
    "price": 13.7321,
    "amount": 1100.0,
    "fees": 0.0,
    "date": "2026-05-22",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU0302296495",
    "type": "sell",
    "shares": 1.0,
    "price": 1798.85,
    "amount": 1798.85,
    "fees": 0.0,
    "date": "2026-05-22",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE00BM95B621",
    "type": "buy",
    "shares": 26.752,
    "price": 42.1505,
    "amount": 1127.61,
    "fees": 0.0,
    "date": "2026-05-26",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE00BM95B621",
    "type": "buy",
    "shares": 43.539,
    "price": 42.0607,
    "amount": 1831.28,
    "fees": 0.0,
    "date": "2026-05-27",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE00BM95B621",
    "type": "sell",
    "shares": 23.724,
    "price": 42.1501,
    "amount": 999.97,
    "fees": 0.0,
    "date": "2026-05-28",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU2145461757",
    "type": "buy",
    "shares": 8.8699,
    "price": 112.7904,
    "amount": 1000.44,
    "fees": 0.0,
    "date": "2026-05-29",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU2145461757",
    "type": "buy",
    "shares": 16.8378,
    "price": 118.7804,
    "amount": 2000.0,
    "fees": 0.0,
    "date": "2026-06-01",
    "broker": "myinvestor",
    "notes": "Suscripción Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2026-06-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (58)"
  },
  {
    "user_id": "asier",
    "isin": "LU2145461757",
    "type": "sell",
    "shares": 18.4206,
    "price": 109.6598,
    "amount": 2020.0,
    "fees": 0.0,
    "date": "2026-06-08",
    "broker": "myinvestor",
    "notes": "Reembolso Fondos de Inversión"
  },
  {
    "user_id": "asier",
    "isin": "IE00BM95B621",
    "type": "sell",
    "shares": 70.268,
    "price": 41.12,
    "amount": 2889.42,
    "fees": 0.0,
    "date": "2026-06-08",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NX33",
    "type": "buy",
    "shares": 0.7326,
    "price": 13.65,
    "amount": 10.0,
    "fees": 0.0,
    "date": "2026-06-08",
    "broker": "bbva",
    "notes": "Aportación (compra cuenta corriente)"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5M476",
    "type": "buy",
    "shares": 1.098,
    "price": 9.1165,
    "amount": 10.01,
    "fees": 0.0,
    "date": "2026-06-08",
    "broker": "bbva",
    "notes": "Aportación (compra cuenta corriente)"
  },
  {
    "user_id": "asier",
    "isin": "IE000ZYRH0Q7",
    "type": "buy",
    "shares": 245.4,
    "price": 11.7543,
    "amount": 2884.5,
    "fees": 0.0,
    "date": "2026-06-10",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE000QAZP7L2",
    "type": "sell",
    "shares": 76.0,
    "price": 13.88,
    "amount": 1054.88,
    "fees": 0.0,
    "date": "2026-06-15",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU2145461757",
    "type": "sell",
    "shares": 20.4591,
    "price": 110.6999,
    "amount": 2264.82,
    "fees": 0.0,
    "date": "2026-06-15",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU0996182563",
    "type": "sell",
    "shares": 33.506306,
    "price": 386.9135,
    "amount": 11291.64,
    "fees": 0.0,
    "date": "2026-06-15",
    "broker": "bbva",
    "notes": "Traspaso fondo en contra (a Fidelity World)"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NX33",
    "type": "buy",
    "shares": 946.279,
    "price": 11.9327,
    "amount": 11291.64,
    "fees": 0.0,
    "date": "2026-06-15",
    "broker": "bbva",
    "notes": "Traspaso fondos a favor (desde Amundi, coste fiscal originario 11.291,64 € de valor 12.964,03 €)"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NX33",
    "type": "buy",
    "shares": 144.16,
    "price": 13.7,
    "amount": 1975.0,
    "fees": 0.0,
    "date": "2026-06-16",
    "broker": "bbva",
    "notes": "Aportación (compra cuenta corriente)"
  },
  {
    "user_id": "asier",
    "isin": "IE000ZYRH0Q7",
    "type": "buy",
    "shares": 189.6,
    "price": 11.9733,
    "amount": 2270.14,
    "fees": 0.0,
    "date": "2026-06-17",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU0996182563",
    "type": "sell",
    "shares": 16.127193,
    "price": 386.9135,
    "amount": 5434.86,
    "fees": 0.0,
    "date": "2026-06-17",
    "broker": "bbva",
    "notes": "Traspaso fondo en contra (a Fidelity Emerging)"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5M476",
    "type": "buy",
    "shares": 680.586,
    "price": 7.9856,
    "amount": 5434.86,
    "fees": 0.0,
    "date": "2026-06-17",
    "broker": "bbva",
    "notes": "Traspaso fondos a favor (desde Amundi, coste fiscal originario 5.434,86 € de valor 6.239,82 €)"
  },
  {
    "user_id": "asier",
    "isin": "IE000ZYRH0Q7",
    "type": "buy",
    "shares": 92.23,
    "price": 11.8684,
    "amount": 1094.62,
    "fees": 0.0,
    "date": "2026-06-18",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE000ZYRH0Q7",
    "type": "sell",
    "shares": 527.23,
    "price": 11.889,
    "amount": 6268.24,
    "fees": 0.0,
    "date": "2026-06-26",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "ES0112611001",
    "type": "buy",
    "shares": 19.197134,
    "price": 327.3624,
    "amount": 6284.42,
    "fees": 0.0,
    "date": "2026-06-30",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU1598719752",
    "type": "sell",
    "shares": 34.5975,
    "price": 152.4243,
    "amount": 5273.5,
    "fees": 0.0,
    "date": "2026-07-03",
    "broker": "bbva",
    "notes": "Traspaso fondo en contra (a Fidelity World)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2026-07-06",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (59)"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NX33",
    "type": "buy",
    "shares": 433.75,
    "price": 12.1579,
    "amount": 5273.5,
    "fees": 0.0,
    "date": "2026-07-09",
    "broker": "bbva",
    "notes": "Traspaso fondos a favor (desde Cobas Lux, coste fiscal originario 5.273,50 € de valor 6.050,82 €)"
  },
  {
    "user_id": "asier",
    "isin": "ES0112611001",
    "type": "buy",
    "shares": 0.345743,
    "price": 337.5918,
    "amount": 116.72,
    "fees": 0.0,
    "date": "2026-07-10",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "LU0261952682",
    "type": "sell",
    "shares": 4.0,
    "price": 29.25,
    "amount": 117.0,
    "fees": 0.0,
    "date": "2026-07-10",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NX33",
    "type": "buy",
    "shares": 289.3404,
    "price": 13.824,
    "amount": 4000.0,
    "fees": 0.0,
    "date": "2026-07-30",
    "broker": "bbva",
    "notes": "Aportación (compra cuenta corriente)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "buy",
    "shares": 20.0,
    "price": 10.0,
    "amount": 200.0,
    "fees": 0.0,
    "date": "2026-08-05",
    "broker": "indexa",
    "notes": "Aportación mensual Kutxabank Baskepensiones (60)"
  },
  {
    "user_id": "asier",
    "isin": "0201G",
    "type": "sell",
    "shares": 836.386,
    "price": 10.0,
    "amount": 8363.86,
    "fees": 0.0,
    "date": "2026-08-17",
    "broker": "indexa",
    "notes": "Traspaso fondo en contra (a Indexa EPSV, valor salida 10.390,13 €)"
  },
  {
    "user_id": "asier",
    "isin": "0192#0011",
    "type": "buy",
    "shares": 447.77,
    "price": 18.6789,
    "amount": 8363.86,
    "fees": 0.0,
    "date": "2026-08-20",
    "broker": "indexa",
    "notes": "Traspaso fondos a favor (desde Kutxabank EPSV, coste fiscal originario 8.363,86 € de valor 10.390,13 €)"
  },
  {
    "user_id": "asier",
    "isin": "0192#0011",
    "type": "buy",
    "shares": 17.690575,
    "price": 23.5526,
    "amount": 416.66,
    "fees": 0.0,
    "date": "2026-09-07",
    "broker": "indexa",
    "notes": "Aportación periódica mensual DCA (416,66 € cada día 7)"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NX33",
    "type": "sell",
    "shares": 425.253,
    "price": 12.429,
    "amount": 5285.47,
    "fees": 0.0,
    "date": "2026-09-17",
    "broker": "bbva",
    "notes": "Traspaso fondo en contra (a Cobas Lux)"
  },
  {
    "user_id": "asier",
    "isin": "LU1598719752",
    "type": "buy",
    "shares": 34.2638,
    "price": 154.258,
    "amount": 5285.63,
    "fees": 0.0,
    "date": "2026-09-24",
    "broker": "bbva",
    "notes": "Traspaso fondos a favor (desde Fidelity World, coste fiscal originario 5.285,63 € de valor 6.042,08 €)"
  },
  {
    "user_id": "asier",
    "isin": "0192#0011",
    "type": "buy",
    "shares": 17.354023,
    "price": 24.00942,
    "amount": 416.66,
    "fees": 0.0,
    "date": "2026-10-06",
    "broker": "indexa",
    "notes": "Aportación periódica mensual DCA (416,66 € cada día 7)"
  },
  {
    "user_id": "asier",
    "isin": "TR_TRANSFER",
    "type": "buy",
    "shares": 2000.0,
    "price": 1.0,
    "amount": 2000.0,
    "fees": 0.0,
    "date": "2026-01-15",
    "broker": "traderepublic",
    "notes": "Aportación a Trade Republic (Pérdida patrimonial 2026)"
  },
  {
    "user_id": "asier",
    "isin": "LU1598719752",
    "type": "sell",
    "shares": 34.2638,
    "price": 180.91,
    "amount": 6198.66,
    "fees": 0.0,
    "date": "2026-10-20",
    "broker": "bbva",
    "notes": "Venta/Reembolso de valores (Retención fiscal: 167,83 €, Líquido: 6.030,83 €, Orden: 3026288535376785)"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5M476",
    "type": "sell",
    "shares": 681.684,
    "price": 8.7389,
    "amount": 5957.17,
    "fees": 0.0,
    "date": "2026-10-21",
    "broker": "bbva",
    "notes": "Traspaso fondo en contra (orden 9026289258665061, ref 0232188581103)"
  },
  {
    "user_id": "asier",
    "isin": "IE00BYX5NX33",
    "type": "sell",
    "shares": 1389.009,
    "price": 14.5065,
    "amount": 20149.66,
    "fees": 0.0,
    "date": "2026-10-22",
    "broker": "bbva",
    "notes": "Traspaso fondo en contra (orden 9026292258674208, ref 0232188583771)"
  },
  {
    "user_id": "asier",
    "isin": "LU0171307068",
    "type": "buy",
    "shares": 4.33,
    "price": 73.44,
    "amount": 318.01,
    "fees": 0.0,
    "date": "2026-10-26",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Externo (desde BBVA, op 1/3 ref 302301198, orden 202610260008255)"
  },
  {
    "user_id": "asier",
    "isin": "LU0171307068",
    "type": "buy",
    "shares": 76.64,
    "price": 73.44,
    "amount": 5628.86,
    "fees": 0.0,
    "date": "2026-10-26",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Externo (desde BBVA, op 2/3 ref 302301200, orden 202610260008255)"
  },
  {
    "user_id": "asier",
    "isin": "LU0171307068",
    "type": "buy",
    "shares": 0.14,
    "price": 73.44,
    "amount": 10.3,
    "fees": 0.0,
    "date": "2026-10-26",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Externo (desde BBVA, op 3/3 ref 302301202, orden 202610260008255)"
  },
  {
    "user_id": "asier",
    "isin": "ES0000012411",
    "type": "buy",
    "shares": 3546.79,
    "price": 1.12806,
    "amount": 4000.99,
    "fees": 1.0,
    "date": "2026-10-26",
    "broker": "traderepublic",
    "notes": "Compra Bono España 5,75% Jul 2032 en Lang & Schwarz (Nominal: 3.546,79 €, Cotización: 111,36%, Cupón corrido: 50,29 €, Comisión: 1,00 €)"
  },
  {
    "user_id": "asier",
    "isin": "IE00B4ND3602",
    "type": "buy",
    "shares": 28.72944,
    "price": 69.61,
    "amount": 2000.86,
    "fees": 1.0,
    "date": "2026-10-27",
    "broker": "traderepublic",
    "notes": "Compra iShares Physical Gold USD (Acc) en Lang & Schwarz (Títulos: 28,72944, Precio: 69,61 €, Comisión: 1,00 €)"
  },
  {
    "user_id": "asier",
    "isin": "IE00B4ND3602",
    "type": "buy",
    "shares": 0.10056,
    "price": 69.61,
    "amount": 8.0,
    "fees": 1.0,
    "date": "2026-10-27",
    "broker": "traderepublic",
    "notes": "Compra iShares Physical Gold USD (Acc) en Lang & Schwarz (Títulos: 0,10056, Precio: 69,61 €, Comisión: 1,00 €)"
  },
  {
    "user_id": "asier",
    "isin": "IE0032126645",
    "type": "buy",
    "shares": 237.92,
    "price": 72.5644,
    "amount": 17264.51,
    "fees": 0.0,
    "date": "2026-10-27",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Externo (desde BBVA, coste fiscal originario 17.264,51 € de valor 20.149,66 €, orden 202610270011696)"
  },
  {
    "user_id": "asier",
    "isin": "LU0171307068",
    "type": "sell",
    "shares": 27.36,
    "price": 73.1099,
    "amount": 2000.29,
    "fees": 0.0,
    "date": "2026-10-26",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno (a Groupama Trésorerie, orden 202610270131144)"
  },
  {
    "user_id": "asier",
    "isin": "FR0000989626",
    "type": "buy",
    "shares": 0.045,
    "price": 44797.3333,
    "amount": 2015.88,
    "fees": 0.0,
    "date": "2026-10-27",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno (desde BGF World Healthscience, ref 202610270131144)"
  },
  {
    "user_id": "asier",
    "isin": "0192#0011",
    "type": "buy",
    "shares": 18.094617,
    "price": 23.02674,
    "amount": 416.66,
    "fees": 0.0,
    "date": "2026-11-06",
    "broker": "indexa",
    "notes": "Aportación periódica mensual DCA (416,66 € cada día 7)"
  },
  {
    "user_id": "asier",
    "isin": "FR0000989626",
    "type": "sell",
    "shares": 0.045,
    "price": 44724.2222,
    "amount": 2012.59,
    "fees": 0.0,
    "date": "2026-11-10",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno (a Vanguard US 500 Stock, orden 20261110001)"
  },
  {
    "user_id": "asier",
    "isin": "IE0032126645",
    "type": "buy",
    "shares": 24.41,
    "price": 82.4274,
    "amount": 2012.59,
    "fees": 0.0,
    "date": "2026-11-10",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno (desde Groupama Trésorerie, orden 20261110001)"
  },
  {
    "user_id": "asier",
    "isin": "LU0171307068",
    "type": "sell",
    "shares": 53.75,
    "price": 75.189953,
    "amount": 4041.46,
    "fees": 0.0,
    "date": "2026-11-11",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno (a Vanguard US 500 Stock, orden 20261111001)"
  },
  {
    "user_id": "asier",
    "isin": "IE0032126645",
    "type": "buy",
    "shares": 49.05,
    "price": 82.3818,
    "amount": 4041.46,
    "fees": 0.0,
    "date": "2026-11-11",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno (desde BGF World Healthscience, orden 20261111001)"
  },
  {
    "user_id": "asier",
    "isin": "IE00B4ND3602",
    "type": "sell",
    "shares": 28.83,
    "price": 68.09,
    "amount": 1963.03,
    "fees": 1.0,
    "date": "2026-11-13",
    "broker": "traderepublic",
    "notes": "Venta a mercado iShares Physical Gold USD (Acc) en Trade Republic a las 21:10 (28,83 títulos a 68,09 €)"
  },
  {
    "user_id": "asier",
    "isin": "US67066G1040",
    "type": "buy",
    "shares": 13.261163,
    "price": 147.82,
    "amount": 1960.27,
    "fees": 1.0,
    "date": "2026-11-13",
    "broker": "traderepublic",
    "notes": "Compra a mercado NVIDIA Corp en Trade Republic a las 21:11 (13,261163 acciones a 147,82 €)"
  },
  {
    "user_id": "asier",
    "isin": "IE0032126645",
    "type": "sell",
    "shares": 48.55,
    "price": 83.8676,
    "amount": 4071.77,
    "fees": 0.0,
    "date": "2026-11-12",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno (a Storm Bond Fund, ref 0232191540323, orden 0232191540323)"
  },
  {
    "user_id": "asier",
    "isin": "LU0840158819",
    "type": "buy",
    "shares": 25.686,
    "price": 158.52,
    "amount": 4071.76,
    "fees": 0.0,
    "date": "2026-11-16",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno (desde Vanguard US 500 Stock, ref 0232191540323, orden 0232191540323, coste fiscal originario 3.635,78 € de valor 4.071,76 €)"
  },
  {
    "user_id": "asier",
    "isin": "IE0032126645",
    "type": "sell",
    "shares": 48.55,
    "price": 83.8676,
    "amount": 4071.77,
    "fees": 0.0,
    "date": "2026-11-12",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno (a Cobas Selection Fund, ref 0232191543110, orden 0232191543110)"
  },
  {
    "user_id": "asier",
    "isin": "LU1372006947",
    "type": "buy",
    "shares": 0.10511,
    "price": 38736.47,
    "amount": 4071.77,
    "fees": 0.0,
    "date": "2026-11-16",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno (desde Vanguard US 500 Stock, ref 0232191543110, orden 0232191543110, coste fiscal originario 3.635,78 € de valor 4.071,77 €)"
  },
  {
    "user_id": "asier",
    "isin": "IE0032126645",
    "type": "sell",
    "shares": 48.55,
    "price": 83.8346,
    "amount": 4070.16,
    "fees": 0.0,
    "date": "2026-11-13",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno (a Horos Value Internacional, ref 0232191543526, orden 0232191543526)"
  },
  {
    "user_id": "asier",
    "isin": "ES0146309002",
    "type": "buy",
    "shares": 18.89993977,
    "price": 215.353067,
    "amount": 4070.16,
    "fees": 0.0,
    "date": "2026-11-18",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno (desde Vanguard US 500 Stock, ref 0232191543526, orden 0232191543526, coste fiscal originario 3.635,78 € de valor 4.070,16 €)"
  },
  {
    "user_id": "asier",
    "isin": "ES0112611001",
    "type": "sell",
    "shares": 19.542877,
    "price": 344.159664,
    "amount": 6725.87,
    "fees": 0.0,
    "date": "2026-11-17",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno (a Vanguard US 500 Stock, ref 0232191543061, orden 0232191543061, valor salida 6.524,09 €)"
  },
  {
    "user_id": "asier",
    "isin": "IE0032126645",
    "type": "buy",
    "shares": 81.64,
    "price": 79.9032,
    "amount": 6524.09,
    "fees": 0.0,
    "date": "2026-11-19",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno (desde Azvalor Internacional, ref 0232191543061, orden 0232191543061, coste fiscal originario 6.401,14 € de valor 6.524,09 €)"
  },
  {
    "user_id": "asier",
    "isin": "US67066G1040",
    "type": "buy",
    "shares": 3.237059,
    "price": 123.18,
    "amount": 399.74,
    "fees": 1.0,
    "date": "2026-11-20",
    "broker": "traderepublic",
    "notes": "Compra a mercado NVIDIA Corp en Trade Republic a las 18:40 (3,237059 acciones a 123,18 €)"
  },
  {
    "user_id": "asier",
    "isin": "IE00B5BMR087",
    "type": "buy",
    "shares": 0.728792,
    "price": 687.7,
    "amount": 501.03,
    "fees": 1.0,
    "date": "2026-11-20",
    "broker": "traderepublic",
    "notes": "Compra a mercado Core S&P 500 USD (Acc) en Trade Republic a las 20:40 (0,728792 títulos a 687,70 €)"
  },
  {
    "user_id": "asier",
    "isin": "US67066G1040",
    "type": "buy",
    "shares": 0.830536,
    "price": 119.2,
    "amount": 100.0,
    "fees": 1.0,
    "date": "2026-11-20",
    "broker": "traderepublic",
    "notes": "Compra a mercado NVIDIA Corp en Trade Republic a las 20:40 (0,830536 acciones a 119,20 €)"
  },
  {
    "user_id": "asier",
    "isin": "IE00B5BMR087",
    "type": "sell",
    "shares": 0.728792,
    "price": 720.04,
    "amount": 523.76,
    "fees": 1.0,
    "date": "2026-11-23",
    "broker": "traderepublic",
    "notes": "Venta a mercado Core S&P 500 USD (Acc) en Trade Republic a las 17:22 (0,728792 títulos a 720,04 €)"
  },
  {
    "user_id": "asier",
    "isin": "US67066G1040",
    "type": "buy",
    "shares": 3.418467,
    "price": 152.68,
    "amount": 522.93,
    "fees": 1.0,
    "date": "2026-11-23",
    "broker": "traderepublic",
    "notes": "Compra a mercado NVIDIA Corp en Trade Republic a las 17:22 (3,418467 acciones a 152,68 €)"
  },
  {
    "user_id": "asier",
    "isin": "IE0032126645",
    "type": "sell",
    "shares": 47.69,
    "price": 81.5614,
    "amount": 3889.66,
    "fees": 0.0,
    "date": "2026-11-17",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno (a Gamma Global FI, ref 0232191857918, orden 0232191857918)"
  },
  {
    "user_id": "asier",
    "isin": "ES0140794001",
    "type": "buy",
    "shares": 276.693344,
    "price": 14.05765655,
    "amount": 3889.66,
    "fees": 0.0,
    "date": "2026-11-20",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno (desde Vanguard US 500 Stock, ref 0232191857918, orden 0232191857918, coste fiscal originario 3.571,40 € de valor 3.889,66 €)"
  },
  {
    "user_id": "asier",
    "isin": "US67066G1040",
    "type": "sell",
    "shares": 20.747225,
    "price": 144.58,
    "amount": 2998.63,
    "fees": 1.0,
    "date": "2026-11-24",
    "broker": "traderepublic",
    "notes": "Venta orden stop NVIDIA Corp en Trade Republic a las 10:54 (20,747225 acciones a 144,58 €, beneficio +15,70 € / +0,53%)"
  },
  {
    "user_id": "asier",
    "isin": "CASH_TR_EUR",
    "type": "buy",
    "shares": 2997.49,
    "price": 1.0,
    "amount": 2997.49,
    "fees": 0.0,
    "date": "2026-11-24",
    "broker": "traderepublic",
    "notes": "Saldo en Cuenta Remunerada Trade Republic (2,50% TIN / pago mensual día 1 tras venta de NVIDIA)"
  },
  {
    "user_id": "asier",
    "isin": "IE0032126645",
    "type": "sell",
    "shares": 48.99,
    "price": 76.9476,
    "amount": 3769.66,
    "fees": 0.0,
    "date": "2026-11-23",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno (a Polar Capital Healthcare Opps, ref 0232192511732, orden 0232192511732, fecha valor 20/11/2026)"
  },
  {
    "user_id": "asier",
    "isin": "IE00BKSBD942",
    "type": "buy",
    "shares": 46.272,
    "price": 81.4674,
    "amount": 3769.66,
    "fees": 0.0,
    "date": "2026-11-24",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno (desde Vanguard US 500 Stock, ref 0232192511732, orden 0232192511732, coste fiscal originario 3.739,24 € de valor 3.769,66 €, 46,272 part. R USD @ 89,08 USD / coste medio MyInvestor 81,26 €)"
  },
  {
    "user_id": "asier",
    "isin": "CASH_TR_EUR",
    "type": "sell",
    "shares": 2997.49,
    "price": 1.0,
    "amount": 2997.49,
    "fees": 0.0,
    "date": "2026-11-25",
    "broker": "traderepublic",
    "notes": "Retirada total a MyInvestor para Disparo 1 Pólvora Seca (orden de compra 3.000,00 € en Vanguard U.S. SP500)"
  },
  {
    "user_id": "asier",
    "isin": "IE0032126645",
    "type": "buy",
    "shares": 36.77,
    "price": 81.5766,
    "amount": 2999.57,
    "fees": 0.0,
    "date": "2026-11-30",
    "broker": "myinvestor",
    "notes": "Suscripción Vanguard U.S. 500 Stock Index EUR (Disparo 1 Pólvora Seca, ref 162332457/739, fecha valor 01/12/2026)"
  },
  {
    "user_id": "asier",
    "isin": "ES0140794001",
    "type": "sell",
    "shares": 276.693344,
    "price": 14.10865163,
    "amount": 3903.77,
    "fees": 0.0,
    "date": "2026-11-30",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno (a Vanguard US 500 Stock, fecha valor 27/11/2026)"
  },
  {
    "user_id": "asier",
    "isin": "IE0032126645",
    "type": "buy",
    "shares": 46.88,
    "price": 83.2675,
    "amount": 3903.77,
    "fees": 0.0,
    "date": "2026-12-02",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno (desde Gamma Global FI, coste fiscal originario 3.571,40 € de valor 3.903,77 €, fecha valor 01/12/2026)"
  },
  {
    "user_id": "asier",
    "isin": "0192#0011",
    "type": "buy",
    "shares": 17.878645,
    "price": 23.3049,
    "amount": 416.66,
    "fees": 0.0,
    "date": "2026-12-07",
    "broker": "indexa",
    "notes": "Aportación periódica mensual DCA (416,66 € cada día 7, fecha operación 10/12/2026)"
  },
  {
    "user_id": "asier",
    "isin": "IE0032126645",
    "type": "sell",
    "shares": 24.59,
    "price": 79.9459,
    "amount": 1965.87,
    "fees": 0.0,
    "date": "2026-12-11",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno (a Vanguard Pacific ex-Japan Stock Index, ref 0232194950112, orden 0232194950112, fecha valor 10/12/2026)"
  },
  {
    "user_id": "asier",
    "isin": "IE0007201266",
    "type": "buy",
    "shares": 5.25,
    "price": 374.4627,
    "amount": 1965.87,
    "fees": 0.0,
    "date": "2026-12-11",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno (desde Vanguard US 500 Stock, ref 0232194950112, orden 0232194950112, coste fiscal originario 1.896,41 € de valor 1.965,87 €, fecha valor 10/12/2026)"
  },
  {
    "user_id": "asier",
    "isin": "IE0007201266",
    "type": "sell",
    "shares": 5.25,
    "price": 359.311,
    "amount": 1886.38,
    "fees": 0.0,
    "date": "2026-12-16",
    "broker": "myinvestor",
    "notes": "Venta/Reembolso I.I.C. Vanguard Pacific ex-Japan Stock Index (ref 163717075/4, fecha valor 17/12/2026, retención destino 28,31 €, líquido neto 1.858,07 €)"
  },
  {
    "user_id": "asier",
    "isin": "CASH_MYINVESTOR_EUR",
    "type": "buy",
    "shares": 1858.07,
    "price": 1.0,
    "amount": 1858.07,
    "fees": 0.0,
    "date": "2026-12-16",
    "broker": "myinvestor",
    "notes": "Liquidez pendiente en MyInvestor tras reembolso Vanguard Pacific ex-Japan (ref 163717075/4, líquido neto tras retención 28,31 €)"
  },
  {
    "user_id": "asier",
    "isin": "IE00BKSBD942",
    "type": "sell",
    "shares": 46.272,
    "price": 84.5429,
    "amount": 3911.97,
    "fees": 0.0,
    "date": "2026-12-14",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno (a Vanguard US 500 Stock, ref 0232195921594, orden 0232195921594, fecha valor 11/12/2026, 46,272 part. R USD @ 91,18 USD = 4.219,08 USD)"
  },
  {
    "user_id": "asier",
    "isin": "IE0032126645",
    "type": "buy",
    "shares": 49.16,
    "price": 79.561,
    "amount": 3911.97,
    "fees": 0.0,
    "date": "2026-12-15",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno (desde Polar Capital Healthcare Opps, ref 0232195921594, orden 0232195921594, coste fiscal originario 3.739,24 € de valor 3.911,97 €, fecha valor 14/12/2026)"
  },
  {
    "user_id": "asier",
    "isin": "0192#0011",
    "type": "buy",
    "shares": 43.973099,
    "price": 22.74118,
    "amount": 1000.0,
    "fees": 0.0,
    "date": "2026-12-16",
    "broker": "indexa",
    "notes": "Aportación extraordinaria (dinero nuevo, fecha operación 17/12/2026)"
  },
  {
    "user_id": "asier",
    "isin": "CASH_MYINVESTOR_EUR",
    "type": "sell",
    "shares": 1858.07,
    "price": 1.0,
    "amount": 1858.07,
    "fees": 0.0,
    "date": "2026-12-17",
    "broker": "myinvestor",
    "notes": "Retirada total a Coinbase para compra de Bitcoin (1.858,07 € liquidez + 275,27 € dinero nuevo = 2.133,34 €)"
  },
  {
    "user_id": "asier",
    "isin": "BTC-EUR",
    "type": "buy",
    "shares": 0.0443,
    "price": 42634.763,
    "amount": 1888.72,
    "fees": 0.0,
    "date": "2026-12-17",
    "broker": "coinbase",
    "notes": "Compra de BTC-EUR en Coinbase Advanced (17/12/2026, +0,0443 BTC)"
  },
  {
    "user_id": "asier",
    "isin": "BTC-EUR",
    "type": "buy",
    "shares": 0.00570065,
    "price": 42910.8961,
    "amount": 244.62,
    "fees": 0.0,
    "date": "2026-12-17",
    "broker": "coinbase",
    "notes": "Compra de BTC-EUR en Coinbase Advanced (17/12/2026, listado +0,00572 BTC, neto ajustado a saldo real 0,05000065 BTC)"
  },
  {
    "user_id": "asier",
    "isin": "ES0146309002",
    "type": "sell",
    "shares": 9.08573889,
    "price": 216.481574269,
    "amount": 1966.9,
    "fees": 0.0,
    "date": "2026-12-16",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno (a Cobas Selection Fund P EUR Acc, ref 0232195921751, orden 0232195921751, fecha valor 15/12/2026)"
  },
  {
    "user_id": "asier",
    "isin": "LU1372006947",
    "type": "buy",
    "shares": 0.05164,
    "price": 38087.45,
    "amount": 1966.9,
    "fees": 0.0,
    "date": "2026-12-21",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno (desde Horos Value Internacional FI, ref 0232195921751, orden 0232195921751, coste fiscal originario 1.747,82 € de valor 1.966,90 €, fecha valor 18/12/2026)"
  },
  {
    "user_id": "asier",
    "isin": "ES0146309002",
    "type": "sell",
    "shares": 4.58392409,
    "price": 215.608837233,
    "amount": 988.33,
    "fees": 0.0,
    "date": "2026-12-17",
    "broker": "myinvestor",
    "notes": "Reembolso por Traspaso Interno (a Cobas Selection Fund P EUR Acc, ref 0232196691320, orden 0232196691320, fecha valor 16/12/2026)"
  },
  {
    "user_id": "asier",
    "isin": "LU1372006947",
    "type": "buy",
    "shares": 0.0257,
    "price": 38446.76,
    "amount": 988.33,
    "fees": 0.0,
    "date": "2026-12-22",
    "broker": "myinvestor",
    "notes": "Suscripción por Traspaso Interno (desde Horos Value Internacional FI, ref 0232196691320, orden 0232196691320, coste fiscal originario 881,81 € de valor 988,33 €, fecha valor 21/12/2026)"
  },
  {
    "user_id": "asier",
    "isin": "ES0146309002",
    "type": "sell",
    "shares": 5.23027679,
    "price": 219.374144915,
    "amount": 1147.39,
    "fees": 0.0,
    "date": "2026-12-21",
    "broker": "myinvestor",
    "notes": "Venta/Reembolso I.I.C. Horos Value Internacional FI - Retirada a efectivo (ref 164107099/1, fecha valor 21/12/2026, retención destino 40,71 €, líquido neto 1.106,68 €)"
  },
  {
    "user_id": "asier",
    "isin": "CASH_MYINVESTOR_EUR",
    "type": "buy",
    "shares": 1106.68,
    "price": 1.0,
    "amount": 1106.68,
    "fees": 0.0,
    "date": "2026-12-21",
    "broker": "myinvestor",
    "notes": "Liquidez pendiente en MyInvestor tras reembolso Horos Value Internacional FI (ref 164107099/1, líquido neto tras retención 40,71 €)"
  },
  {
    "user_id": "asier",
    "isin": "0192#0011",
    "type": "buy",
    "shares": 30.868618,
    "price": 23.75746,
    "amount": 733.36,
    "fees": 0.0,
    "date": "2026-12-23",
    "broker": "indexa",
    "notes": "Aportación automática Indexa EPSV (fecha valor 23/12/2026, fecha operación 24/12/2026)"
  }
]''')
