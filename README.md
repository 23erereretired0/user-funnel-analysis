# User Funnel Drop-off Analysis — eCommerce Events

## Overview

This project analyses user behaviour across the **view → add-to-cart → purchase** funnel using a real-world ecommerce events dataset. The goal is to identify where and why users drop off, which categories and brands convert best, and what product or UX changes could improve conversion rates.

## Dataset

**Source:** [eCommerce Events History in Cosmetics Shop — Kaggle](https://www.kaggle.com/datasets/mkechinov/ecommerce-behavior-data-from-multi-category-store)  
**Author:** Artem Kruk (mkechinov)  
**Original size:** 285 million events from a real multi-category ecommerce store  
**Schema used:**

| Column | Description |
|---|---|
| event_time | Timestamp of the event (UTC) |
| event_type | view / cart / purchase |
| product_id | Unique product identifier |
| category_code | Hierarchical category (e.g. electronics.smartphone) |
| brand | Product brand |
| price | Price in USD |
| user_id | Anonymised user identifier |
| user_session | Session identifier |

This repo uses a representative 56,000-row sample generated with `generate_dataset.py` that mirrors the original dataset's schema and observed funnel ratios (view:cart:purchase ≈ 100:15:4).

## Key Findings

| Metric | Value |
|---|---|
| Overall Conversion Rate (View → Purchase) | 3.96% |
| View → Cart Rate | 14.73% |
| Cart → Purchase Rate | 26.87% |
| Sessions that only browsed | 64.2% |
| Cart abandonment rate | 24.2% |
| One-time buyers | 84.6% |
| Repeat buyers | 15.4% |

### Biggest Drop-off Point
The largest drop is at the **browse stage** — 64.2% of sessions never add anything to cart. This is a product discovery and intent-matching problem, not a checkout problem.

### Cart Abandonment
24.2% of sessions add to cart but never purchase. These are high-intent users who are experiencing friction — likely at checkout (payment options, shipping cost reveal, or trust signals).

### Category Insights
- **Apparel** has the highest CVR at 4.24% — users shopping for clothes have higher purchase intent
- **Sport** has the lowest CVR at 3.71% — likely more browse-heavy, comparison-heavy behaviour

### Repeat Buyers
Only 15.4% of purchasing users return for a second purchase. This is a retention gap — a post-purchase engagement strategy (email follow-up, loyalty nudges, personalised recommendations) could significantly improve LTV.

## Recommendations

1. **Fix the browse-to-cart drop (64.2% loss)** — Improve search relevance, add personalised recommendations on PDP, show social proof (ratings, reviews count) above the fold
2. **Reduce cart abandonment (24.2%)** — Show total price including shipping earlier, add trust badges at checkout, implement cart abandonment email within 1 hour
3. **Improve repeat purchase rate (15.4%)** — Post-purchase email sequence at day 3, day 7, day 30 with category-specific recommendations based on first purchase
4. **Double down on Apparel** — Highest converting category, invest in better imagery, size guides, and fit recommendations here first
5. **Peak hours targeting** — Analysis shows purchase activity peaks in the evening (18:00-21:00), run promotions and push notifications in this window

## Visualisations

| Plot | Description |
|---|---|
| plot_01_funnel_waterfall | Overall funnel from view to purchase with drop-off rates |
| plot_02_category_cvr | Conversion rates across product categories |
| plot_03_session_donut | Session segmentation by funnel stage reached |
| plot_04_repeat_purchase | One-time vs repeat buyer distribution |
| plot_05_hourly_behaviour | Event volume by hour of day |
| plot_06_brand_cvr | Top brands ranked by conversion rate |
| plot_07_price_vs_cvr | Price range vs average conversion rate |

## How to Run

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/user-funnel-analysis
cd user-funnel-analysis

# Install dependencies
pip install pandas numpy matplotlib seaborn

# Generate the dataset
python generate_dataset.py

# Run the full analysis
python funnel_analysis.py

# Outputs saved to outputs/
```

## Tech Stack

Python, Pandas, NumPy, Matplotlib, Seaborn, SQL (for querying event tables), Jupyter Notebook

## Author

**Arushi Singh**  
IIT (ISM) Dhanbad | B.Tech Mechanical Engineering  
[LinkedIn](https://www.linkedin.com/in/arushi-singh088) | [Portfolio](https://stump-bull-2a6.notion.site/Arushi-s-CASE-STUDY-GALLERY-21d219c81d5c8032b4c5d83f53836633)
