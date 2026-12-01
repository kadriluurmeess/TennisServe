"""E7 lõppanalüüs. Käivita analüüsi kordamiseks: python final_analysis.py."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from download_data import download_data

OUTPUT = Path(__file__).resolve().parent / "results"
SURFACES = {"Hard": "Kõva", "Clay": "Savi", "Grass": "Muru"}
PLAYERS = ("Kaia Kanepi", "Anett Kontaveit")
METRICS = {
    "first_in": "Esimene serv sees",
    "first_won": "Esimeselt servilt võidetud",
    "second_won": "Teiselt servilt võidetud",
    "serve_won": "Servipunktid võidetud",
    "return_won": "Tõrjepunktid võidetud",
    "win": "Mängud võidetud",
}
RANK_BINS = [0, 10, 25, 50, 100, 150, 200, float("inf")]
COLORS = ("#007e75", "#ca603e")


def prepare_matches(raw):
    """Rakendab HW10 servistatistika filtreid ja loob ühe rea mängija kohta."""
    stats = ["svpt", "1stIn", "1stWon", "2ndWon"]
    columns = [f"{side}_{stat}" for side in ("w", "l") for stat in stats]
    complete = ~raw["score"].str.contains(r"\bRET\b|\bW/O\b", case=False, na=False)
    matches = raw.loc[complete].dropna(subset=columns).copy()
    valid = matches[columns].ge(0).all(axis=1)
    for side in ("w", "l"):
        first = matches[f"{side}_1stIn"]
        second = matches[f"{side}_svpt"] - first
        valid &= (
            first.gt(0) & second.gt(0)
            & matches[f"{side}_1stWon"].le(first)
            & matches[f"{side}_2ndWon"].le(second)
        )
    matches = matches.loc[valid]
    rows = []
    for side, other, label, opponent, won in (
        ("w", "l", "winner", "loser", 100), ("l", "w", "loser", "winner", 0)
    ):
        total = matches[f"{side}_svpt"]
        first = matches[f"{side}_1stIn"]
        rows.append(pd.DataFrame({
            "match": matches.index,
            "year": pd.to_datetime(matches["tourney_date"].astype(str), format="%Y%m%d", errors="coerce").dt.year,
            "surface": matches["surface"],
            "player": matches[f"{label}_name"],
            "rank": pd.to_numeric(matches[f"{label}_rank"], errors="coerce"),
            "opponent_rank": pd.to_numeric(matches[f"{opponent}_rank"], errors="coerce"),
            "first_in": 100 * first / total,
            "first_won": 100 * matches[f"{side}_1stWon"] / first,
            "second_won": 100 * matches[f"{side}_2ndWon"] / (total - first),
            "serve_won": 100 * (matches[f"{side}_1stWon"] + matches[f"{side}_2ndWon"]) / total,
            "return_won": 100 * (1 - (matches[f"{other}_1stWon"] + matches[f"{other}_2ndWon"]) / matches[f"{other}_svpt"]),
            "win": won,
        }))
    return pd.concat(rows, ignore_index=True)


def reference_comparison(rows):
    """Kaalub võrdlusrühma kihid Eesti mängija mängude jaotuse järgi."""
    ranked = rows.loc[rows["surface"].isin(SURFACES)].copy()
    for column in ("rank", "opponent_rank"):
        ranked[column] = pd.cut(ranked[column], RANK_BINS)
    base = ["year", "rank"]
    adjusted = [*base, "surface", "opponent_rank"]
    ranked = ranked.dropna(subset=adjusted)
    summaries, coverage = [], []
    for player in PLAYERS:
        focal = ranked.loc[ranked["player"].eq(player)]
        played = rows.loc[rows["player"].eq(player)]
        peers = ranked.loc[
            ~ranked["player"].isin(PLAYERS)
            & ~ranked["match"].isin(played["match"])
        ]
        # Sama sihtmängude valim kõigis mudelites. Vähemalt viis võrdlusmängu kihis.
        support = peers.groupby(adjusted, observed=True).size()
        focal = focal.join(support.rename("support"), on=adjusted)
        matched = focal.loc[focal["support"].ge(5)]
        if matched.empty:
            raise ValueError(f"{player}: võrreldavaid mänge ei leitud.")
        coverage.append({"player": player, "all": len(played), "ranked": len(focal), "matched": len(matched)})
        for stage, keys in (
            ("rank", base), ("surface", [*base, "surface"]),
            ("opponent", [*base, "opponent_rank"]), ("both", adjusted),
        ):
            grouped = peers.groupby(keys, observed=True)
            sizes = grouped.size().rename("peer_matches")
            means = grouped[list(METRICS)].mean()
            joined = matched.join(means.add_suffix("_peer").join(sizes), on=keys)
            for surface, sample in [("Kõik", joined), *joined.groupby("surface")]:
                if surface != "Kõik" and stage != "both":
                    continue
                counts = sample[keys + ["peer_matches"]].drop_duplicates()
                for metric in METRICS:
                    actual = sample[metric].mean()
                    reference = sample[f"{metric}_peer"].mean()
                    summaries.append({
                        "player": player, "stage": stage, "surface": SURFACES.get(surface, surface),
                        "metric": metric, "player_pct": actual, "peer_pct": reference,
                        "gap_pp": actual - reference, "target_matches": len(sample),
                        "peer_player_matches": int(counts["peer_matches"].sum()),
                    })
    return pd.DataFrame(summaries), pd.DataFrame(coverage)


def general_comparison(rows):
    records = []
    for surface, sample in [("Kõik", rows), *rows.groupby("surface")]:
        if surface != "Kõik" and surface not in SURFACES:
            continue
        means = sample.groupby("win")[list(METRICS)[:-1]].mean()
        for metric in means:
            records.append({
                "surface": SURFACES.get(surface, surface), "metric": metric,
                "winner_pct": means.loc[100, metric], "loser_pct": means.loc[0, metric],
                "gap_pp": means.loc[100, metric] - means.loc[0, metric],
                "matches": len(sample) // 2,
            })
    return pd.DataFrame(records)


def main():
    raw = pd.concat([pd.read_csv(path) for path in download_data()], ignore_index=True)
    rows = prepare_matches(raw)
    general = general_comparison(rows)
    comparison, coverage = reference_comparison(rows)
    OUTPUT.mkdir(exist_ok=True)
    for name, table in (("general", general), ("comparison", comparison), ("coverage", coverage)):
        table.to_csv(OUTPUT / f"{name}.csv", index=False, float_format="%.4f")

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
    overview = general.loc[general["surface"].eq("Kõik")].set_index("metric")
    fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
    labels = [METRICS[metric] for metric in overview.index]
    bars = ax.barh(labels, overview["gap_pp"], color=[COLORS[0]] * 4 + [COLORS[1]])
    ax.bar_label(bars, fmt="%.1f", padding=4)
    ax.set(xlim=(0, 15), xlabel="Võitja ja kaotaja vahe (protsendipunkti)")
    ax.invert_yaxis()
    fig.savefig(OUTPUT / "wta_serve_return.pdf")
    plt.close(fig)

    both = comparison.query("stage == 'both' and surface == 'Kõik'")
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True, layout="constrained")
    limit = max(3, both["gap_pp"].abs().max() * 1.3)
    for ax, player in zip(axes, PLAYERS):
        sample = both.loc[both["player"].eq(player)]
        bars = ax.barh(sample["metric"].map(METRICS), sample["gap_pp"],
                       color=[COLORS[0] if gap >= 0 else COLORS[1] for gap in sample["gap_pp"]])
        ax.bar_label(bars, fmt="%+.1f", padding=3, fontsize=9)
        ax.axvline(0, color="#263743", linewidth=0.8)
        ax.set(title=player, xlim=(-limit, limit), xlabel="Vahe võrdlusrühmaga (pp)")
    axes[0].invert_yaxis()
    fig.savefig(OUTPUT / "kanepi_kontaveit.pdf")
    plt.close(fig)

    wins = comparison.query("metric == 'win' and surface == 'Kõik'")
    fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
    stages = ("Edetabel", "+ kate", "+ vastane", "+ kate ja vastane")
    for player, color in zip(PLAYERS, COLORS):
        sample = wins.loc[wins["player"].eq(player)]
        ax.plot(stages, sample["gap_pp"], "o-", label=player, color=color)
    ax.axhline(0, color="#263743", linewidth=0.8)
    ax.set(ylabel="Võiduprotsendi vahe (pp)")
    ax.legend(frameon=False)
    fig.savefig(OUTPUT / "win_rate_adjustment.pdf")
    plt.close(fig)
    print(coverage.to_string(index=False))
    print(both.to_string(index=False))
    print(wins.to_string(index=False))


if __name__ == "__main__":
    main()
