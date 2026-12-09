# /// script
# requires-python = ">=3.12,<3.15"
# dependencies = [
#     "marimo",
#     "altair",
#     "polars",
#     "pyarrow",
#     "requests",
#     "scikit-learn",
#     "statsmodels",
# ]
# ///
"""Machine learning.
"""

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", sql_output="polars")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _():
    import datetime

    import altair as alt
    import polars as pl
    import requests

    return alt, datetime, pl, requests


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Machine Learning

    In this notebook we train a model on a year of a shop's sales, to predict whether a customer will buy again. The models we use, logistic regression and a random forest, belong to **traditional machine learning**. Section 9 compares them with deep learning, which trains neural networks with many layers.

    | | |
    |---|---|
    | ▶️ | Run and read |
    | ✏️ | Your turn. Add cells with the **+** button |
    | 🚀 | This week's work |

    For a written answer, add a cell under the question, open the cell's **⋯** menu and choose **Convert to Markdown**.

    The **Going further** at the end of an exercise is optional; try it once the rest is done.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **The steps of a machine learning project.** This notebook goes through them in order. Collecting and cleaning happen once. The steps from Represent to Refine are a cycle: you represent the data, train a model, evaluate it, and refine, until another round stops helping. Then you test the model you chose, once, and put it to use.

    | Step | What you do | Section |
    |---|---|---|
    | Ask | Choose what to predict and the person who will use it | 1 |
    | Collect | Get the rows, and check that you got all of them | 2 |
    | Clean | Read what each column means, and decide what to fix | 3 |
    | Represent | Turn the rows into the table a model reads, one row for each thing you predict | 4 |
    | Train | Fit a model on rows whose answer you know | 5 |
    | Evaluate | Measure how often it is right on rows it did not train on, against a model that learns nothing | 5 |
    | Refine | Change the features or the model, and evaluate again | 6 |
    | Test | Measure the chosen model once on rows you kept aside | 7 |
    | Use | Predict for cases whose answer nobody knows yet, and show how far to trust it | 8 |

    **Work with your agent the same way as in notebook 9.** Try it yourself first, or write the steps in words. Then ask your agent, and ask it to explain any line you could not have written.

    Full reference: [Machine learning in Python with scikit-learn](https://inria.github.io/scikit-learn-mooc/), a free course by the people who build scikit-learn, which teaches the same steps.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 1. The Question

    **Which of our customers will buy again in the next three months?** The marketing team asks this every quarter. A customer who will come back anyway does not need a discount, and a valuable customer who will not come back is worth a call.

    Each row of the table we build is a customer on a given day. The answer we want to predict is the **target**: whether the customer buys anything in the 90 days after that day, a yes or a no. The facts about the customer that the model reads are its **features**. A model that predicts a category, such as yes or no, is a **classification** model.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 2. Collect the Data

    **Online Retail** is every sale of a UK online shop between 1 December 2010 and 9 December 2011. The shop sells giftware, and most of its customers are wholesalers. The Python handbook's chapter [Data](https://oim6301.github.io/handbooks/python/03-data/) uses the same file.

    > Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. <https://doi.org/10.24432/C5BW33>. Licensed CC BY 4.0.

    ▶️ The next cell downloads the file from the course website into your `data` folder the first time you run it, and reads it.
    """)
    return


@app.cell
def _(mo, pl, requests):
    _file = mo.notebook_dir().parent / "data" / "online-retail.parquet"
    if not _file.exists():
        _file.parent.mkdir(exist_ok=True)
        _reply = requests.get(
            "https://oim7510.github.io/data/online-retail/online-retail.parquet",
            timeout=60,
        )
        _reply.raise_for_status()
        _file.write_bytes(_reply.content)
    sales = pl.read_parquet(_file)
    sales
    return (sales,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Check that you got every row.** The [dataset's page](https://archive.ics.uci.edu/dataset/352/online+retail) says it has 541,909 rows, so we count ours, and read the first and last dates.
    """)
    return


@app.cell
def _(pl, sales):
    sales.select(
        pl.len().alias("rows"),
        pl.col("InvoiceDate").min().alias("first"),
        pl.col("InvoiceDate").max().alias("last"),
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 3. Clean the Data

    **Start with a data dictionary**: a table that states what each column means and its unit. This one comes from the dataset's page and from looking at the rows.

    | Column | What it is |
    |---|---|
    | `InvoiceNo` | The invoice. A number starting with `C` is a cancelled invoice |
    | `StockCode`, `Description` | The product |
    | `Quantity` | Units on this line of the invoice. Negative on a cancelled invoice |
    | `InvoiceDate` | The date and time of the invoice |
    | `UnitPrice` | The price of one unit, in pounds sterling |
    | `CustomerID` | The customer. Missing on some rows |
    | `Country` | The customer's country |

    Each row is a line on an invoice, one product in one order, and an invoice usually has several lines.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Check for missing values.** Each number below counts the missing values in one column.
    """)
    return


@app.cell
def _(sales):
    sales.null_count()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Decision: keep only the rows with a customer.** About a quarter of the rows have no `CustomerID`. We predict what a customer does, and a sale we cannot tie to a customer tells us nothing about any of them.

    **Decision: drop exact duplicates.** A row identical to another in every column, the same product on the same invoice at the same minute, is most likely the same line recorded twice.

    **Decision: drop lines with a price of zero.** Among the rows with a customer there are 40. They add nothing to what a customer spent, and the data does not say why the products on them were free, so we do not count them as purchases.

    The next cell applies the decisions in that order, and prints the number of rows after each.
    """)
    return


@app.cell
def _(pl, sales):
    _with_customer = sales.filter(pl.col("CustomerID").is_not_null())
    _without_duplicates = _with_customer.unique(maintain_order=True)
    _priced = _without_duplicates.filter(pl.col("UnitPrice") > 0)
    {
        "all rows": sales.height,
        "with a customer": _with_customer.height,
        "without duplicates": _without_duplicates.height,
        "with a price": _priced.height,
    }
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Look at the extremes before deciding they are errors.** The next cell lists the two largest quantities in the data, and the two smallest.
    """)
    return


@app.cell
def _(pl, sales):
    pl.concat(
        [sales.sort("Quantity").head(2), sales.sort("Quantity", descending=True).head(2)]
    ).select("InvoiceNo", "CustomerID", "Quantity", "UnitPrice", "InvoiceDate")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Customer 12346 ordered 74,215 units on 18 January 2011 and cancelled the order 16 minutes later, and customer 16446 did the same with 80,995 units on 9 December. If we dropped the cancelled invoices and kept the orders they cancel, these two would look like the shop's biggest buyers.

    **Decision: keep the cancelled lines, and count spending net of them.** A cancelled line has a negative quantity, so adding up quantity times price over all of a customer's lines gives what the customer kept. For when a customer bought and how many orders they placed, we count only the invoices that were not cancelled.

    The next cell builds the clean table. It turns `CustomerID` into a whole number, because it is a label and a decimal point in it means nothing, and adds the amount of each line and whether it was cancelled.
    """)
    return


@app.cell
def _(pl, sales):
    sales_clean = (
        sales.filter(pl.col("CustomerID").is_not_null())
        .unique(maintain_order=True)
        .filter(pl.col("UnitPrice") > 0)
        .with_columns(
            pl.col("CustomerID").cast(pl.Int64),
            (pl.col("Quantity") * pl.col("UnitPrice")).alias("amount"),
            pl.col("InvoiceNo").str.starts_with("C").alias("cancelled"),
        )
    )
    sales_clean
    return (sales_clean,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 4. Represent the Customers

    A model reads one row for each thing it predicts, and we predict customers, so we summarize each customer's lines into one row. Marketing has a name for the three summaries that matter most, **RFM**:

    - **Recency**: days since the customer's last purchase
    - **Frequency**: how many orders the customer placed
    - **Monetary**: how much the customer spent, net of cancellations

    We add two more: how many days the customer has been buying from the shop, and whether the customer is in the UK.

    **Decision: features come only from before the day we predict.** On 1 June, the shop knows every sale up to 31 May and nothing after. A feature computed from a later sale would use information the model cannot have when it makes a real prediction, which is called **data leakage**. Full reference: [Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html) in scikit-learn's documentation.

    ▶️ `customer_table` takes a day, the **cutoff**. It computes the features from the lines before the cutoff, and the target from the 90 days after it. A customer whose net spending is zero or less, because everything was cancelled, bought nothing, so the function leaves them out. It sorts the customers, so that the table, and every number after it, comes out the same each time you run it.
    """)
    return


@app.cell
def _(datetime, pl, sales_clean):
    def customer_table(cutoff, days=90):
        before = sales_clean.filter(pl.col("InvoiceDate") < cutoff)
        bought = pl.col("InvoiceDate").filter(~pl.col("cancelled"))
        customers = (
            before.group_by("CustomerID")
            .agg(
                (cutoff - bought.max()).dt.total_days().alias("days_since_last"),
                (cutoff - bought.min()).dt.total_days().alias("days_as_customer"),
                pl.col("InvoiceNo").filter(~pl.col("cancelled")).n_unique().alias("orders"),
                pl.col("amount").sum().round(2).alias("spend"),
                (pl.col("Country").first() == "United Kingdom").cast(pl.Int8).alias("uk"),
            )
            .filter(pl.col("orders") > 0, pl.col("spend") > 0)
        )
        buyers_after = sales_clean.filter(
            pl.col("InvoiceDate") >= cutoff,
            pl.col("InvoiceDate") < cutoff + datetime.timedelta(days=days),
            ~pl.col("cancelled"),
        )["CustomerID"]
        return customers.with_columns(
            pl.col("CustomerID").is_in(buyers_after.implode()).cast(pl.Int8).alias("bought_again")
        ).sort("CustomerID")

    return (customer_table,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Split by time.** Our model will predict the future, so we test it the same way. The **training** customers are the table on 1 June 2011, whose answers are the purchases in the 90 days from 1 June to 29 August. The **test** customers are the table on 1 September, whose answers are the purchases in the 90 days from 1 September to 29 November. No step until section 7 looks at the test customers, so their result at the end is an honest estimate of how the model does on a quarter it has never seen.
    """)
    return


@app.cell
def _(customer_table, datetime):
    training_customers = customer_table(datetime.datetime(2011, 6, 1))
    test_customers = customer_table(datetime.datetime(2011, 9, 1))
    training_customers
    return test_customers, training_customers


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    In the chart, each bar is the share of training customers who bought again, by how many orders they had placed. The last bar holds every customer with 10 orders or more. The share climbs fast over the first few orders and then flattens.
    """)
    return


@app.cell
def _(mo, pl, training_customers):
    mo.ui.altair_chart(
        training_customers.with_columns(pl.col("orders").clip(upper_bound=10))
        .group_by("orders")
        .agg(pl.col("bought_again").mean().alias("share_bought_again"))
        .sort("orders")
        .plot.bar(x="orders:O", y="share_bought_again")
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The next chart groups the same customers by the days since their last order, in steps of 30 days: the bar labeled 0 holds 0 to 29 days, and the last bar 150 days or more. The longer a customer has gone without an order, the smaller the share who bought again.
    """)
    return


@app.cell
def _(mo, pl, training_customers):
    mo.ui.altair_chart(
        training_customers.with_columns(
            (pl.col("days_since_last") // 30 * 30).clip(upper_bound=150)
        )
        .group_by("days_since_last")
        .agg(pl.col("bought_again").mean().alias("share_bought_again"))
        .sort("days_since_last")
        .plot.bar(x="days_since_last:O", y="share_bought_again")
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    A **logarithm** measures differences in percent, so going from 1 order to 2 counts as much as going from 10 to 20, which matches the flattening in the first chart. The next cell takes the logarithm of the orders and of the spending. We make every feature we may want now, and each model picks the columns it reads.
    """)
    return


@app.cell
def _(pl, test_customers, training_customers):
    def add_logs(customers):
        return customers.with_columns(
            pl.col("orders").log().alias("log_orders"),
            pl.col("spend").log().alias("log_spend"),
        )

    training_features = add_logs(training_customers)
    test_features = add_logs(test_customers)
    training_features.height, test_features.height
    return add_logs, test_features, training_features


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Set up scikit-learn once.** The models come from **scikit-learn**, a widely used Python library for this kind of machine learning.

    1. In a Terminal in the root folder of your repository, run `uv add scikit-learn statsmodels`.
    2. Run the next cell again. It imports the parts of scikit-learn this notebook uses.
    """)
    return


@app.cell
def _():
    from sklearn.dummy import DummyClassifier
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import accuracy_score
    from sklearn.model_selection import cross_val_score

    return (
        DummyClassifier,
        LogisticRegression,
        RandomForestClassifier,
        accuracy_score,
        cross_val_score,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 5. Train and Evaluate

    A model is trained, or **fit**, on rows whose answer we know, and then **predicts** the answer for rows it has not seen. To compare models without touching the test customers, we use **cross-validation**: split the training customers into five parts, train on four, measure the result on the fifth, do that five times so that each part is measured once, and average the results.

    The result we measure is the **accuracy**: the share of customers whose answer the model predicts correctly. The average over the five parts is the **validation accuracy**.

    ▶️ `validation_accuracy` takes a model and the columns it reads, and returns its validation accuracy.
    """)
    return


@app.cell
def _(cross_val_score, training_features):
    def validation_accuracy(model, columns):
        scores = cross_val_score(
            model,
            training_features.select(columns),
            training_features["bought_again"],
            cv=5,
            scoring="accuracy",
        )
        return round(float(scores.mean()), 3)

    return (validation_accuracy,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **First, a model that learns nothing.** A **baseline** is the simplest prediction you could make without a model, and a model worth using has to beat it. `DummyClassifier` predicts the answer most common among the customers it trained on, for every customer, whatever the features say.
    """)
    return


@app.cell
def _(DummyClassifier, validation_accuracy):
    first_features = ["days_since_last", "log_orders"]
    validation_accuracy(DummyClassifier(), first_features)
    return (first_features,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    About half the training customers bought again, so a baseline that always answers no is right about half the time.

    **Now a model that learns.** `LogisticRegression`, despite its name, is a classification model. It fits a line through the features, turns the line's value into a chance between 0 and 1, and predicts yes when the chance is above one half. It starts with recency and frequency.
    """)
    return


@app.cell
def _(LogisticRegression, first_features, validation_accuracy):
    validation_accuracy(LogisticRegression(), first_features)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The model is right for about 70 customers in 100, against about 51 for the baseline.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## ✏️ A · Each Feature Alone

    1. Add a cell that computes the validation accuracy of a logistic regression that reads `days_since_last` alone. *Check yourself: 0.634.*
    2. Do the same for `log_orders` alone. In a markdown cell under it, explain which of the two features tells the model more about whether a customer comes back, and the number that shows it.

    **Going further.** Change `days=90` in `customer_table` to `days=30` and run the notebook again. How do the baseline and the model change? In a markdown cell, explain why.
    """)
    return


@app.cell
def _(LogisticRegression, validation_accuracy):
    validation_accuracy(LogisticRegression(), ["days_since_last"])
    return


@app.cell
def _(LogisticRegression, validation_accuracy):
    validation_accuracy(LogisticRegression(), ["log_orders"])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    `log_orders` tells the model more about whether a customer comes back. It has validation accuracy about 0.685, while `days_since_last` alone is about 0.634.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 6. Refine

    **More features.** The next cell adds the rest of RFM, the spending, and the two other features: how long the customer has been buying, and whether they are in the UK.
    """)
    return


@app.cell
def _(LogisticRegression, first_features, validation_accuracy):
    more_features = first_features + ["log_spend", "days_as_customer", "uk"]
    validation_accuracy(LogisticRegression(), more_features)
    return (more_features,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The validation accuracy does not move. For predicting whether a customer comes back, the new features add nothing that recency and frequency do not already carry.

    **A more flexible model.** A line cannot follow a curve or a step. A **random forest** builds 100 decision trees, each asking questions such as "did the customer buy in the last 30 days?", and takes a vote among them. The next cell computes the forest's accuracy twice: its validation accuracy, and its accuracy on the training customers it learned from.
    """)
    return


@app.cell
def _(
    RandomForestClassifier,
    accuracy_score,
    more_features,
    training_features,
    validation_accuracy,
):
    forest_model = RandomForestClassifier(random_state=0).fit(
        training_features.select(more_features), training_features["bought_again"]
    )
    {
        "validation": validation_accuracy(
            RandomForestClassifier(random_state=0), more_features
        ),
        "training customers": round(
            accuracy_score(
                training_features["bought_again"],
                forest_model.predict(training_features.select(more_features)),
            ),
            3,
        ),
    }
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    On the customers it trained on, the forest is right every time. On customers it did not train on, it is right about 64 times in 100, worse than the logistic regression. Its trees grew until each one memorized its training customers, noise included, and the noise does not carry over to other customers. A model whose result on its training rows is far better than its validation result is **overfitting**, and the validation result is the number that counts.

    **Refine the model.** `min_samples_leaf=10` lets a tree split a group of customers only when each of the two new groups has at least 10 customers, so it cannot memorize single customers.
    """)
    return


@app.cell
def _(RandomForestClassifier, more_features, validation_accuracy):
    validation_accuracy(
        RandomForestClassifier(min_samples_leaf=10, random_state=0), more_features
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The limit helps the forest, and it still does not beat the logistic regression on recency and frequency alone. Your numbers for the forest may differ in the third decimal, because the forest's random choices can change between versions of scikit-learn.

    The next chart puts the three models side by side, each with two bars: its accuracy on the training customers it learned from, and its validation accuracy. The gap between a model's two bars is how much it overfits.
    """)
    return


@app.cell
def _(
    LogisticRegression,
    RandomForestClassifier,
    accuracy_score,
    alt,
    first_features,
    mo,
    more_features,
    pl,
    training_features,
    validation_accuracy,
):
    _models = {
        "logistic regression": (LogisticRegression(), first_features),
        "random forest": (RandomForestClassifier(random_state=0), more_features),
        "forest, min_samples_leaf=10": (
            RandomForestClassifier(min_samples_leaf=10, random_state=0),
            more_features,
        ),
    }
    _rows = []
    for _name, (_model, _columns) in _models.items():
        _model.fit(training_features.select(_columns), training_features["bought_again"])
        _training = accuracy_score(
            training_features["bought_again"],
            _model.predict(training_features.select(_columns)),
        )
        _rows.append({"model": _name, "customers": "training", "accuracy": _training})
        _rows.append(
            {
                "model": _name,
                "customers": "validation",
                "accuracy": validation_accuracy(_model, _columns),
            }
        )
    mo.ui.altair_chart(
        pl.DataFrame(_rows).plot.bar(
            y=alt.Y("model:N", sort=list(_models)),
            yOffset="customers:N",
            x="accuracy:Q",
            color="customers:N",
        )
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **The choice.** More features and a more flexible model did not help, so we keep the simplest model that does as well as any: the logistic regression on `first_features`. It is also the one you can read. The next cell fits it on the training customers and shows a **coefficient** for each feature.
    """)
    return


@app.cell
def _(LogisticRegression, first_features, training_features):
    chosen_model = LogisticRegression().fit(
        training_features.select(first_features), training_features["bought_again"]
    )
    dict(zip(first_features, chosen_model.coef_[0].round(3).tolist()))
    return (chosen_model,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Read the signs. The coefficient on `days_since_last` is negative: the longer since a customer's last purchase, the lower the chance they come back. The coefficient on `log_orders` is positive: the more orders, the higher the chance. Exercise B asks whether another model would change your choice.

    The next chart draws the chance the model gives a customer, by days since the last order, with a line for customers with 1, 2, 5 and 10 orders. Each line falls slowly, and the lines sit far apart: at 90 days, the chance is about 0.29 with one order and about 0.89 with ten.
    """)
    return


@app.cell
def _(chosen_model, first_features, mo, pl):
    _grid = (
        pl.DataFrame({"days_since_last": list(range(0, 181, 10))})
        .join(pl.DataFrame({"orders": [1, 2, 5, 10]}), how="cross")
        .with_columns(pl.col("orders").log().alias("log_orders"))
    )
    mo.ui.altair_chart(
        _grid.with_columns(
            pl.Series("chance", chosen_model.predict_proba(_grid.select(first_features))[:, 1])
        ).plot.line(x="days_since_last", y="chance", color="orders:N")
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## ✏️ B · Another Model

    1. Add a cell that computes the validation accuracy of `HistGradientBoostingClassifier(random_state=0)` on `more_features`. Import it from `sklearn.ensemble`. It builds its trees one after another, each correcting the errors of the ones before it. *Check yourself: about 0.66; your version of scikit-learn may give a slightly different number.*
    2. Compute its accuracy on the training customers, as the forest's cell does. Is it overfitting?
    3. In a markdown cell, name the model you would give the marketing team, and the numbers that justify it. Compare only validation accuracies: the test customers stay aside.

    **Going further.** Add a feature of your own to `customer_table`, such as the number of different products a customer bought, or the average size of their orders, and see whether it helps.
    """)
    return


@app.cell
def _(accuracy_score, more_features, training_features, validation_accuracy):
    from sklearn.ensemble import HistGradientBoostingClassifier

    boost_model = HistGradientBoostingClassifier(random_state=0).fit(
        training_features.select(more_features),
        training_features["bought_again"],
    )
    {
        "validation": validation_accuracy(
            HistGradientBoostingClassifier(random_state=0),
            more_features,
        ),
        "training customers": round(
            float(
                accuracy_score(
                    training_features["bought_again"],
                    boost_model.predict(training_features.select(more_features)),
                )
            ),
            3,
        ),
    }
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    I would give the marketing team the logistic regression on `days_since_last` and `log_orders`. It has validation accuracy about 0.695, while the boosted model reaches about 0.659 and the random forest does not beat it. The test customers remain aside until the final test.

    The histogram gradient boosting model is overfitting: its training accuracy is about 0.831, while its validation accuracy is about 0.659, a gap of 0.172 (17.2 percentage points). It predicts customers it learned from much better than customers held out during cross-validation, which suggests it learned patterns that do not carry over. Its validation accuracy, rather than its training accuracy, is the number used for comparison. The logistic regression's validation accuracy is higher by 0.036 (3.6 percentage points), and it is simpler to explain to the marketing team.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 7. The Test

    The cycle is done and the model is chosen, so now we measure it on the test customers, once: the table on 1 September, a quarter the model has never seen. This is the number to report. If we changed the model because of it, the test customers would become part of the choosing, and the number would no longer estimate how the model does on a new quarter. In the words of scikit-learn's [Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html), "test data should never be used to make choices about the model".

    The next cell measures the chosen model and, beside it, the baseline.
    """)
    return


@app.cell
def _(
    DummyClassifier,
    accuracy_score,
    chosen_model,
    first_features,
    test_features,
    training_features,
):
    _baseline = DummyClassifier().fit(
        training_features.select(first_features), training_features["bought_again"]
    )
    test_accuracy = round(
        float(
            accuracy_score(
                test_features["bought_again"],
                chosen_model.predict(test_features.select(first_features)),
            )
        ),
        3,
    )
    {
        "chosen model": test_accuracy,
        "baseline": round(
            float(
                accuracy_score(
                    test_features["bought_again"],
                    _baseline.predict(test_features.select(first_features)),
                )
            ),
            3,
        ),
        "share who bought again": round(float(test_features["bought_again"].mean()), 3),
    }
    return (test_accuracy,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The chosen model is right for about 67 test customers in 100, a little below its validation accuracy. The baseline fell further, to about 44 in 100. The test quarter runs up to Christmas, a giftware shop's busiest season, so more customers bought again than in the summer, and a baseline that always answers no is wrong more often. The model's accuracy fell much less. A model trained on one quarter and used in another is the usual situation, and it is why a model in a product is trained again as new answers arrive.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 8. A Prediction in a Product

    The data ends on 9 December 2011, and nobody in it knows who will buy in the next three months. That is the question from section 1, asked for real.

    With the test done, the product can learn from the latest quarter whose answers are known, the test customers. The next cell builds the customer table on 10 December, trains the chosen kind of model, a logistic regression on `first_features`, on the September table, and gives every customer a **chance** of buying again: `predict_proba` returns the model's chance for each answer, and the cell keeps the chance of yes.

    The table on 10 December has a `bought_again` column too, and every value in it is 0, because the data has no sales after 9 December. The cell drops it.
    """)
    return


@app.cell
def _(
    LogisticRegression,
    add_logs,
    customer_table,
    datetime,
    first_features,
    pl,
    test_features,
):
    _model = LogisticRegression().fit(
        test_features.select(first_features), test_features["bought_again"]
    )
    _today = add_logs(customer_table(datetime.datetime(2011, 12, 10))).drop("bought_again")
    customer_chances = _today.with_columns(
        pl.Series(
            "chance", _model.predict_proba(_today.select(first_features))[:, 1]
        ).round(2)
    ).select("CustomerID", "days_since_last", "orders", "spend", "chance")
    customer_chances
    return (customer_chances,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **A list for the marketing team.** The customers worth a call are the ones who spent the most and are least likely to come back. ▶️ Move the slider to choose how low a chance puts a customer on the list.
    """)
    return


@app.cell
def _(mo):
    chance_limit = mo.ui.slider(0.1, 0.9, step=0.05, value=0.5, label="Chance below")
    chance_limit
    return (chance_limit,)


@app.cell
def _(chance_limit, customer_chances, mo, pl, test_accuracy):
    _list = customer_chances.filter(pl.col("chance") < chance_limit.value).sort(
        "spend", descending=True
    )
    mo.vstack(
        [
            mo.md(
                f"**{_list.height}** of {customer_chances.height} customers have a chance below {chance_limit.value:.2f}. "
                f"In section 7, a model of this kind, trained on one quarter, was right for {test_accuracy:.0%} of customers in the next."
            ),
            _list.head(10),
        ]
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The sentence gives the test result. It is a good idea to show a number like it with every prediction, so that the person using your product knows how far to trust it.

    **The chances are probably too high.** The model learned from September to November, when 56% of customers bought again before Christmas, and it predicts for December to March. In the data, about 750 customers bought in each of January and February 2011, against 1,266 to 1,665 a month from September to November. Tell the marketing team to trust the order of the list more than the exact chances.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## ✏️ C · Your Product

    1. In a markdown cell, name something your final project's product could predict, a number or a category, the rows it would learn from, and the features it would use. If no row in your data has its answer known in advance, write that down instead: this kind of model needs one.
    2. In a markdown cell, name the baseline you would compare it with, and explain how you would test it before showing a prediction to a user.

    **Going further.** Add the model to your product: go through sections 4 to 7 on your own table, and show each prediction with its result on the test rows.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    My final project's product would predict **the number of hours someone works on a project**. The rows would be project records, and the answer would be known after the project is completed. The features would need to be known at the start, such as the planned project length, number of team members, and available project budget. This is a number rather than a category, so the placeholder data is not ready for training until these answers are available.

    The baseline would predict the average number of hours used in the training rows, rather than any project-specific feature. If this became a category question instead, the baseline would always predict the most common category. I would test it on a held-out set of later project records and report the error on that set once, without using it to change the model or features.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 9. Traditional Machine Learning and Deep Learning

    **Deep learning** trains a **neural network**, a model made of many layers of simple calculations, on large amounts of raw data. The language model in notebook 9 is one.

    The two are compared on the last slide of the topic deck [Data Science and Machine Learning](https://oim6301.github.io/topics/data-science-and-ml/slides/#/7): the data each one needs, how many rows, who makes the features, how long training takes, and whether a prediction can be explained.

    **Which to use.** For a number or a category predicted from a table, start with traditional machine learning. For text a person wrote, an image or sound, use a model someone already trained, such as the language model in notebook 9: you call it, and its makers did the training. A product can use both: a language model pulls the facts out of a sentence, and a fitted model predicts from them.

    **Going further.** scikit-learn has a small neural network, `MLPClassifier`. Compute its validation accuracy on `more_features` and compare it with the logistic regression's.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **Advanced: the same model as a table of coefficients.** scikit-learn is built for predicting. **statsmodels** is built for explaining: it fits the same logistic regression and reports each coefficient with its standard error and p-value, in the table you may know from R or a statistics course, and its formula is written the way R's `glm()` writes one. The cell fits the model on the training customers with every feature from section 6.
    """)
    return


@app.cell
def _(training_features):
    import statsmodels.formula.api as smf

    smf.logit(
        "bought_again ~ days_since_last + log_orders + log_spend"
        " + days_as_customer + uk",
        data=training_features.to_dict(as_series=False),
    ).fit(disp=0).summary()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The column `P>|z|` gives each coefficient's p-value. The p-value of `log_spend` is close to zero, so spending is related to buying again, and yet section 6 showed that adding it does not make the predictions better.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 🚀 This Week's Work

    1. **What is due is listed under *Before next session* in the post-class notes.** I post them on the session page after each class, with the sections we reached, and the checkpoint on Canvas lists the same items.
    2. **[The final project](https://oim6301.github.io/assignments/final-project/)**: the product is due Monday 12/14, and the walkthrough video is due Thursday 12/17. A model from this notebook is not required; add one only if your product has a number worth predicting.
    3. **Your personal website**: add your product's link and a sentence about it to the Projects section of `<your-github-username>.github.io`, with your GitHub username in place of `<your-github-username>`, angle brackets included.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Self-check:**

    - [ ] I can name the steps of a machine learning project, and which of them repeat as a cycle
    - [ ] I can write a data dictionary and state the cleaning decisions I made
    - [ ] I can explain what data leakage is, with an example
    - [ ] I can explain why a model that predicts the future is tested on a later period
    - [ ] I can compare a model with a baseline by its validation accuracy
    - [ ] I can tell from a model's results whether it is overfitting
    - [ ] I can explain why the test rows are used once, at the end
    - [ ] I can explain when to use traditional machine learning and when a model someone already trained
    """)
    return


if __name__ == "__main__":
    app.run()
