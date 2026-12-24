"""The same twelve questions in every tool, and what each tool does with a missing value.

Needs running MongoDB and Neo4j.
python comparison/run.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from aidb import missing, penguins, plain, report, with_mongo, with_neo4j, with_pandas, with_polars
from aidb import style as kz
from aidb.questions import QUESTIONS, agreement

HERE = Path(__file__).parent
TOOLS = ["pandas", "polars", "MongoDB", "Neo4j"]
ROWS = {
    "not_male": 'penguins with sex\nother than "male"',
    "longest": "first row after sorting\nfrom the longest bill",
    "sex_groups": "groups after\ngrouping by sex",
    "mean_mass": "mean body mass",
}


def collect() -> tuple[dict, dict]:
    """Answers of all tools to the questions, and their treatment of missing values."""
    rows = penguins.read()
    pandas_table, polars_table = with_pandas.load(rows), with_polars.load(rows)
    answers = {"pandas": with_pandas.answers(pandas_table), "polars": with_polars.answers(polars_table)}
    gaps = {"pandas": missing.in_pandas(pandas_table), "polars": missing.in_polars(polars_table)}
    with with_mongo.connect() as collection:
        with_mongo.load(collection, rows)
        answers["MongoDB"], gaps["MongoDB"] = with_mongo.answers(collection), missing.in_mongo(collection)
    with with_neo4j.connect() as driver:
        with_neo4j.load(driver, rows)
        answers["Neo4j"], gaps["Neo4j"] = with_neo4j.answers(driver), missing.in_neo4j(driver)
    return answers, gaps


def written(row: str, value: float | None) -> str:
    if value is None:
        return "missing"
    return {"longest": f"{value:.1f} mm", "mean_mass": f"{value:.0f} g"}.get(row, f"{value:.0f}")


def draw(gaps: dict[str, dict]) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(11, 5.4))
    for y, (row, label) in enumerate(ROWS.items()):
        texts = [written(row, gaps[tool][row]) for tool in TOOLS]
        ax.text(-0.12, y + 0.5, label, ha="right", va="center", color=kz.INK, fontsize=12.5, linespacing=1.25)
        for x, text in enumerate(texts):
            agree = len(set(texts)) == 1
            color = kz.GRID if agree else kz.SERIES[0] if text == texts[0] else kz.SERIES[1]
            ax.add_patch(Rectangle((x + 0.03, y + 0.06), 0.94, 0.88, color=color, linewidth=0))
            ax.text(x + 0.5, y + 0.5, text, ha="center", va="center_baseline", fontsize=18, fontweight="semibold",
                    color=kz.INK if agree else "white")  # fmt: skip
    for x, tool in enumerate(TOOLS):
        ax.text(x + 0.5, -0.12, tool, ha="center", va="bottom", fontsize=14, fontweight="semibold")
    ax.set(xlim=(-1.35, 4), ylim=(4, -0.45))
    ax.set_axis_off()
    kz.heading(
        fig,
        "The same words, two different answers",
        "344 penguins, 11 of unknown sex, 2 never measured. pandas with its default types. "
        "Orange: an answer other than in pandas.",
        x=ax.get_position().x0,
        y=0.92,
    )
    return fig


def main() -> None:
    kz.use()
    expected = plain.answers(penguins.read())
    answers, gaps = collect()
    text_types = missing.not_male_by_text_type(with_pandas.load(penguins.read()))
    correct = {tool: agreement(expected, answers[tool]) for tool in TOOLS}
    kz.save(draw(gaps), HERE / "figure.png")
    report.save(
        HERE,
        {
            "questions": len(QUESTIONS),
            "answers_compared": sum(len(c) for c in correct.values()),
            "answers_equal": sum(sum(c.values()) for c in correct.values()),
            "wrong": {tool: [q for q, good in c.items() if not good] for tool, c in correct.items()},
            "missing_values": gaps,
            "not_male_in_pandas_by_text_type": text_types,
            "expected": {
                name: answer if QUESTIONS[name].ordered else sorted(answer) for name, answer in expected.items()
            },
        },
    )


if __name__ == "__main__":
    main()
