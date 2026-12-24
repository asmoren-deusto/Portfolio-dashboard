import React, { useState } from 'react'
import { Activity, ArrowLeftRight, BarChart3, Bitcoin, Coins, Droplets, Globe, Landmark, TrendingUp } from 'lucide-react'
import { cn } from '@/lib/utils'

interface CompanyLogoProps {
  ticker?: string
  isin?: string
  name: string
  logoUrl?: string | null
  domain?: string | null
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl'
  className?: string
}

const ISIN_DOMAINS: Record<string, string> = {
  'IE00BYX5NX33': 'fidelity.com',
  'IE00BYX5NH74': 'fidelity.com',
  'LU0261952682': 'fidelity.com',
  'IE00BYX5M476': 'fidelity.com',
  'LU0997587597': 'fidelity.com',
  'LU1372006947': 'cobasam.com',
  'LU1598719752': 'cobasam.com',
  'ES0146309002': 'horosam.com',
  'ES0112611001': 'azvalor.com',
  'LU0302296495': 'dnb.no',
  'IE000QAZP7L2': 'ishares.com',
  'IE000ZYRH0Q7': 'ishares.com',
  '0192#0011': 'indexacapital.com',
  '0201G': 'kutxabank.es',
  'LU0996182563': 'amundi.es',
  'LU2145461757': 'robeco.com',
  'IE00BM95B621': 'polarcapital.co.uk',
  'IE00BKSBD942': 'polarcapital.co.uk',
  'LU1623762843': 'carmignac.es',
  'LU0171307068': 'blackrock.com',
  'LU0122379958': 'blackrock.com',
  'ES0000012411': 'tesoro.es',
  'CASH_TR_EUR': 'traderepublic.com',
  'CASH_MYINVESTOR_EUR': 'myinvestor.es',
  'BTC-EUR': 'bitcoin.org',
  'IE00B4ND3602': 'ishares.com',
  'IE00B5BMR087': 'ishares.com',
  'IE0032126645': 'vanguard.com',
  'IE0007201266': 'vanguard.com',
  'FR0000989626': 'groupama-am.com',
  'LU0840158819': 'stormcapital.no',
  'ES0140794001': 'singularbank.es',
  // Stocks & Look-Through holdings
  'US67066G1040': 'nvidia.com',
  'US5949181045': 'microsoft.com',
  'US0231351067': 'amazon.com',
  'US02079K3059': 'google.com',
  'US02079K1079': 'google.com',
  'US11135F1012': 'broadcom.com',
  'US8740391003': 'tsmc.com',
  'US30303M1027': 'meta.com',
  'NL0010273215': 'asml.com',
  'US92826C8394': 'visa.com',
  'DE0007164600': 'sap.com',
  'US0378331005': 'apple.com',
  'US88160R1014': 'tesla.com',
  'US5324571083': 'lilly.com',
  'US0846707026': 'berkshirehathaway.com',
  'US46625H1005': 'jpmorganchase.com',
  'KR7005930003': 'samsung.com',
  'KYG875721634': 'tencent.com',
  'JP3633400001': 'toyota.com',
  'FR0000121014': 'lvmh.com',
  'FR0000120271': 'totalenergies.com',
  'DK0062498333': 'novonordisk.com',
  'JP3435000009': 'sony.com',
  'DE0007236101': 'siemens.com',
  'US68389X1054': 'oracle.com',
  'US17275R1023': 'cisco.com',
  // Holdings look-through
  'ES0113900J37': 'santander.com',
  'CA0679011084': 'barrick.com',
  'US0393801008': 'archrsc.com',
  'CA7402091015': 'prairiesky.com',
  'BRVALEACNOR0': 'vale.com',
  'US20854P1093': 'consolenergy.com',
  'US01609W1027': 'alibabagroup.com',
  'INE002A01018': 'ril.com',
  'JP3902900004': 'mufg.jp',
  'JP3236200006': 'keyence.com',
  'JP3571400005': 'tel.com',
  'US7960502018': 'samsung.com',
}

const TICKER_DOMAINS: Record<string, string> = {
  NVDA: 'nvidia.com',
  SXR8: 'ishares.com',
  'SXR8.DE': 'ishares.com',
  MSFT: 'microsoft.com',
  AMZN: 'amazon.com',
  GOOGL: 'google.com',
  GOOG: 'google.com',
  AVGO: 'broadcom.com',
  TSM: 'tsmc.com',
  META: 'meta.com',
  ASML: 'asml.com',
  V: 'visa.com',
  SAP: 'sap.com',
  AAPL: 'apple.com',
  TSLA: 'tesla.com',
  LLY: 'lilly.com',
  'BRK.B': 'berkshirehathaway.com',
  BRKB: 'berkshirehathaway.com',
  JPM: 'jpmorganchase.com',
  '005930': 'samsung.com',
  SMSN: 'samsung.com',
  'SMSN.IL': 'samsung.com',
  '0700': 'tencent.com',
  TCEHY: 'tencent.com',
  '7203': 'toyota.com',
  '7203.T': 'toyota.com',
  TM: 'toyota.com',
  MC: 'lvmh.com',
  'MC.PA': 'lvmh.com',
  TTE: 'totalenergies.com',
  'NOVO-B': 'novonordisk.com',
  NVO: 'novonordisk.com',
  '6758': 'sony.com',
  '6758.T': 'sony.com',
  SONY: 'sony.com',
  SIE: 'siemens.com',
  'SIE.DE': 'siemens.com',
  ORCL: 'oracle.com',
  CSCO: 'cisco.com',
  SAN: 'santander.com',
  'SAN.MC': 'santander.com',
  GOLD: 'barrick.com',
  ARCH: 'archrsc.com',
  PSK: 'prairiesky.com',
  'PSK.TO': 'prairiesky.com',
  VALE: 'vale.com',
  CEIX: 'consolenergy.com',
  BABA: 'alibabagroup.com',
  '9988': 'alibabagroup.com',
  RELIANCE: 'ril.com',
  '8306.T': 'mufg.jp',
  '8306': 'mufg.jp',
  MUFG: 'mufg.jp',
  '6861.T': 'keyence.com',
  '6861': 'keyence.com',
  KEYENCE: 'keyence.com',
  '8035.T': 'tel.com',
  '8035': 'tel.com',
}

function getMarketIcon(ticker?: string): React.ReactNode {
  switch (ticker) {
    case '^GSPC':
    case 'ES=F':
    case 'SPY':
    case 'VOO':
    case 'IVV':
    case 'SXR8':
    case 'SXR8.DE':
      return <TrendingUp className="w-full h-full p-0.5 text-blue-600 dark:text-blue-400" />
    case '^IXIC':
    case 'NQ=F':
    case 'XLK':
    case 'QQQ':
      return <BarChart3 className="w-full h-full p-0.5 text-cyan-600 dark:text-cyan-400" />
    case 'URTH':
    case 'ACWI':
    case 'EEM':
      return <Globe className="w-full h-full p-0.5 text-teal-600 dark:text-teal-400" />
    case '^IBEX':
    case '^STOXX50E':
    case 'FEZ':
    case 'EXW1.DE':
    case 'MEUD.PA':
    case '^N225':
    case 'EWJ':
    case 'NIY=F':
      return <Landmark className="w-full h-full p-0.5 text-indigo-600 dark:text-indigo-400" />
    case 'COWZ':
    case 'EFV':
    case 'AVDV':
    case 'DFIV':
    case 'GCOW':
      return <TrendingUp className="w-full h-full p-0.5 text-emerald-600 dark:text-emerald-400" />
    case 'IXJ':
      return <Activity className="w-full h-full p-0.5 text-rose-500 dark:text-rose-400" />
    case 'BWX':
    case 'ZN=F':
    case 'HYG':
    case 'SHYG':
    case 'IGSB':
    case 'SJNK':
    case 'LQD':
      return <Landmark className="w-full h-full p-0.5 text-amber-600 dark:text-amber-400" />
    case 'ICLN':
    case 'QCLN':
      return <Droplets className="w-full h-full p-0.5 text-emerald-500 dark:text-emerald-400" />
    case 'GC=F':
    case 'IAU':
    case 'GLD':
    case 'PPFB.DE':
    case '4GLD.DE':
      return <Coins className="w-full h-full p-0.5 text-amber-500 dark:text-amber-400" />
    case 'SI=F':
      return <Coins className="w-full h-full p-0.5 text-slate-400 dark:text-slate-300" />
    case 'BZ=F':
    case 'CL=F':
      return <Droplets className="w-full h-full p-0.5 text-sky-600 dark:text-sky-400" />
    case 'BTC-EUR':
      return <Bitcoin className="w-full h-full p-0.5 text-orange-500" />
    case 'EURUSD=X':
    case 'EURJPY=X':
      return <ArrowLeftRight className="w-full h-full p-0.5 text-emerald-600 dark:text-emerald-400" />
    default:
      return null
  }
}

// Generate consistent, sophisticated gradient based on ticker letters
function getAvatarGradient(str: string): string {
  const gradients = [
    'from-blue-600 via-indigo-600 to-violet-700',
    'from-emerald-500 via-teal-600 to-cyan-700',
    'from-violet-600 via-purple-600 to-fuchsia-800',
    'from-amber-500 via-orange-600 to-rose-700',
    'from-rose-500 via-pink-600 to-purple-700',
    'from-cyan-500 via-sky-600 to-blue-700',
    'from-indigo-600 via-blue-600 to-sky-700',
  ]
  let hash = 0
  for (let i = 0; i < str.length; i++) {
    hash = str.charCodeAt(i) + ((hash << 5) - hash)
  }
  const index = Math.abs(hash) % gradients.length
  return gradients[index]
}

export const SpanishBondLogo: React.FC<{ sizeClasses: string; className?: string; title?: string }> = ({
  sizeClasses,
  className = '',
  title = 'España - Deuda Pública',
}) => {
  return (
    <div
      className={`${sizeClasses} rounded-full flex items-center justify-center shrink-0 border border-amber-500/40 shadow-xs overflow-hidden select-none relative ${className}`}
      title={title}
    >
      <svg viewBox="0 0 32 32" className="w-full h-full" xmlns="http://www.w3.org/2000/svg">
        {/* Spanish Flag: 25% red, 50% yellow, 25% red */}
        <rect width="32" height="8" fill="#AA151B" />
        <rect y="8" width="32" height="16" fill="#F1BF00" />
        <rect y="24" width="32" height="8" fill="#AA151B" />
        {/* Royal Crown / Sovereign Coat of Arms emblem */}
        <g transform="translate(16, 16) scale(0.92)">
          <circle r="7.2" fill="#FFFFFF" fillOpacity="0.25" />
          <path
            d="M-5.5 -2.5 L-4 -4.5 L-2.5 -2.5 L0 -5 L2.5 -2.5 L4 -4.5 L5.5 -2.5 L4.5 3.5 C4.5 5.5 0 6.5 0 6.5 C0 6.5 -4.5 5.5 -4.5 3.5 Z"
            fill="#8B1015"
            stroke="#F1BF00"
            strokeWidth="0.8"
            strokeLinejoin="round"
          />
          <line x1="0" y1="-1" x2="0" y2="3.2" stroke="#F1BF00" strokeWidth="0.9" />
          <line x1="-2.2" y1="1" x2="2.2" y2="1" stroke="#F1BF00" strokeWidth="0.9" />
          <circle cx="-4" cy="-4.8" r="0.6" fill="#FFFFFF" />
          <circle cx="0" cy="-5.3" r="0.6" fill="#FFFFFF" />
          <circle cx="4" cy="-4.8" r="0.6" fill="#FFFFFF" />
        </g>
      </svg>
    </div>
  )
}

export const BlackRockLogo: React.FC<{ sizeClasses: string; className?: string; title?: string }> = ({
  sizeClasses,
  className = '',
  title = 'BlackRock',
}) => {
  return (
    <div
      className={`${sizeClasses} rounded-full bg-[#111111] flex items-center justify-center shrink-0 border border-white/20 shadow-xs overflow-hidden select-none ${className}`}
      title={title}
    >
      <svg viewBox="0 0 32 32" className="w-[92%] h-[92%]" fill="none" xmlns="http://www.w3.org/2000/svg">
        <text
          x="16"
          y="20.5"
          textAnchor="middle"
          fontFamily="system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"
          fontWeight="900"
          fontSize="11.5"
          letterSpacing="0.8"
          fill="#FFFFFF"
        >
          BLK
        </text>
        {/* BlackRock signature warm amber brand stripe */}
        <rect x="7" y="23.5" width="18" height="2" rx="1" fill="#F59E0B" />
      </svg>
    </div>
  )
}

export const ISharesLogo: React.FC<{ sizeClasses: string; className?: string; title?: string }> = ({
  sizeClasses,
  className = '',
  title = 'iShares by BlackRock',
}) => {
  return (
    <div
      className={`${sizeClasses} rounded-full bg-black flex items-center justify-center shrink-0 border border-white/20 shadow-xs overflow-hidden select-none ${className}`}
      title={title}
    >
      <svg viewBox="0 0 64 64" className="w-full h-full" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="isharesBg" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#1A1A1A" />
            <stop offset="100%" stopColor="#000000" />
          </linearGradient>
        </defs>
        <circle cx="32" cy="32" r="32" fill="url(#isharesBg)" />
        {/* Crisp vector "i" with signature iShares crimson dot */}
        <circle cx="19.5" cy="19.5" r="3.6" fill="#FF3B30" />
        <rect x="16.5" y="26.5" width="6" height="20.5" rx="1.6" fill="#FFFFFF" />
        {/* Crisp vector "S" */}
        <path
          d="M46.8 23.2c-1.8-2.4-5-3.9-9.2-3.9-5.8 0-9.9 3.1-9.9 7.8 0 4.9 3.9 6.8 9.2 7.9 4.2.8 5.8 1.8 5.8 3.6 0 2-2.2 3.3-5.6 3.3-3.1 0-5.8-1.2-7.4-3.3l-3.4 3.4c2.3 2.9 6.2 4.6 10.9 4.6 6.4 0 10.8-3.2 10.8-8.2 0-5-3.7-6.9-9.4-8.1-4-.8-5.7-1.7-5.7-3.5 0-1.8 1.9-3 5-3 2.7 0 4.9 1 6.3 2.6l2.6-3.2z"
          fill="#FFFFFF"
        />
        {/* Subtle BlackRock amber base accent */}
        <rect x="16.5" y="50.5" width="31" height="2" rx="1" fill="#F59E0B" fillOpacity="0.85" />
      </svg>
    </div>
  )
}

export const AzvalorLogo: React.FC<{ sizeClasses: string; className?: string; title?: string }> = ({
  sizeClasses,
  className = '',
  title = 'Azvalor Asset Management',
}) => {
  return (
    <div
      className={`${sizeClasses} rounded-full bg-[#0b2144] flex items-center justify-center shrink-0 border border-blue-400/30 shadow-xs overflow-hidden select-none ${className}`}
      title={title}
    >
      <svg viewBox="0 0 32 32" className="w-[94%] h-[94%]" fill="none" xmlns="http://www.w3.org/2000/svg">
        <text
          x="16"
          y="22.5"
          textAnchor="middle"
          fontFamily="system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"
          fontWeight="700"
          fontSize="18"
          letterSpacing="-0.6"
          fill="#FFFFFF"
        >
          az<tspan fill="#38BDF8" fontWeight="700">V</tspan>
        </text>
      </svg>
    </div>
  )
}

export const CobasLogo: React.FC<{ sizeClasses: string; className?: string; title?: string }> = ({
  sizeClasses,
  className = '',
  title = 'Cobas Asset Management',
}) => {
  return (
    <div
      className={`${sizeClasses} rounded-full bg-[#681421] flex items-center justify-center shrink-0 border border-rose-200/35 shadow-xs overflow-hidden select-none ${className}`}
      title={title}
    >
      <svg viewBox="0 0 64 64" className="w-full h-full" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="cobasBg" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#851C2D" />
            <stop offset="100%" stopColor="#520D18" />
          </linearGradient>
        </defs>
        <circle cx="32" cy="32" r="32" fill="url(#cobasBg)" />
        <circle cx="32" cy="32" r="27" fill="none" stroke="#FFFFFF" strokeOpacity="0.18" strokeWidth="1.2" />
        {/* High-precision geometric serif "C" monogram centered optically */}
        <path
          d="M44.5 22.8c-2.6-3.4-6.9-5.6-12.1-5.6-9.1 0-15.6 6.5-15.6 14.8 0 8.3 6.5 14.8 15.6 14.8 5.4 0 9.8-2.3 12.3-5.9l-4.1-3.1c-1.8 2.4-4.7 3.9-8.1 3.9-6 0-10.2-4.1-10.2-9.7 0-5.6 4.2-9.7 10.2-9.7 3.3 0 6.1 1.4 7.9 3.6l4.1-3.1z"
          fill="#FFFFFF"
        />
        <rect x="29.5" y="48.5" width="5" height="2" rx="1" fill="#F1C27D" fillOpacity="0.85" />
      </svg>
    </div>
  )
}

export const StormCapitalLogo: React.FC<{ sizeClasses: string; className?: string; title?: string }> = ({
  sizeClasses,
  className = '',
  title = 'Storm Capital Management',
}) => {
  return (
    <div
      className={`${sizeClasses} rounded-full flex items-center justify-center shrink-0 border border-amber-500/35 shadow-xs overflow-hidden select-none ${className}`}
      title={title}
    >
      <svg viewBox="0 0 64 64" className="w-full h-full" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="stormBg" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#1B2A4A" />
            <stop offset="100%" stopColor="#0D1628" />
          </linearGradient>
          <linearGradient id="stormWave" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#F5B942" />
            <stop offset="100%" stopColor="#D98A1C" />
          </linearGradient>
        </defs>
        <circle cx="32" cy="32" r="32" fill="url(#stormBg)" />
        {/* Stylized Nordic storm/wave "S" emblem */}
        <path
          d="M42.8 22.4c-1.9-2.8-5.4-4.4-10.3-4.4-6.3 0-11 3.3-11 8.4 0 5.3 4.5 7.4 10.6 8.6 4.7.9 6.6 2 6.6 4.2 0 2.3-2.5 3.8-6.4 3.8-3.6 0-6.6-1.4-8.4-3.7l-3.6 3.5c2.4 3.1 6.7 5 12 5 7 0 11.8-3.5 11.8-8.9 0-5.4-4.2-7.5-10.7-8.8-4.5-.9-6.5-1.9-6.5-4 0-2 2.2-3.4 5.6-3.4 3.1 0 5.6 1.1 7.1 2.9l3.2-3.2z"
          fill="#FFFFFF"
        />
        <path d="M16 47.5 Q24 43 32 47.5 T48 47.5" fill="none" stroke="url(#stormWave)" strokeWidth="3.2" strokeLinecap="round" />
      </svg>
    </div>
  )
}

export const BitcoinLogo: React.FC<{ sizeClasses: string; className?: string; title?: string }> = ({
  sizeClasses,
  className = '',
  title = 'Bitcoin (BTC)',
}) => {
  return (
    <div
      className={`${sizeClasses} rounded-full flex items-center justify-center shrink-0 border border-orange-300/40 shadow-xs overflow-hidden select-none ${className}`}
      title={title}
    >
      <svg viewBox="0 0 64 64" className="w-full h-full" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="btcOrange" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#FFA93A" />
            <stop offset="100%" stopColor="#E67A00" />
          </linearGradient>
        </defs>
        <circle cx="32" cy="32" r="32" fill="url(#btcOrange)" />
        {/* Official Bitcoin tilted B glyph */}
        <path
          fill="#FFFFFF"
          transform="translate(32 32) rotate(14) translate(-32 -32)"
          d="M44.3 27.6c.6-4.1-2.5-6.3-6.8-7.8l1.4-5.6-3.4-.8-1.4 5.4c-.9-.2-1.8-.4-2.7-.6l1.4-5.5-3.4-.8-1.4 5.6c-.7-.2-1.5-.3-2.2-.5l0 0-4.7-1.2-.9 3.6s2.5.6 2.5.6c1.4.3 1.6 1.3 1.6 2l-1.6 6.4c.1 0 .2.1.3.1l-.3-.1-2.2 8.9c-.2.4-.6 1-1.6.8 0 0-2.5-.6-2.5-.6l-1.7 3.9 4.4 1.1c.8.2 1.6.4 2.4.6l-1.4 5.7 3.4.8 1.4-5.6c.9.2 1.8.5 2.7.7l-1.4 5.5 3.4.8 1.4-5.6c5.8 1.1 10.2.7 12-4.6 1.5-4.2-.1-6.7-3.1-8.3 2.2-.5 3.9-2 4.3-5zm-7.7 10.8c-1.1 4.2-8.2 1.9-10.5 1.4l1.9-7.5c2.3.6 9.7 1.7 8.6 6.1zm1-10.9c-1 3.9-6.9 1.9-8.9 1.4l1.7-6.8c1.9.5 8.2 1.4 7.2 5.4z"
        />
      </svg>
    </div>
  )
}

export const GroupamaLogo: React.FC<{ sizeClasses: string; className?: string; title?: string }> = ({
  sizeClasses,
  className = '',
  title = 'Groupama Asset Management',
}) => {
  return (
    <div
      className={`${sizeClasses} rounded-full bg-[#2A6654] flex items-center justify-center shrink-0 border border-emerald-400/30 shadow-xs overflow-hidden select-none ${className}`}
      title={title}
    >
      <svg viewBox="4 4 40 40" className="w-full h-full" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M4 4h40v40H4z" fill="#2A6654" />
        <path
          d="m28.4 27.2 7.7 2.7c.5-.8.9-1.7 1.1-2.7h-8.8zm6.5 4.5-9-4.5 6.3 7c.9-.8 1.9-1.6 2.7-2.5zm-10.4-4.5 1.7 9.6c1.1-.3 2.3-.7 3.3-1.1l-5-8.5zM23 37.3l.6-10.1-4.5 9.8c1 .2 2 .3 3 .3h.9zm-7.1-1.4 6.5-8.7-9.9 6c.9 1.1 2 2 3.4 2.7zm-5.3-8.7c-.1 1.2 0 2.4.4 3.4l9.5-3.4h-9.9z"
          fill="#C4D600"
        />
        <path
          d="m19.1 25.7.7-1.5h2.8l.9 1.5zm6.1-.9 1.2-1.5h2.8l1.2 1.5zm-2.5-.6 1.4-4.2 1.4 4.2z"
          fill="#FFFFFF"
        />
        <path
          d="M36.9 10.4c-1.8-.1-3.4-.2-5.5-.1-5 .2-9.6 2-13.4 5-3.6 2.9-6.1 6.4-7 10.4h.2c1.7-5.4 6.6-9.6 13.6-10.8 2.2-.3 5.2-.2 7.3.2l4.8-4.7z"
          fill="#CB521C"
        />
      </svg>
    </div>
  )
}

export const CompanyLogo: React.FC<CompanyLogoProps> = React.memo(({
  ticker,
  isin,
  name,
  logoUrl,
  domain,
  size = 'md',
  className = '',
}) => {
  // Step 0: logoUrl or Google favicon 128px
  // Step 1: Unavatar
  // Step 2: DuckDuckGo
  // Step 3: Initials fallback
  const [attempt, setAttempt] = useState<number>(0)
  const [loaded, setLoaded] = useState<boolean>(false)

  const sizeClasses = {
    xs: 'w-[22px] h-[22px] text-[9.5px] font-bold',
    sm: 'w-[26px] h-[26px] text-[11px] font-bold',
    md: 'w-[34px] h-[34px] text-xs font-bold',
    lg: 'w-[42px] h-[42px] text-sm font-bold',
    xl: 'w-[50px] h-[50px] text-base font-bold',
  }[size]

  let targetDomain = domain
  if (!targetDomain && isin && ISIN_DOMAINS[isin]) {
    targetDomain = ISIN_DOMAINS[isin]
  }
  if (!targetDomain && ticker && TICKER_DOMAINS[ticker.toUpperCase()]) {
    targetDomain = TICKER_DOMAINS[ticker.toUpperCase()]
  }
  if (!targetDomain) {
    const nl = (name || '').toLowerCase()
    if (nl.includes('indexa')) targetDomain = 'indexacapital.com'
    else if (nl.includes('cobas')) targetDomain = 'cobasam.com'
    else if (nl.includes('horos')) targetDomain = 'horosam.com'
    else if (nl.includes('azvalor')) targetDomain = 'azvalor.com'
    else if (nl.includes('fidelity')) targetDomain = 'fidelity.com'
    else if (nl.includes('blackrock') || nl.includes('bgf') || nl.includes('healthscience')) targetDomain = 'blackrock.com'
    else if (nl.includes('ishares')) targetDomain = 'ishares.com'
    else if (nl.includes('vanguard')) targetDomain = 'vanguard.com'
    else if (nl.includes('robeco')) targetDomain = 'robeco.com'
    else if (nl.includes('polar')) targetDomain = 'polarcapital.co.uk'
    else if (nl.includes('dnb')) targetDomain = 'dnb.no'
    else if (nl.includes('amundi')) targetDomain = 'amundi.es'
    else if (nl.includes('carmignac')) targetDomain = 'carmignac.es'
    else if (nl.includes('storm')) targetDomain = 'stormcapital.no'
    else if (nl.includes('gamma') || nl.includes('singular')) targetDomain = 'singularbank.es'
    else if (nl.includes('kutxabank') || nl.includes('baskepensiones')) targetDomain = 'kutxabank.es'
    else if (nl.includes('bbva')) targetDomain = 'bbva.es'
    else if (nl.includes('myinvestor')) targetDomain = 'myinvestor.es'
    else if (nl.includes('españa') || nl.includes('bono')) targetDomain = 'tesoro.es'
    else if (nl.includes('nvidia')) targetDomain = 'nvidia.com'
    else if (nl.includes('microsoft')) targetDomain = 'microsoft.com'
    else if (nl.includes('amazon')) targetDomain = 'amazon.com'
    else if (nl.includes('alphabet') || nl.includes('google')) targetDomain = 'google.com'
    else if (nl.includes('broadcom')) targetDomain = 'broadcom.com'
    else if (nl.includes('taiwan semiconductor') || nl.includes('tsmc')) targetDomain = 'tsmc.com'
    else if (nl.includes('meta platforms') || nl.includes('facebook')) targetDomain = 'meta.com'
    else if (nl.includes('asml')) targetDomain = 'asml.com'
    else if (nl.includes('visa')) targetDomain = 'visa.com'
    else if (nl.includes('sap')) targetDomain = 'sap.com'
    else if (nl.includes('apple')) targetDomain = 'apple.com'
    else if (nl.includes('lilly')) targetDomain = 'lilly.com'
    else if (nl.includes('berkshire')) targetDomain = 'berkshirehathaway.com'
    else if (nl.includes('jpmorgan')) targetDomain = 'jpmorganchase.com'
    else if (nl.includes('samsung')) targetDomain = 'samsung.com'
    else if (nl.includes('tencent')) targetDomain = 'tencent.com'
    else if (nl.includes('toyota')) targetDomain = 'toyota.com'
    else if (nl.includes('lvmh') || nl.includes('louis vuitton')) targetDomain = 'lvmh.com'
    else if (nl.includes('totalenergies')) targetDomain = 'totalenergies.com'
    else if (nl.includes('novo nordisk')) targetDomain = 'novonordisk.com'
    else if (nl.includes('sony')) targetDomain = 'sony.com'
    else if (nl.includes('siemens')) targetDomain = 'siemens.com'
    else if (nl.includes('oracle')) targetDomain = 'oracle.com'
    else if (nl.includes('cisco')) targetDomain = 'cisco.com'
    else if (nl.includes('santander')) targetDomain = 'santander.com'
    else if (nl.includes('barrick')) targetDomain = 'barrick.com'
    else if (nl.includes('arch resources') || nl.includes('arch coal')) targetDomain = 'archrsc.com'
    else if (nl.includes('prairiesky')) targetDomain = 'prairiesky.com'
    else if (nl.includes('vale')) targetDomain = 'vale.com'
    else if (nl.includes('consol energy') || nl.includes('consol')) targetDomain = 'consolenergy.com'
    else if (nl.includes('alibaba')) targetDomain = 'alibabagroup.com'
    else if (nl.includes('reliance')) targetDomain = 'ril.com'
    else if (nl.includes('mitsubishi ufj') || nl.includes('mufg')) targetDomain = 'mufg.jp'
    else if (nl.includes('keyence')) targetDomain = 'keyence.com'
    else if (nl.includes('tokyo electron')) targetDomain = 'tel.com'
  }
  const cleanDomain = targetDomain?.replace(/^https?:\/\//, '').replace(/\/.*$/, '')

  const isSpanishBond =
    Boolean(isin && isin === 'ES0000012411') ||
    Boolean(ticker && ticker === 'FIJO') ||
    (name || '').toLowerCase().includes('españa gobierno') ||
    (name || '').toLowerCase().includes('bonos gobierno') ||
    (name || '').toLowerCase().includes('bonos gob. españa') ||
    (name || '').toLowerCase().includes('bonos y obligaciones del estado') ||
    (name || '').toLowerCase().includes('bono español') ||
    (name || '').toLowerCase().includes('precio fijo')

  const isBlackRock =
    Boolean(isin && isin === 'LU0171307068') ||
    (((name || '').toLowerCase().includes('blackrock') || (name || '').toLowerCase().includes('bgf') || (name || '').toLowerCase().includes('healthscience')) &&
      !(name || '').toLowerCase().includes('ishares'))

  const isIShares =
    !isBlackRock &&
    (Boolean(cleanDomain?.includes('ishares')) ||
      (name || '').toLowerCase().includes('ishares') ||
      Boolean(ticker && ticker.toLowerCase().includes('ishares')) ||
      Boolean(isin && (isin === 'IE000QAZP7L2' || isin === 'IE000ZYRH0Q7' || isin === 'IE00B4ND3602')))

  const isAzvalor =
    Boolean(cleanDomain?.includes('azvalor')) ||
    (name || '').toLowerCase().includes('azvalor') ||
    Boolean(isin && isin === 'ES0112611001')

  const isCobas =
    Boolean(cleanDomain?.includes('cobas')) ||
    (name || '').toLowerCase().includes('cobas') ||
    Boolean(isin && (isin === 'LU1598719752' || isin === 'LU1372006947'))

  const isStormBond =
    Boolean(cleanDomain?.includes('stormcapital')) ||
    (name || '').toLowerCase().includes('storm') ||
    Boolean(isin && (isin === 'LU0840158819' || isin === 'LU0840158496' || isin === 'LU1915698069'))

  const isBitcoin =
    Boolean(isin && isin.toUpperCase().startsWith('BTC')) ||
    Boolean(ticker && ticker.toUpperCase().startsWith('BTC')) ||
    (name || '').toLowerCase().includes('bitcoin')

  const isGroupama =
    Boolean(cleanDomain?.includes('groupama')) ||
    (name || '').toLowerCase().includes('groupama') ||
    Boolean(isin && isin === 'FR0000989626')

  // Market proxy icons for tickers without an ISIN (e.g. ETF replicas in simulated portfolio)
  const marketIcon = getMarketIcon(ticker)
  if (!isin && marketIcon) {
    return (
      <div
        className={cn(
          sizeClasses,
          'rounded-full bg-slate-100 flex items-center justify-center shrink-0 dark:bg-slate-800/90 shadow-xs border border-slate-200/60 dark:border-white/[0.08]',
          className
        )}
        title={`${name} (${ticker})`}
      >
        {marketIcon}
      </div>
    )
  }

  // Direct high-fidelity vector rendering for core funds & asset managers
  if (isSpanishBond) {
    return <SpanishBondLogo sizeClasses={sizeClasses} className={className} title={`${name} (España)`} />
  }

  if (isBlackRock) {
    return <BlackRockLogo sizeClasses={sizeClasses} className={className} title={`${name} (BlackRock)`} />
  }

  if (isIShares) {
    return <ISharesLogo sizeClasses={sizeClasses} className={className} title={`${name} (iShares)`} />
  }

  if (isAzvalor) {
    return <AzvalorLogo sizeClasses={sizeClasses} className={className} title={`${name} (Azvalor)`} />
  }

  if (isCobas) {
    return <CobasLogo sizeClasses={sizeClasses} className={className} title={`${name} (Cobas)`} />
  }

  if (isStormBond) {
    return <StormCapitalLogo sizeClasses={sizeClasses} className={className} title={`${name} (Storm Capital)`} />
  }

  if (isBitcoin) {
    return <BitcoinLogo sizeClasses={sizeClasses} className={className} title={`${name} (Bitcoin)`} />
  }

  if (isGroupama) {
    return <GroupamaLogo sizeClasses={sizeClasses} className={className} title={`${name} (Groupama)`} />
  }

  const roundedClass = 'rounded-full'
  const containerBg = 'bg-slate-100/90 dark:bg-[#252526] shadow-sm'
  const imgFit = 'object-cover scale-100'

  const getSource = (step: number) => {
    if (!cleanDomain && !logoUrl) return null
    if (step === 0) {
      if (logoUrl) return logoUrl
      if (cleanDomain) return `https://www.google.com/s2/favicons?domain=${cleanDomain}&sz=128`
      return null
    }
    if (step === 1 && cleanDomain) {
      return `https://unavatar.io/${cleanDomain}`
    }
    if (step === 2 && cleanDomain) {
      return `https://icons.duckduckgo.com/ip3/${cleanDomain}.ico`
    }
    return null
  }

  const currentSrc = getSource(attempt)

  // Smart clean initials calculation (avoids showing country codes like ES0, LU1 from ISINs)
  const getCleanInitials = (): string => {
    if (ticker && ticker.length <= 5 && !ticker.includes('=')) {
      return ticker.slice(0, 3).toUpperCase()
    }
    const cleanName = (name || '').trim()
    if (cleanName) {
      const words = cleanName.split(/\s+/).filter((w) => w.length > 1 && !/^(el|la|los|las|de|del|in|and|the|fi|clase|fond|fund)$/i.test(w))
      if (words.length >= 2) {
        return (words[0][0] + words[1][0]).toUpperCase()
      }
      return cleanName.slice(0, 3).toUpperCase()
    }
    return (ticker || isin || '').slice(0, 3).toUpperCase()
  }

  const initials = getCleanInitials()
  const fallbackStr = ticker || isin || name

  const handleError = () => {
    if (attempt < 2 && cleanDomain) {
      setAttempt((prev) => prev + 1)
      setLoaded(false)
    } else {
      setAttempt(3) // Switch to initials
    }
  }

  if (marketIcon) {
    return (
      <div
        className={cn(
          sizeClasses,
          roundedClass,
          'bg-slate-100 flex items-center justify-center shrink-0 dark:bg-slate-800/90',
          className
        )}
        title={`${name} (${ticker})`}
      >
        {marketIcon}
      </div>
    )
  }

  if (attempt >= 3 || !currentSrc) {
    return (
      <div
        className={cn(
          sizeClasses,
          roundedClass,
          `bg-gradient-to-br ${getAvatarGradient(fallbackStr)} flex items-center justify-center font-bold tracking-tight text-white shadow-md shrink-0`,
          className
        )}
        title={`${name} (${fallbackStr})`}
      >
        {initials}
      </div>
    )
  }

  return (
    <div
      className={cn(
        sizeClasses,
        'relative',
        roundedClass,
        containerBg,
        'flex items-center justify-center overflow-hidden shrink-0 transition-all',
        className
      )}
    >
      <img
        src={currentSrc}
        alt={name}
        className={cn(
          'w-full h-full transition-opacity duration-200',
          imgFit,
          loaded ? 'opacity-100' : 'opacity-0'
        )}
        loading="lazy"
        decoding="async"
        onLoad={() => setLoaded(true)}
        onError={handleError}
      />
      {!loaded && (
        <span className="absolute inset-0 flex items-center justify-center text-[10px] font-bold text-slate-500 dark:text-slate-400 select-none">
          {initials}
        </span>
      )}
    </div>
  )
})
