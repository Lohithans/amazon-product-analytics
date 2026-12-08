
from flask import Flask, render_template, Response, request, redirect, url_for
import pandas as pd
import re
import os
import io

app = Flask(__name__)

# Dataset location
DATASET = os.path.join(
    os.path.dirname(__file__),
    "amazon_cleaned.csv"
)


# Convert prices, ratings and percentages into numbers
def clean_number(value):
    if pd.isna(value):
        return 0

    value = str(value).replace(",", "").replace("₹", "").strip()
    match = re.search(r"-?\d+(?:\.\d+)?", value)

    return float(match.group()) if match else 0


# Convert long category paths into readable category names
def clean_category(value):
    if pd.isna(value) or not str(value).strip():
        return "Unknown"

    # Take the final category from the full category path
    parts = re.split(r"[|>/]+", str(value))
    category = parts[-1].strip()

    # Add spaces between joined words
    category = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", category)

    # Improve common abbreviations
    replacements = {
        "Usb": "USB",
        "Usbc": "USB-C",
        "Hdmi": "HDMI",
        "Pc": "PC",
        "Wi Fi": "Wi-Fi"
    }

    for old, new in replacements.items():
        category = re.sub(rf"\b{old}\b", new, category, flags=re.IGNORECASE)

    return category.strip()


# Load and clean dataset
def load_data():
    df = pd.read_csv(DATASET, encoding="utf-8-sig")

    df.columns = [
        col.strip().lower().replace(" ", "_")
        for col in df.columns
    ]

    aliases = {
        "product_name": ["product_name", "product"],
        "category": ["category", "product_category", "main_category"],
        "actual_price": ["actual_price", "original_price"],
        "discounted_price": ["discounted_price", "discount_price"],
        "discount_percentage": [
            "discount_percentage",
            "discount_percent",
            "discount"
        ],
        "rating": ["rating", "product_rating"]
    }

    for standard, possible_names in aliases.items():
        for name in possible_names:
            if name in df.columns:
                df[standard] = df[name]
                break

        if standard not in df.columns:
            df[standard] = (
                "Unknown"
                if standard in ["product_name", "category"]
                else 0
            )

    # Clean text fields
    df["product_name"] = (
        df["product_name"].fillna("Unknown").astype(str).str.strip()
    )

    # Preserve the original category path and create a readable category
    df["original_category"] = df["category"]
    df["category"] = df["category"].apply(clean_category)

    # Clean numeric columns
    numeric_columns = [
        "actual_price",
        "discounted_price",
        "discount_percentage",
        "rating"
    ]

    for column in numeric_columns:
        df[column] = df[column].apply(clean_number)

    # Calculate discount percentage if missing or invalid
    calculated = (
        (df["actual_price"] - df["discounted_price"])
        / df["actual_price"].replace(0, float("nan"))
    ) * 100

    invalid_discount = (
        (df["discount_percentage"] <= 0)
        | (df["discount_percentage"] > 100)
    )

    df.loc[invalid_discount, "discount_percentage"] = calculated

    df["discount_percentage"] = (
        df["discount_percentage"]
        .fillna(0)
        .clip(0, 100)
    )

    return df


# Apply search and filters

  
def filter_data(df):
    filtered_df = df.copy()

    # Search by product name
    search = request.args.get("search", "").strip()

    if search:
        filtered_df = filtered_df[
            filtered_df["product_name"].str.contains(
                search, case=False, na=False
            )
        ]

    # Category filter
    category = request.args.get("category", "").strip()

    if category:
        filtered_df = filtered_df[
            filtered_df["category"] == category
        ]

    # Minimum discount filter
    try:
        minimum_discount = float(
            request.args.get("minimum_discount", "0") or 0
        )
    except ValueError:
        minimum_discount = 0

    minimum_discount = max(0, min(100, minimum_discount))

    filtered_df = filtered_df[
        filtered_df["discount_percentage"] >= minimum_discount
    ]

    # Minimum rating filter
    try:
        minimum_rating = float(
            request.args.get("minimum_rating", "0") or 0
        )
    except ValueError:
        minimum_rating = 0

    minimum_rating = max(0, min(5, minimum_rating))

    filtered_df = filtered_df[
        filtered_df["rating"] >= minimum_rating
    ]

    return filtered_df
  


# Convert dataframe rows into template-friendly dictionaries
def get_product_list(df):
    products = []

    for _, row in df.iterrows():
        products.append({
            "product_name": str(row["product_name"]),
            "category": str(row["category"]),
            "actual_price": round(row["actual_price"], 2),
            "discounted_price": round(row["discounted_price"], 2),
            "discount_percentage": round(
                row["discount_percentage"], 2
            ),
            "rating": round(row["rating"], 2)
        })

    return products


# Common dashboard information
def get_dashboard_data():
    df = load_data()

    total_products = len(df)

    avg_discount = round(
        df["discount_percentage"].mean(), 2
    ) if total_products else 0

    avg_rating = round(
        df["rating"].mean(), 2
    ) if total_products else 0

    highest_discount = round(
        df["discount_percentage"].max(), 2
    ) if total_products else 0

    categories = sorted(df["category"].dropna().unique().tolist())

    return {
        "df": df,
        "total_products": total_products,
        "avg_discount": avg_discount,
        "avg_rating": avg_rating,
        "highest_discount": highest_discount,
        "categories": categories
    }


# Home page redirects to Dashboard
@app.route("/")
def home():
    return redirect(url_for("dashboard"))


# PAGE 1: DASHBOARD
@app.route("/dashboard")
def dashboard():
    data = get_dashboard_data()

    return render_template(
        "dashboard.html",
        active_page="dashboard",
        total_products=data["total_products"],
        avg_discount=data["avg_discount"],
        avg_rating=data["avg_rating"],
        highest_discount=data["highest_discount"]
    )


# PAGE 2: OVERVIEW
@app.route("/overview")
def overview():
    data = get_dashboard_data()
    df = data["df"]

    labels = ["0-20%", "21-40%", "41-60%", "61-80%", "81-100%"]

    discount_groups = pd.cut(
        df["discount_percentage"],
        bins=[0, 20, 40, 60, 80, 100.01],
        labels=labels,
        include_lowest=True
    )

    discount_counts = (
        discount_groups.value_counts()
        .reindex(labels, fill_value=0)
    )

    category_counts = (
        df["category"].value_counts().head(8)
    )

    return render_template(
        "overview.html",
        active_page="overview",
        discount_labels=labels,
        discount_values=discount_counts.tolist(),
        category_labels=category_counts.index.tolist(),
        category_values=category_counts.tolist(),
        total_products=data["total_products"],
        avg_discount=data["avg_discount"]
    )



# PAGE 3: BEST DISCOUNTS

@app.route("/best-discounts")
def best_discounts():
    data = get_dashboard_data()

    # Top 20 products with highest discounts
    best_df = (
        data["df"]
        .sort_values("discount_percentage", ascending=False)
        .head(20)
    )

    # Top 10 highest-rated products
    best_rated_df = (
        data["df"]
        .dropna(subset=["rating"])
        .sort_values(
            ["rating", "rating_count"],
            ascending=[False, False]
        )
        .head(10)
    )

    # Top 10 products for charts
    chart_df = best_df.head(10).copy()

    # Pricing Comparison Chart
    pricing_chart_data = {
        "labels": [
            str(name)[:25]
            for name in chart_df["product_name"]
        ],
        "actual_prices": (
            chart_df["actual_price"].fillna(0).round(2).tolist()
        ),
        "discounted_prices": (
            chart_df["discounted_price"].fillna(0).round(2).tolist()
        ),
        "savings": (
            (
                chart_df["actual_price"].fillna(0)
                - chart_df["discounted_price"].fillna(0)
            ).round(2).tolist()
        )
    }

    # Discount Percentage Chart
    discount_chart_data = {
        "labels": [
            str(name)[:25]
            for name in chart_df["product_name"]
        ],
        "values": (
            chart_df["discount_percentage"].fillna(0).round(2).tolist()
        )
    }

    return render_template(
        "best_discounts.html",
        active_page="best-discounts",
        best_products=get_product_list(best_df),
        best_rated_products=get_product_list(best_rated_df),
        pricing_chart_data=pricing_chart_data,
        discount_chart_data=discount_chart_data
    )

# PAGE 4: PRODUCTS

@app.route("/products")
def products_page():
    data = get_dashboard_data()

    filtered_df = filter_data(data["df"])

    return render_template(
        "products.html",
        active_page="products",
        categories=data["categories"],
        selected_category=request.args.get("category", ""),
        search=request.args.get("search", ""),
        minimum_discount=request.args.get("minimum_discount", "0"),
        minimum_rating=request.args.get("minimum_rating", "0"),
        filtered_count=len(filtered_df),
        products=get_product_list(filtered_df.head(300))
        
    )



# DOWNLOAD FILTERED PRODUCT DATA
@app.route("/download")
def download():
    df = load_data()
    filtered_df = filter_data(df)

    output = io.StringIO()
    filtered_df.to_csv(output, index=False)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=amazon_product_analysis.csv"
        }
    )


if __name__ == "__main__":
    app.run(debug=True)
