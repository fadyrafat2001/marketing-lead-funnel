"""Lead funnel by channel and campaign, recomputed from Synthetic_Inputs.xlsx.

Same cleaning rules as Queries.pq: a won lead counts as qualified; days to close is only valid when ClosedDate >= CreatedDate.
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "none"
matplotlib.rcParams["svg.hashsalt"] = "fixed"
import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
SRC = ROOT / "Synthetic_Inputs.xlsx"
IMG = ROOT / "images"
IMG.mkdir(exist_ok=True)
BLUE, ORANGE, GREY = "#1f4e79", "#e08a1e", "#9aa5b1"


def clean(ax, title, ylabel=""):
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(IMG / name, format="svg")
    plt.close(fig)

f = pd.read_excel(SRC, sheet_name="FactLeads")
camp = pd.read_excel(SRC, sheet_name="DimCampaign").set_index("CampaignKey")
f["Campaign"] = f.CampaignKey.map(camp.CampaignName); f["Channel"] = f.CampaignKey.map(camp.Channel)
f["Q"] = ((f.IsQualified == 1) | (f.IsWon == 1)).astype(int)
days = (pd.to_datetime(f.ClosedDate) - pd.to_datetime(f.CreatedDate)).dt.days
f["Days"] = days.where((f.IsWon == 1) & (days >= 0))

assert len(f) == 350 and f.LeadID.is_unique
assert f.Q.sum() == 140 and f.IsWon.sum() == 28 and f.Days.notna().sum() == 24
assert ((f.IsWon == 1) & (days < 0)).sum() == 4

print(f"Leads {len(f)} | qualified {f.Q.sum()} ({f.Q.mean():.1%}) | won {f.IsWon.sum()} | qualified-to-won {f.IsWon.sum()/f.Q.sum():.1%}")


def funnel(col):
    g = f.groupby(col).agg(Leads=("LeadID", "count"), Qualified=("Q", "sum"), Won=("IsWon", "sum"), Avg_Days_to_Close=("Days", "mean"), Avg_Deal_Value=("DealValue", "mean"))
    g["Share_of_Leads_Pct"] = g.Leads / g.Leads.sum() * 100
    g["Share_of_Wins_Pct"] = g.Won / g.Won.sum() * 100
    g["Qualification_Pct"] = g.Qualified / g.Leads * 100
    g["Qualified_to_Won_Pct"] = g.Won / g.Qualified.where(g.Qualified > 0) * 100
    g["Lead_to_Won_Pct"] = g.Won / g.Leads * 100
    return g.round(2)


for c in ["Channel", "Campaign"]:
    g = funnel(c); print("\n", g.to_string()); g.to_csv(ROOT / f"funnel_by_{c.lower()}.csv")
f["Region"] = f.RegionKey
print("\n", funnel("Region").to_string())
print("\nWon deal value by channel\n", f[f.IsWon == 1].groupby("Channel").DealValue.sum().to_string())
print("Lead score of won vs not won:", f.groupby("IsWon").LeadScore.mean().round(1).to_dict())

c = funnel("Channel").sort_values("Lead_to_Won_Pct")
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
x = range(len(c))
ax[0].bar([i - 0.2 for i in x], c.Share_of_Leads_Pct, 0.4, color=GREY, label="Share of leads")
ax[0].bar([i + 0.2 for i in x], c.Share_of_Wins_Pct, 0.4, color=BLUE, label="Share of wins")
ax[0].set_xticks(list(x), c.index); ax[0].legend(frameon=False); clean(ax[0], "Share of leads vs share of wins by channel (%)")
ax[1].bar(c.index, c.Avg_Days_to_Close, color=ORANGE)
for k, (v, n) in enumerate(zip(c.Avg_Days_to_Close, c.Won)): ax[1].text(k, v, f"{v:.1f} d\n(n={int(n)} won)", ha="center", va="bottom", fontsize=9)
ax[1].set_ylim(0, 75); clean(ax[1], "Average days to close (valid dates only)")
save(fig, "channel_share_and_speed.svg")

fig, ax = plt.subplots(figsize=(7, 3.8))
ax.bar(c.index, c.Lead_to_Won_Pct, color=BLUE)
for k, v in enumerate(c.Lead_to_Won_Pct): ax.text(k, v, f"{v:.1f}%", ha="center", va="bottom")
clean(ax, "Lead-to-won rate by channel (%)")
save(fig, "lead_to_won_by_channel.svg")
print("\nAll checks passed.")
