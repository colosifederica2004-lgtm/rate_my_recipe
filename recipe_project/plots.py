
"""Functions to create visualizations for the Rate My Recipe project."""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


def apply_style(ax, title, xlabel, ylabel):
    """
    Apply a consistent style to a chart.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        The chart axes.
    title : str
        Chart title.
    xlabel : str
        Label for the x-axis.
    ylabel : str
        Label for the y-axis.
    """
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", alpha=0.3)


def rating_distribution(interactions):
    """
    Create a bar chart showing the distribution of recipe ratings.

    Parameters
    ----------
    interactions : pandas.DataFrame
        DataFrame containing user ratings.

    Returns
    -------
    matplotlib.figure.Figure
        The rating distribution chart.
    """
    rating_counts = interactions["rating"].value_counts().sort_index()

    fig, ax = plt.subplots(figsize=(8, 5))

    sns.barplot(
        x=rating_counts.index,
        y=rating_counts.values,
        ax=ax
    )

    apply_style(
        ax,
        "Distribution of Recipe Ratings",
        "Rating",
        "Number of Interactions"
    )

    fig.tight_layout()

    return fig


def review_count_distribution(reviews_per_recipe):
    """
    Create a histogram showing the distribution of reviews per recipe.

    Parameters
    ----------
    reviews_per_recipe : pandas.Series
        Number of reviews for each recipe.

    Returns
    -------
    matplotlib.figure.Figure
        The review count distribution chart.
    """
    fig, ax = plt.subplots(figsize=(9, 5))

    sns.histplot(
        x=reviews_per_recipe,
        bins=50,
        log_scale=True,
        ax=ax
    )

    apply_style(
        ax,
        "Distribution of Reviews per Recipe",
        "Number of Reviews",
        "Number of Recipes"
    )

    fig.tight_layout()

    return fig


def ranking_comparison(simple_ranking, weighted_ranking, top_n=1000):
    """Draw a boxplot of the number of ratings of the top recipes.

    Compare the number of ratings received by recipes
    in the top results of the two ranking strategies.

    Parameters
    ----------
    simple_ranking : pandas.DataFrame
        Ranking based on the simple average.
    weighted_ranking : pandas.DataFrame
        Ranking based on the Bayesian weighted score.
    top_n : int
        Number of top recipes to compare.

    Returns
    -------
    matplotlib.figure.Figure
        The ranking comparison boxplot.
    """
    simple_counts = simple_ranking.head(top_n)["rating_count"]
    weighted_counts = weighted_ranking.head(top_n)["rating_count"]

    comparison = pd.DataFrame({
        "Ranking": (
            ["Simple Average"] * len(simple_counts)
            + ["Bayesian Weighted"] * len(weighted_counts)
        ),
        "Number of Reviews": pd.concat(
            [simple_counts, weighted_counts]
        ).values
    })

    fig, ax = plt.subplots(figsize=(8, 5))

    sns.boxplot(
        data=comparison,
        x="Ranking",
        y="Number of Reviews",
        ax=ax
    )

    apply_style(
        ax,
        f"Review Count Comparison (Top {top_n} Recipes)",
        "Ranking Strategy",
        "Number of Reviews"
    )

    ax.set_yscale("log")
    fig.tight_layout()

    return fig


def validation_comparison_chart(results, baseline):
    """
    Create a bar chart comparing the mean test ratings
    of the two ranking methods.

    Parameters
    ----------
    results : pandas.DataFrame
        DataFrame containing the validation results.
    baseline : float
        Mean test rating across all evaluated recipes.

    Returns
    -------
    matplotlib.figure.Figure
        The validation comparison chart.
    """
    top_values = sorted(results["top_n"].unique())
    x = range(len(top_values))
    width = 0.35

    simple = (
        results[results["method"] == "Simple average"]
        .set_index("top_n")
        .reindex(top_values)
    )

    bayesian = (
        results[results["method"] == "Bayesian average"]
        .set_index("top_n")
        .reindex(top_values)
    )

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.bar(
        [i - width / 2 for i in x],
        simple["mean_test_rating"],
        width,
        label="Simple average"
    )

    ax.bar(
        [i + width / 2 for i in x],
        bayesian["mean_test_rating"],
        width,
        label="Bayesian average"
    )

    ax.axhline(
        y=baseline,
        linestyle="--",
        color="gray",
        label=f"Baseline: {baseline:.3f}"
    )

    ax.set_xticks(list(x))
    ax.set_xticklabels(top_values)

    apply_style(
        ax,
        "Mean Rating Received in the Test Set",
        "Top recipes",
        "Mean test rating"
    )

    ax.set_ylim(4.5, 5.0)
    ax.legend()

    fig.tight_layout()

    return fig


GROUP_LABELS = {
    "all_recipes": "All Rated Recipes",
    "top_recipes": "Bayesian Top 100"
}


def category_average_rating_chart(stats, categories, title):
    """
    Create a bar chart showing the average rating across categories.

    Parameters
    ----------
    stats : pandas.DataFrame
        DataFrame containing the statistics for each category.
    categories : list
        Categories in the order to display.
    title : str
        Chart title.

    Returns
    -------
    matplotlib.figure.Figure
        The average rating comparison chart.
    """
    data = stats.reindex(categories).reset_index()

    fig, ax = plt.subplots(figsize=(9, 5))

    sns.barplot(
        data=data,
        x=data.columns[0],
        y="average_rating",
        ax=ax
    )

    apply_style(
        ax,
        title,
        "Category",
        "Average Rating"
    )

    ax.set_ylim(4.0, 5.0)

    fig.tight_layout()

    return fig


def category_shares_chart(shares, categories, title, xlabel):
    """Draw grouped bars comparing category shares.

    shares: table with one row per category and the columns
    'all_recipes' and 'top_recipes' (percentages).
    categories: category names in the order to display.
    """

    data = shares.reindex(categories).rename_axis("Category").reset_index()

    data = data.melt(
        id_vars="Category",
        var_name="Group",
        value_name="Percentage"
    )
    data["Group"] = data["Group"].map(GROUP_LABELS)

    fig, ax = plt.subplots(figsize=(9, 5))

    sns.barplot(
        data=data,
        x="Category",
        y="Percentage",
        hue="Group",
        ax=ax
    )

    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f", padding=2)

    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Percentage of Recipes (%)")
    ax.legend(title="")

    return fig


