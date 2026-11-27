"""Pflicht-Konkurrenten: jede Strategie muss diese schlagen, sonst ist sie nichts wert."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import Panel


from .calendar import month_end_dates, month_end_flags  # noqa: E402  (kausal, nicht aus Daten abgeleitet)

_EPS = 1e-12      # Bruttogewicht darüber = investiert; Zeilen, die sich höchstens so weit unterscheiden, sind gleich


def _month_end_mask(index: pd.DatetimeIndex) -> np.ndarray:
    """`month_end_flags(index)` als Array, vektorisiert, weil random_exposure_matched je Seed neu rechnet.

    Dieselbe Regel: Für alle Zeilen außer der letzten entscheidet der nächste Datentag, für die letzte der
    NYSE-Kalender (dafür wird month_end_flags selbst gerufen). Die Schleife in month_end_flags braucht bei rund
    25 000 Zeilen bis knapp 1 s (gemessen 2026-11-24). Für alle Strategien, die nur Wechsel melden, wären das bei
    60 Seeds je Basislauf rund 2 min mehr für einen vollen Lauf.
    """
    idx = pd.DatetimeIndex(index)
    if len(idx) == 0:
        return np.zeros(0, dtype=bool)
    return np.append(idx.month[1:] != idx.month[:-1], month_end_flags(idx[-1:]).to_numpy())


def buy_and_hold(panel: Panel, ticker: str) -> pd.DataFrame:
    first = panel.close[ticker].first_valid_index()
    return pd.DataFrame({ticker: [1.0]}, index=[first])


def fixed_mix(panel: Panel, weights: dict[str, float], rebalance: str = "monthly") -> pd.DataFrame:
    """Feste Gewichte, monatlich (oder jährlich) zurückgestellt."""
    dates = month_end_dates(panel.close.index)
    if rebalance == "annual":
        dates = dates[dates.month == 12]
    valid = panel.close[list(weights)].dropna().index
    dates = dates[dates.isin(valid)]
    return pd.DataFrame({t: [w] * len(dates) for t, w in weights.items()}, index=dates)


def random_monthly(panel: Panel, k: int, seed: int, tickers: list[str] | None = None) -> pd.DataFrame:
    """Nullmodell: jeden Monat k zufällige Titel gleichgewichtet. Zeigt das Rauschniveau."""
    rng = np.random.default_rng(seed)
    tickers = tickers or panel.tickers
    dates = month_end_dates(panel.close.index)
    rows = []
    for d in dates:
        avail = [t for t in tickers if np.isfinite(panel.close.at[d, t])]
        if len(avail) < k:
            continue
        pick = rng.choice(avail, size=k, replace=False)
        rows.append(pd.Series({t: 1.0 / k for t in pick}, name=d))
    return pd.DataFrame(rows).fillna(0.0) if rows else pd.DataFrame(columns=tickers)


def equal_weight(panel: Panel, tickers: list[str], rebalance: str = "monthly") -> pd.DataFrame:
    """1/N-Kontrolle: gleiche Gewichte über `tickers`, an jedem Monatsende (oder Jahresende) zurückgestellt.

    Gewichtet wird, was am Stichtag einen Schlusskurs hat. Beginnt ein Ticker später (oder endet früher),
    teilen sich die übrigen das Geld; jede Zeile summiert sich zu 1. Bei lückenlosen Kursen ist das genau
    `fixed_mix(panel, {t: 1/N})`. `fixed_mix` selbst startet erst, wenn alle Ticker Kurse haben, und würde die
    Kontrolle bei gestaffelten Starts (z. B. BTC 2014, ETH 2017) gegenüber der Strategie verkürzen.
    Kausal: Der Stichtag braucht nur seinen eigenen Schlusskurs. run_all.py übergibt die Titel, denen die
    Strategie je ein Gewicht gibt; reine Signalreihen wie ^GSPC zählen nicht.
    """
    if rebalance not in ("monthly", "annual"):
        raise ValueError(f"rebalance muss 'monthly' oder 'annual' sein, nicht {rebalance!r}")
    tickers = list(dict.fromkeys(tickers))
    if not tickers:
        raise ValueError("equal_weight braucht mindestens einen Ticker")
    dates = month_end_dates(panel.close.index)
    if rebalance == "annual":
        dates = dates[dates.month == 12]
    ok = panel.close.loc[dates, tickers].notna()
    n = ok.sum(axis=1)
    w = ok.astype(float).div(n.where(n > 0), axis=0)
    return w[n > 0]


def random_exposure_matched(weights: pd.DataFrame, seed: int) -> pd.DataFrame:
    """Zufalls-Einstiege mit gleicher Investitionsquote und gleicher Zahl von Wechseln (Nullmodell für Timing).

    `weights` sind Zielgewichte im Engine-Vertrag (Zeile mit Wert = Signal, leere Zeile = nichts tun). Ergebnis
    sind Zielgewichte derselben Form: gleich lange investierte Abschnitte, aber an zufälligen Terminen.

    Zeitraster (wo die Kontrolle ein- und aussteigen darf): nur der Entscheidungskalender der Strategie.
    * Meldet die Strategie auch unveränderte Ziele erneut (mindestens eine Signalzeile gleich der vorigen),
      sind ihre Signaltage ihr Entscheidungskalender (z. B. Monatsenden). Dann wechselt auch die Kontrolle
      nur dort.
    * Meldet sie nur Änderungen, sind ihre Signaltage bloß ihre eigenen Wechsel. Darauf beschränkt käme fast
      die Strategie selbst heraus. Der Kalender folgt dann aus der Lage der Signaltage:
      - Liegen alle auf Monatsenden von `weights.index` (Regel von `qlab.calendar.month_end_flags`), entscheidet
        die Strategie monatlich. Raster sind nur die Monatsend-Zeilen ab dem ersten Signal.
      - Sonst ist jede Zeile ab dem ersten Signal ein möglicher Termin.
      run_all.py übergibt dafür die Gewichte auf allen Handelstagen des Panels (leere Zeilen = kein Signal).
      Ohne diese Zeilen wird in Signalzeilen gemessen.
      Stand 2026-11-24 (Auswahlzeitraum, nur Strategien mit Ausstiegen): Monatsenden gelten für
      xtsmom_us_switch_longcash (alle 62 Signalzeilen auf Monatsenden) und Halloween in beiden Fassungen (weiter
      zufällig platzierte 6-Monats-Fenster wie in der Spezifikation). Handelstage gelten für TOM in beiden
      Fassungen, index_etf_ibs_rsi2_longonly, svxy_term_structure_filter und commodity_gold_trend_dbc_gld.

    Investiert = Bruttogewicht > 0. Gemessen wird auf dem Raster, vorwärts gefüllt ab dem ersten Signal:
    * Investitionsquote = Anteil der investierten Rasterpunkte (bei Handelstagen: Zeit im Markt).
    * Wechsel = Einstiege + Ausstiege, gezählt ab Cash wie in der Engine.
    Beides bleibt exakt gleich, ebenso die Längen der investierten Abschnitte (Haltedauern, als Menge).

    Verfahren (Permutationstest der investierten und nicht investierten Abschnitte):
    1. Vor dem ersten Einstieg der Strategie bleibt auch die Kontrolle draußen. Erst dann ist bekannt, was
       investiert gehalten wird.
    2. Ab dort werden die investierten Abschnitte zufällig umsortiert.
    3. Die Zeit außerhalb des Markts wird gleichverteilt neu auf die Lücken davor, dazwischen und danach
       verteilt (Sterne und Striche). Lücken zwischen zwei Abschnitten bleiben mindestens 1 lang, damit nichts
       verschmilzt. Endet die Strategie investiert, tut es auch die Kontrolle (gleiche Zahl an Ausstiegen).
       Die Lücken werden nicht nur permutiert: Bei streng periodischen Regeln (Halloween, TOM) bliebe sonst
       die Phase fest, und die Kontrolle wäre fast die Strategie selbst. So entstehen zufällig platzierte
       Fenster gleicher Länge, wie es die Kalender- und Reversal-Spezifikationen verlangen.

    Kein Blick in die Zukunft: Die Termine sind Zufall und hängen nicht von Kursen ab, die Wahl des Rasters nur
    von der Lage der Signaltage im Kalender. Investiert hält die Kontrolle das letzte investierte Ziel der
    Strategie bis einschließlich dieses Tages (kausal). Es werden keine Gewichte aus späteren Tagen nach vorn
    geschoben, denn die enthielten Kursinformation aus der Zeit dazwischen. Bei Einzeltitel-Strategien ist der
    Inhalt immer derselbe Titel. Bei Mehrtitel- oder gestuften Strategien bleiben Titelauswahl und
    Gewichtsstufen die der Strategie, verlost wird nur, ob überhaupt investiert ist. p_random in run_all.py
    prüft dort also nur das Timing der Cash-Phasen.

    Die Kontrolle stellt an jedem Signaltag der Strategie auf ihr eigenes Ziel zurück (gleicher Rhythmus wie
    die Strategie) und zusätzlich an ihren eigenen Ein- und Ausstiegstagen.

    Ist die Strategie nach dem ersten Einstieg nie draußen (oder nie investiert), gibt es nichts zu verlosen.
    Dann kommen ihre eigenen Signalzeilen zurück; run_all.py weist p_random dafür leer aus.

    Deterministisch je `seed` (numpy default_rng).
    """
    w = weights.sort_index()
    sig_mask = w.notna().any(axis=1).to_numpy()
    sig_pos = np.flatnonzero(sig_mask)
    if len(sig_pos) == 0:
        return w.iloc[:0].copy()
    tgt = w.fillna(0.0).to_numpy(float)
    strategy_rows = pd.DataFrame(tgt[sig_pos], index=w.index[sig_pos], columns=w.columns)
    same_as_prev = np.abs(np.diff(tgt[sig_pos], axis=0)).max(axis=1, initial=0.0) <= _EPS
    if same_as_prev.any():                                       # meldet auch Halten: Signaltage = Kalender
        grid = sig_pos
    else:                                                        # meldet nur Wechsel: Kalender aus ihrer Lage
        me = _month_end_mask(w.index)
        grid = np.flatnonzero(me[sig_pos[0]:]) + sig_pos[0] if me[sig_pos].all() else np.arange(sig_pos[0], len(w))
    invested = np.abs(tgt).sum(axis=1) > _EPS
    state = invested[sig_pos[np.searchsorted(sig_pos, grid, side="right") - 1]]   # vorwärts gefüllt
    if not state.any():
        return strategy_rows
    j0 = int(np.argmax(state))                                   # erster Einstieg der Strategie
    s = state[j0:]
    step = np.diff(s.astype(np.int8))
    starts = np.concatenate(([0], np.flatnonzero(step == 1) + 1))
    stops = np.flatnonzero(step == -1) + 1
    ends_in = bool(s[-1])
    if ends_in:
        stops = np.concatenate((stops, [len(s)]))
    held = stops - starts                                        # Längen der investierten Abschnitte
    k = len(held)
    t_out = len(s) - int(held.sum())
    if t_out == 0:
        return strategy_rows

    rng = np.random.default_rng(seed)
    held = rng.permutation(held)
    n_gaps = k + (0 if ends_in else 1)                           # vor, zwischen, (nach) den Abschnitten
    low = np.ones(n_gaps, dtype=np.int64)
    low[0] = 0
    free = t_out - int(low.sum())                                # >= 0, die Strategie selbst erfüllt die Grenzen
    bars = np.sort(rng.choice(free + n_gaps - 1, size=n_gaps - 1, replace=False))
    gaps = low + np.diff(np.concatenate(([-1], bars, [free + n_gaps - 1]))) - 1

    lengths = np.empty(k + n_gaps, dtype=np.int64)
    lengths[0:2 * k:2] = gaps[:k]
    lengths[1:2 * k:2] = held
    if not ends_in:
        lengths[-1] = gaps[k]
    flags = np.zeros(k + n_gaps, dtype=bool)
    flags[1:2 * k:2] = True
    path = np.repeat(flags, lengths)                             # investiert ja/nein je Rasterpunkt ab j0

    inv_sig = sig_pos[invested[sig_pos]]
    content = inv_sig[np.searchsorted(inv_sig, grid[j0:], side="right") - 1]   # letztes investiertes Ziel
    ctrl = np.where(path[:, None], tgt[content], 0.0)
    prev = np.concatenate(([False], path[:-1]))
    emit = sig_mask[grid[j0:]] | (path != prev)
    pre = sig_pos[sig_pos < grid[j0]]                            # Signalzeilen vor dem ersten Einstieg: 0
    pos = np.concatenate((pre, grid[j0:][emit]))
    vals = np.vstack((np.zeros((len(pre), tgt.shape[1])), ctrl[emit]))
    return pd.DataFrame(vals, index=w.index[pos], columns=w.columns)
