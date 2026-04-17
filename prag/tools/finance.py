"""Cours boursiers et cryptos. Actions via yfinance (donnees reelles), cryptos encore simulees."""

import random

import yfinance as yf

# Mapping symbole court -> ticker Yahoo Finance (les titres FR utilisent le suffixe .PA).
_TICKERS = {
    "AAPL": "AAPL",
    "MSFT": "MSFT",
    "GOOGL": "GOOGL",
    "TSLA": "TSLA",
    "LVMH": "MC.PA",
    "AIR": "AIR.PA",
}

CRYPTOS = {
    "BTC": {"nom": "Bitcoin", "prix_base": 67500.00},
    "ETH": {"nom": "Ethereum", "prix_base": 3200.00},
    "SOL": {"nom": "Solana", "prix_base": 175.00},
}


def obtenir_cours_action(symbole: str) -> str:
    """Cours boursier reel via yfinance (prix, variation du jour, volume)."""
    symbole = symbole.strip().strip("'\"").upper()
    ticker_id = _TICKERS.get(symbole, symbole)
    try:
        ticker = yf.Ticker(ticker_id)
        hist = ticker.history(period="2d")
        if hist.empty:
            return f"Action '{symbole}' introuvable ou marche ferme (aucune donnee)."
        cours = float(hist["Close"].iloc[-1])
        volume = int(hist["Volume"].iloc[-1])
        if len(hist) >= 2:
            veille = float(hist["Close"].iloc[-2])
            variation_pct = (cours - veille) / veille * 100
        else:
            ouverture = float(hist["Open"].iloc[-1])
            variation_pct = (cours - ouverture) / ouverture * 100
        devise = (
            ticker.fast_info.get("currency") if hasattr(ticker, "fast_info") else None
        ) or "USD"
        tendance = "+" if variation_pct >= 0 else "-"
        return (
            f"{symbole} ({ticker_id}) [{tendance}] : {cours:.2f} {devise} "
            f"({variation_pct:+.2f}%) | Volume : {volume:,}"
        )
    except Exception as exc:
        return f"Erreur lors de la recuperation de {symbole} : {exc}"


def obtenir_cours_crypto(symbole: str) -> str:
    """Cours simule d'une cryptomonnaie avec variation aleatoire (+/-5%)."""
    symbole = symbole.strip().strip("'\"").upper()
    if symbole not in CRYPTOS:
        return f"Crypto '{symbole}' non trouvee."
    crypto = CRYPTOS[symbole]
    variation_pct = random.uniform(-5.0, 5.0)
    cours = crypto["prix_base"] * (1 + variation_pct / 100)
    tendance = "+" if variation_pct >= 0 else "-"
    return f"{symbole} [{tendance}] : {cours:.2f} $ ({variation_pct:+.2f}%)"


if __name__ == "__main__":
    print("=== Test obtenir_cours_action ===")
    print(obtenir_cours_action("AAPL"))
    print(obtenir_cours_action("TSLA"))
    print(obtenir_cours_action("INCONNU"))

    print("\n=== Test obtenir_cours_crypto ===")
    print(obtenir_cours_crypto("BTC"))
    print(obtenir_cours_crypto("ETH"))
    print(obtenir_cours_crypto("INCONNU"))
