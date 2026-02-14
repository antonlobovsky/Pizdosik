import ccxt
import time
import numpy as np
from colorama import Fore, Style, init

# ================== INIT ==================
init(autoreset=True)

# ================== SETTINGS ==================
TIMEFRAME = '15m'
ADX_PERIOD = 14
ADX_THRESHOLD = 25
RESET_LEVEL = 23
POLL_SECONDS = 60

PAIRS = [
    "BTC/USDT", "ETH/USDT", "SOL/USDT", "ADA/USDT", "LINK/USDT",
    "XRP/USDT", "DOGE/USDT", "PEPE/USDT", "BNB/USDT", "AVAX/USDT",
    "SUI/USDT", "AAVE/USDT", "OP/USDT", "TON/USDT",
    "WLD/USDT", "ENA/USDT", "HYPE/USDT"
]

# ================== EXCHANGE ==================
exchange = ccxt.mexc({
    "enableRateLimit": True
})

# ================== STATE ==================
alert_states = {}

# ================== UTILS ==================
def beep():
    print("\a", end="", flush=True)

def print_adx(pair, adx):
    status = "STRONG TREND" if adx >= ADX_THRESHOLD else "weak"
    color = Fore.GREEN if adx >= ADX_THRESHOLD else Style.DIM
    print(color + f"{pair:<10} ADX: {adx:5.2f} | {status}")

# ================== ADX CALC ==================
def calculate_adx(ohlcv, period=14):
    highs = np.array([c[2] for c in ohlcv])
    lows = np.array([c[3] for c in ohlcv])
    closes = np.array([c[4] for c in ohlcv])

    plus_dm = np.maximum(highs[1:] - highs[:-1], 0)
    minus_dm = np.maximum(lows[:-1] - lows[1:], 0)

    tr = np.maximum.reduce([
        highs[1:] - lows[1:],
        np.abs(highs[1:] - closes[:-1]),
        np.abs(lows[1:] - closes[:-1])
    ])

    atr = np.convolve(tr, np.ones(period)/period, mode='valid')
    plus_di = 100 * np.convolve(plus_dm, np.ones(period)/period, mode='valid') / atr
    minus_di = 100 * np.convolve(minus_dm, np.ones(period)/period, mode='valid') / atr

    dx = 100 * np.abs(plus_di - minus_di) / (plus_di + minus_di)
    adx = np.mean(dx[-period:])
    return adx

# ================== MAIN LOOP ==================
print(Fore.CYAN + "ADX Monitor started...\n")

try:
    while True:
        for pair in PAIRS:
            try:
                ohlcv = exchange.fetch_ohlcv(pair, TIMEFRAME, limit=100)
                adx = calculate_adx(ohlcv, ADX_PERIOD)

                if pair not in alert_states:
                    alert_states[pair] = False

                # ---- CROSS UP ----
                if adx >= ADX_THRESHOLD and not alert_states[pair]:
                    print_adx(pair, adx)
                    beep()
                    alert_states[pair] = True

                # ---- RESET ----
                elif adx < RESET_LEVEL:
                    alert_states[pair] = False
                    print_adx(pair, adx)

                else:
                    print_adx(pair, adx)

            except Exception as e:
                print(Fore.RED + f"{pair} error: {e}")

        print("-" * 50)
        time.sleep(POLL_SECONDS)

except KeyboardInterrupt:
    print(Fore.YELLOW + "\nBot stopped manually")


