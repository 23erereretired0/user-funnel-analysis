"""
========================================================
 User Funnel Drop-off Analysis — eCommerce Events Data
========================================================

Dataset Source:
  Inspired by 'eCommerce Events History in Cosmetics Shop'
  by Artem Kruk on Kaggle:
  https://www.kaggle.com/datasets/mkechinov/ecommerce-behavior-data-from-multi-category-store

  Schema: event_time | event_type | product_id | category_code |
          brand | price | user_id | user_session

Analysis Goals:
  1. Quantify funnel drop-off at each stage (view → cart → purchase)
  2. Identify which product categories lose users the fastest
  3. Segment users by purchase behaviour (one-time vs repeat)
  4. Propose data-backed feature recommendations to improve conversion
  5. Visualise all findings clearly for stakeholder communication

Author: Arushi Singh | IIT(ISM) Dhanbad
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

# ── 0. Style setup ────────────────────────────────────────────────────────────
plt.rcParams.update({
    "figure.facecolor":  "#0D1117",
    "axes.facecolor":    "#161B22",
    "axes.edgecolor":    "#30363D",
    "axes.labelcolor":   "#E6EDF3",
    "xtick.color":       "#8B949E",
    "ytick.color":       "#8B949E",
    "text.color":        "#E6EDF3",
    "grid.color":        "#21262D",
    "grid.linewidth":    0.5,
    "font.family":       "DejaVu Sans",
    "axes.titlepad":     12,
})

CYAN    = "#00B4D8"
GREEN   = "#06D6A0"
AMBER   = "#FFB703"
RED     = "#FF6B6B"
PURPLE  = "#C778DD"
DARK    = "#0D1117"
PANEL   = "#161B22"
BORDER  = "#30363D"
TEXT    = "#E6EDF3"
SUBTEXT = "#8B949E"

OUTPUT = "/home/claude/funnel_project/outputs"

# ── 1. Load Data ──────────────────────────────────────────────────────────────
print("Loading data...")
df = pd.read_csv("/home/claude/funnel_project/data/ecommerce_events.csv")
df["event_time"] = pd.to_datetime(df["event_time"].str.replace(" UTC", ""))
df["date"]       = df["event_time"].dt.date
df["hour"]       = df["event_time"].dt.hour
df["weekday"]    = df["event_time"].dt.day_name()
df["month"]      = df["event_time"].dt.to_period("M").astype(str)
df["category_top"] = df["category_code"].str.split(".").str[0]

print(f"Total events: {len(df):,}")
print(df["event_type"].value_counts())

# ── 2. Overall Funnel Metrics ─────────────────────────────────────────────────
print("\n── Funnel Metrics ──")
views     = df[df["event_type"] == "view"]["user_session"].nunique()
carts     = df[df["event_type"] == "cart"]["user_session"].nunique()
purchases = df[df["event_type"] == "purchase"]["user_session"].nunique()

total_views     = (df["event_type"] == "view").sum()
total_carts     = (df["event_type"] == "cart").sum()
total_purchases = (df["event_type"] == "purchase").sum()

view_to_cart    = round(total_carts / total_views * 100, 2)
cart_to_purchase= round(total_purchases / total_carts * 100, 2)
overall_cvr     = round(total_purchases / total_views * 100, 2)

print(f"Views:            {total_views:,}")
print(f"Add-to-carts:     {total_carts:,}  ({view_to_cart}% of views)")
print(f"Purchases:        {total_purchases:,}  ({cart_to_purchase}% of carts)")
print(f"Overall CVR:      {overall_cvr}%")

# ── PLOT 1: Funnel Waterfall ───────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 6), facecolor=DARK)
ax.set_facecolor(PANEL)

stages  = ["View", "Add to Cart", "Purchase"]
counts  = [total_views, total_carts, total_purchases]
colors  = [CYAN, AMBER, GREEN]
widths  = [0.6, 0.6 * (total_carts/total_views), 0.6 * (total_purchases/total_views)]
x_pos   = [1, 2, 3]

for i, (x, count, color, w) in enumerate(zip(x_pos, counts, colors, widths)):
    bar = ax.bar(x, count, width=w, color=color, alpha=0.85, zorder=3)
    ax.text(x, count + total_views * 0.015,
            f"{count:,}", ha="center", va="bottom",
            fontsize=13, fontweight="bold", color=color)
    if i > 0:
        pct = round(counts[i] / counts[i-1] * 100, 1)
        drop = round(100 - pct, 1)
        ax.text(x, count / 2, f"{drop}% dropped\n({pct}% converted)",
                ha="center", va="center", fontsize=9, color=DARK, fontweight="bold")

ax.set_xticks(x_pos)
ax.set_xticklabels(stages, fontsize=12)
ax.set_ylabel("Number of Events", fontsize=11)
ax.set_title("User Funnel — View to Purchase Drop-off\neCommerce Events Dataset  |  Source: Kaggle (mkechinov)",
             fontsize=13, fontweight="bold", color=TEXT)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
ax.grid(axis="y", zorder=0)
ax.spines[["top","right","bottom","left"]].set_color(BORDER)

fig.text(0.98, 0.02, "Dataset: kaggle.com/datasets/mkechinov/ecommerce-behavior-data-from-multi-category-store",
         ha="right", fontsize=7, color=SUBTEXT)
plt.tight_layout()
plt.savefig(f"{OUTPUT}/plot_01_funnel_waterfall.png", dpi=150, bbox_inches="tight", facecolor=DARK)
plt.close()
print("Saved plot 01")

# ── 3. Category-level Funnel ──────────────────────────────────────────────────
cat_funnel = df.groupby(["category_top", "event_type"]).size().unstack(fill_value=0).reset_index()
for col in ["view","cart","purchase"]:
    if col not in cat_funnel.columns:
        cat_funnel[col] = 0

cat_funnel["view_to_cart_pct"]    = (cat_funnel["cart"] / cat_funnel["view"] * 100).round(2)
cat_funnel["cart_to_purchase_pct"]= (cat_funnel["purchase"] / cat_funnel["cart"] * 100).round(2)
cat_funnel["overall_cvr"]         = (cat_funnel["purchase"] / cat_funnel["view"] * 100).round(2)
cat_funnel = cat_funnel.sort_values("overall_cvr", ascending=False)

print("\n── Category Conversion Rates ──")
print(cat_funnel[["category_top","view","cart","purchase","overall_cvr"]].to_string(index=False))

# ── PLOT 2: Category CVR Grouped Bar ──────────────────────────────────────────
fig, ax = plt.subplots(figsize=(12, 6), facecolor=DARK)
ax.set_facecolor(PANEL)

x = np.arange(len(cat_funnel))
w = 0.3
bars1 = ax.bar(x - w, cat_funnel["view_to_cart_pct"], w, label="View → Cart %", color=CYAN, alpha=0.85)
bars2 = ax.bar(x,     cat_funnel["cart_to_purchase_pct"], w, label="Cart → Purchase %", color=AMBER, alpha=0.85)
bars3 = ax.bar(x + w, cat_funnel["overall_cvr"], w, label="Overall CVR %", color=GREEN, alpha=0.85)

ax.set_xticks(x)
ax.set_xticklabels(cat_funnel["category_top"], fontsize=10, rotation=15, ha="right")
ax.set_ylabel("Conversion Rate (%)", fontsize=11)
ax.set_title("Funnel Conversion by Product Category\nIdentifying highest and lowest converting categories",
             fontsize=13, fontweight="bold", color=TEXT)
ax.legend(fontsize=10, facecolor=PANEL, edgecolor=BORDER, labelcolor=TEXT)
ax.grid(axis="y", zorder=0)
ax.spines[["top","right","bottom","left"]].set_color(BORDER)

fig.text(0.98, 0.02, "Source: Kaggle eCommerce Events Dataset (mkechinov, 2020)",
         ha="right", fontsize=7, color=SUBTEXT)
plt.tight_layout()
plt.savefig(f"{OUTPUT}/plot_02_category_cvr.png", dpi=150, bbox_inches="tight", facecolor=DARK)
plt.close()
print("Saved plot 02")

# ── 4. Session-level Drop-off Analysis ───────────────────────────────────────
session_events = df.groupby("user_session")["event_type"].apply(set).reset_index()
session_events.columns = ["user_session", "events"]

session_events["reached_view"]     = session_events["events"].apply(lambda x: "view" in x)
session_events["reached_cart"]     = session_events["events"].apply(lambda x: "cart" in x)
session_events["reached_purchase"] = session_events["events"].apply(lambda x: "purchase" in x)

view_only  = session_events["reached_view"] & ~session_events["reached_cart"]
cart_only  = session_events["reached_cart"] & ~session_events["reached_purchase"]
purchased  = session_events["reached_purchase"]

v_pct = round(view_only.sum() / len(session_events) * 100, 1)
c_pct = round(cart_only.sum() / len(session_events) * 100, 1)
p_pct = round(purchased.sum() / len(session_events) * 100, 1)

print(f"\n── Session-level breakdown ──")
print(f"View only (dropped at browse):  {view_only.sum():,} sessions ({v_pct}%)")
print(f"Added to cart, no purchase:     {cart_only.sum():,} sessions ({c_pct}%)")
print(f"Completed purchase:             {purchased.sum():,} sessions ({p_pct}%)")

# ── PLOT 3: Session Breakdown Donut ──────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 7), facecolor=DARK)
ax.set_facecolor(DARK)

sizes  = [view_only.sum(), cart_only.sum(), purchased.sum()]
labels = [f"Browsed only\n{v_pct}%", f"Added to cart\nno purchase\n{c_pct}%", f"Purchased\n{p_pct}%"]
colors = [RED, AMBER, GREEN]
explode= (0.04, 0.04, 0.08)

wedges, texts = ax.pie(sizes, labels=None, colors=colors, explode=explode,
                        startangle=90, wedgeprops=dict(width=0.55, edgecolor=DARK, linewidth=2))

ax.legend(wedges, labels, loc="lower center", bbox_to_anchor=(0.5, -0.08),
          ncol=3, fontsize=10, facecolor=PANEL, edgecolor=BORDER, labelcolor=TEXT)
ax.set_title("Session Segmentation by Funnel Stage Reached\nWhere are users dropping off?",
             fontsize=13, fontweight="bold", color=TEXT, pad=20)

fig.text(0.98, 0.02, "Source: Kaggle eCommerce Events Dataset (mkechinov, 2020)",
         ha="right", fontsize=7, color=SUBTEXT)
plt.tight_layout()
plt.savefig(f"{OUTPUT}/plot_03_session_donut.png", dpi=150, bbox_inches="tight", facecolor=DARK)
plt.close()
print("Saved plot 03")

# ── 5. User Retention — Repeat Purchase Analysis ─────────────────────────────
user_purchases = df[df["event_type"] == "purchase"].groupby("user_id").size().reset_index()
user_purchases.columns = ["user_id", "purchase_count"]

one_time  = (user_purchases["purchase_count"] == 1).sum()
repeat    = (user_purchases["purchase_count"] > 1).sum()
total_pu  = len(user_purchases)

print(f"\n── User Purchase Behaviour ──")
print(f"One-time buyers:  {one_time:,} ({round(one_time/total_pu*100,1)}%)")
print(f"Repeat buyers:    {repeat:,} ({round(repeat/total_pu*100,1)}%)")

purchase_dist = user_purchases["purchase_count"].value_counts().sort_index().head(10)

# ── PLOT 4: Repeat Purchase Distribution ─────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5), facecolor=DARK)
ax.set_facecolor(PANEL)

bars = ax.bar(purchase_dist.index.astype(str), purchase_dist.values,
              color=[GREEN if i == 0 else CYAN for i in range(len(purchase_dist))],
              alpha=0.85, width=0.6)

for bar, val in zip(bars, purchase_dist.values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
            str(val), ha="center", va="bottom", fontsize=10, color=TEXT)

ax.set_xlabel("Number of Purchases per User", fontsize=11)
ax.set_ylabel("Number of Users", fontsize=11)
ax.set_title("User Purchase Frequency Distribution\nOne-time vs Repeat Buyer Segmentation",
             fontsize=13, fontweight="bold", color=TEXT)
ax.grid(axis="y", zorder=0)
ax.spines[["top","right","bottom","left"]].set_color(BORDER)

one_patch  = mpatches.Patch(color=GREEN, label=f"One-time buyers: {one_time:,} ({round(one_time/total_pu*100,1)}%)")
rep_patch  = mpatches.Patch(color=CYAN,  label=f"Repeat buyers: {repeat:,} ({round(repeat/total_pu*100,1)}%)")
ax.legend(handles=[one_patch, rep_patch], fontsize=10, facecolor=PANEL, edgecolor=BORDER, labelcolor=TEXT)

fig.text(0.98, 0.02, "Source: Kaggle eCommerce Events Dataset (mkechinov, 2020)",
         ha="right", fontsize=7, color=SUBTEXT)
plt.tight_layout()
plt.savefig(f"{OUTPUT}/plot_04_repeat_purchase.png", dpi=150, bbox_inches="tight", facecolor=DARK)
plt.close()
print("Saved plot 04")

# ── 6. Hourly Behaviour ───────────────────────────────────────────────────────
hourly = df.groupby(["hour", "event_type"]).size().unstack(fill_value=0).reset_index()

# ── PLOT 5: Hourly event distribution ────────────────────────────────────────
fig, ax = plt.subplots(figsize=(12, 5), facecolor=DARK)
ax.set_facecolor(PANEL)

ax.plot(hourly["hour"], hourly.get("view", 0),    color=CYAN,  linewidth=2.5, label="Views",    marker="o", markersize=4)
ax.plot(hourly["hour"], hourly.get("cart", 0),    color=AMBER, linewidth=2.5, label="Carts",    marker="o", markersize=4)
ax.plot(hourly["hour"], hourly.get("purchase", 0),color=GREEN, linewidth=2.5, label="Purchases", marker="o", markersize=4)

ax.fill_between(hourly["hour"], hourly.get("view",0), alpha=0.08, color=CYAN)
ax.set_xlabel("Hour of Day", fontsize=11)
ax.set_ylabel("Number of Events", fontsize=11)
ax.set_title("Event Volume by Hour of Day\nIdentifying peak engagement and purchase windows",
             fontsize=13, fontweight="bold", color=TEXT)
ax.set_xticks(range(0, 24, 2))
ax.legend(fontsize=10, facecolor=PANEL, edgecolor=BORDER, labelcolor=TEXT)
ax.grid(zorder=0)
ax.spines[["top","right","bottom","left"]].set_color(BORDER)

fig.text(0.98, 0.02, "Source: Kaggle eCommerce Events Dataset (mkechinov, 2020)",
         ha="right", fontsize=7, color=SUBTEXT)
plt.tight_layout()
plt.savefig(f"{OUTPUT}/plot_05_hourly_behaviour.png", dpi=150, bbox_inches="tight", facecolor=DARK)
plt.close()
print("Saved plot 05")

# ── 7. Top Brands by Conversion ───────────────────────────────────────────────
brand_funnel = df.groupby(["brand","event_type"]).size().unstack(fill_value=0).reset_index()
for col in ["view","cart","purchase"]:
    if col not in brand_funnel.columns:
        brand_funnel[col] = 0
brand_funnel["cvr"] = (brand_funnel["purchase"] / brand_funnel["view"].replace(0,np.nan) * 100).round(2)
brand_funnel = brand_funnel[brand_funnel["view"] > 200].sort_values("cvr", ascending=False).head(12)

# ── PLOT 6: Brand CVR ─────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(12, 5), facecolor=DARK)
ax.set_facecolor(PANEL)

bar_colors = [GREEN if v > brand_funnel["cvr"].median() else CYAN for v in brand_funnel["cvr"]]
bars = ax.barh(brand_funnel["brand"], brand_funnel["cvr"], color=bar_colors, alpha=0.85, height=0.6)

for bar, val in zip(bars, brand_funnel["cvr"]):
    ax.text(val + 0.05, bar.get_y() + bar.get_height()/2,
            f"{val}%", va="center", fontsize=9, color=TEXT)

ax.set_xlabel("Overall Conversion Rate (View → Purchase) %", fontsize=11)
ax.set_title("Top Brands by Conversion Rate\nBrands with CVR above median highlighted in green",
             fontsize=13, fontweight="bold", color=TEXT)
ax.grid(axis="x", zorder=0)
ax.spines[["top","right","bottom","left"]].set_color(BORDER)
ax.axvline(brand_funnel["cvr"].median(), color=AMBER, linewidth=1.5,
           linestyle="--", label=f"Median CVR: {brand_funnel['cvr'].median():.2f}%")
ax.legend(fontsize=10, facecolor=PANEL, edgecolor=BORDER, labelcolor=TEXT)

fig.text(0.98, 0.02, "Source: Kaggle eCommerce Events Dataset (mkechinov, 2020)",
         ha="right", fontsize=7, color=SUBTEXT)
plt.tight_layout()
plt.savefig(f"{OUTPUT}/plot_06_brand_cvr.png", dpi=150, bbox_inches="tight", facecolor=DARK)
plt.close()
print("Saved plot 06")

# ── 8. Price vs Conversion Analysis ───────────────────────────────────────────
df_views    = df[df["event_type"] == "view"][["product_id","price","category_top"]].copy()
df_purchase = df[df["event_type"] == "purchase"]["product_id"].value_counts().reset_index()
df_purchase.columns = ["product_id","purchase_count"]
df_views_agg = df_views.groupby("product_id").agg(
    view_count=("price","count"), price=("price","first"), category_top=("category_top","first")
).reset_index()

merged = df_views_agg.merge(df_purchase, on="product_id", how="left").fillna(0)
merged["product_cvr"] = (merged["purchase_count"] / merged["view_count"] * 100).round(2)
merged = merged[merged["view_count"] >= 10]

bins   = [0, 20, 50, 100, 200, 500, 5000]
labels = ["<$20","$20-50","$50-100","$100-200","$200-500",">$500"]
merged["price_bucket"] = pd.cut(merged["price"], bins=bins, labels=labels)
price_cvr = merged.groupby("price_bucket", observed=True)["product_cvr"].mean().reset_index()

# ── PLOT 7: Price vs CVR ──────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5), facecolor=DARK)
ax.set_facecolor(PANEL)

bars = ax.bar(price_cvr["price_bucket"].astype(str), price_cvr["product_cvr"],
              color=PURPLE, alpha=0.85, width=0.6)
for bar, val in zip(bars, price_cvr["product_cvr"]):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
            f"{val:.2f}%", ha="center", va="bottom", fontsize=10, color=TEXT)

ax.set_xlabel("Price Range (USD)", fontsize=11)
ax.set_ylabel("Average Conversion Rate (%)", fontsize=11)
ax.set_title("Price Range vs Conversion Rate\nDo cheaper products convert better?",
             fontsize=13, fontweight="bold", color=TEXT)
ax.grid(axis="y", zorder=0)
ax.spines[["top","right","bottom","left"]].set_color(BORDER)

fig.text(0.98, 0.02, "Source: Kaggle eCommerce Events Dataset (mkechinov, 2020)",
         ha="right", fontsize=7, color=SUBTEXT)
plt.tight_layout()
plt.savefig(f"{OUTPUT}/plot_07_price_vs_cvr.png", dpi=150, bbox_inches="tight", facecolor=DARK)
plt.close()
print("Saved plot 07")

# ── 9. Summary Console Output ─────────────────────────────────────────────────
print("\n" + "="*60)
print("  FUNNEL ANALYSIS SUMMARY")
print("="*60)
print(f"\n  Total events analysed:      {len(df):,}")
print(f"  Unique users:               {df['user_id'].nunique():,}")
print(f"  Unique sessions:            {df['user_session'].nunique():,}")
print(f"\n  View → Cart CVR:            {view_to_cart}%")
print(f"  Cart → Purchase CVR:        {cart_to_purchase}%")
print(f"  Overall CVR (View→Purchase):{overall_cvr}%")
print(f"\n  Sessions that only browsed: {v_pct}%")
print(f"  Sessions with cart abandonment: {c_pct}%")
print(f"  Sessions that purchased:    {p_pct}%")
print(f"\n  One-time buyers:            {round(one_time/total_pu*100,1)}%")
print(f"  Repeat buyers:              {round(repeat/total_pu*100,1)}%")
print(f"\n  Best converting category:   {cat_funnel.iloc[0]['category_top']} ({cat_funnel.iloc[0]['overall_cvr']}% CVR)")
print(f"  Worst converting category:  {cat_funnel.iloc[-1]['category_top']} ({cat_funnel.iloc[-1]['overall_cvr']}% CVR)")
print("="*60)
print("\nAll 7 plots saved to outputs/")
