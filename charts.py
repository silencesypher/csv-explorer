"""Draws the charts. Nothing in this file knows about Flask."""
from io import BytesIO

import matplotlib
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd
import seaborn as sns

# Show "$" in column names as a plain character instead of starting a formula
matplotlib.rcParams["text.parse_math"] = False

BLUE = "#257de0"
GREY = "#666666"


def is_number(values):
    return pd.api.types.is_numeric_dtype(values) and not pd.api.types.is_bool_dtype(values)


def clean(values):
    return values.replace([np.inf, -np.inf], np.nan).dropna()


def can_chart(values):
    """Text where every value is different (like names) has nothing useful to plot."""
    values = clean(values)
    if values.empty:
        return False
    return is_number(values) or values.nunique() < len(values)


def draw_column(values):
    """Return a PNG: a histogram for numbers, or a bar chart of the top 10 for text."""
    name = str(values.name)
    values = clean(values)

    # Figure() instead of plt.figure(): pyplot isn't safe in a web server
    fig = Figure(figsize=(7, 4), layout="constrained")
    ax = fig.subplots()

    if is_number(values):
        bins = min(30, max(5, int(len(values) ** 0.5)))
        sns.histplot(x=values.astype(float), bins=bins, color=BLUE, alpha=1, edgecolor="white", ax=ax)
        ax.set(title=f"Distribution of {name}", xlabel=name, ylabel="Number of rows")
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.grid(axis="y", color="#e5e5e5")
    else:
        counts = values.astype(str).value_counts().head(10)
        labels = [text if len(text) <= 25 else text[:24] + "…" for text in counts.index]
        bars = ax.barh(range(len(counts)), counts.values, color=BLUE, height=0.6)
        ax.set_yticks(range(len(counts)), labels)
        ax.invert_yaxis()  # most common at the top
        ax.bar_label(bars, padding=4, color=GREY)
        ax.set(title=f"Most common values in {name}", xlabel="Number of rows")
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))

    ax.set_axisbelow(True)
    ax.tick_params(colors=GREY, length=0)
    sns.despine(ax=ax, left=True)

    # Save into memory instead of a file on disk
    image = BytesIO()
    fig.savefig(image, format="png", dpi=150)
    image.seek(0)
    return image
