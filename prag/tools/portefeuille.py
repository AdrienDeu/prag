"""Calcul de la valeur d'un portefeuille boursier a partir de cours reels (yfinance).

Format d'entree : SYMBOLE:QUANTITE separes par | (ex : AAPL:10|MSFT:5|LVMH:2).
"""

import yfinance as yf

# Meme mapping que tools/finance.py pour les tickers europeens.
_TICKERS = {
    "AAPL": "AAPL",
    "MSFT": "MSFT",
    "GOOGL": "GOOGL",
    "TSLA": "TSLA",
    "LVMH": "MC.PA",
    "AIR": "AIR.PA",
}


def _parse(entree: str) -> list[tuple[str, float]]:
    lignes = []
    for bloc in entree.strip().strip("'\"").split("|"):
        bloc = bloc.strip()
        if not bloc:
            continue
        if ":" not in bloc:
            raise ValueError(f"Format invalide pour '{bloc}' (attendu SYMBOLE:QUANTITE)")
        symbole, quantite = bloc.split(":", 1)
        lignes.append((symbole.strip().upper(), float(quantite.strip())))
    if not lignes:
        raise ValueError("Portefeuille vide.")
    return lignes


def calculer_portefeuille(entree: str) -> str:
    """Calcule valeur ligne par ligne, valeur totale et variation globale du jour.

    Entree : SYMBOLE:QUANTITE separes par | (ex : AAPL:10|MSFT:5).
    """
    try:
        lignes = _parse(entree)
    except ValueError as exc:
        return f"Erreur : {exc}"

    resultat = ["Portefeuille :"]
    valeur_totale = 0.0
    valeur_veille = 0.0
    erreurs = 0

    for symbole, quantite in lignes:
        ticker_id = _TICKERS.get(symbole, symbole)
        try:
            hist = yf.Ticker(ticker_id).history(period="2d")
            if hist.empty:
                resultat.append(f"  {symbole} x {quantite:g} : donnees indisponibles")
                erreurs += 1
                continue
            cours = float(hist["Close"].iloc[-1])
            veille = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else cours
            ligne_valeur = cours * quantite
            ligne_veille = veille * quantite
            valeur_totale += ligne_valeur
            valeur_veille += ligne_veille
            resultat.append(f"  {symbole} x {quantite:g} @ {cours:.2f} = {ligne_valeur:.2f}")
        except Exception as exc:
            resultat.append(f"  {symbole} x {quantite:g} : erreur ({exc})")
            erreurs += 1

    resultat.append(f"Valeur totale : {valeur_totale:.2f}")
    if valeur_veille > 0:
        variation_pct = (valeur_totale - valeur_veille) / valeur_veille * 100
        resultat.append(f"Variation du jour : {variation_pct:+.2f}%")
    if erreurs:
        resultat.append(f"({erreurs} ligne(s) en erreur)")
    return "\n".join(resultat)


if __name__ == "__main__":
    print(calculer_portefeuille("AAPL:10|MSFT:5|LVMH:2"))
    print()
    print(calculer_portefeuille("BADFORMAT"))
