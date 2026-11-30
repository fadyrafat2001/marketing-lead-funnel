# Marketing lead funnel and channel quality

> Synthetic case study. The data is fictional and was generated for this project. Analysis in Python (pandas); a Power BI draft is also included but not tested (see "Power BI status").

## Business question
Which acquisition channels turn leads into won deals most effectively and fastest, regardless of how many leads they bring?

## Key findings
- **Funnel:** 350 leads, 140 qualified (40.0%), 28 won. Qualified-to-won rate is 20.0%.
- **Referral wins the most from the fewest leads:** 11.4% of leads, 39.3% of wins. Lead-to-won rate 27.5%, 20.9 days to close on average.
- **Paid Search brings the most leads and few wins:** 34.3% of leads, 14.3% of wins. Lead-to-won rate 3.3%, 42.0 days.
- **Email:** 8.2% in 52.7 days. **Webinar:** 5.0% in 54.7 days.
- **By campaign:** Customer Referral (28.0%) and Partner Referral (26.7%) lead. Search-Generic is lowest among campaigns with wins (2.9%). Webinar-Pilot has 10 leads and none qualified.
- **Won deal value:** Referral EGP 114,430, Email 109,180, Paid Search 38,550, Webinar 33,690. Average deal EGP 10,566.
- Won leads had an average lead score of 78.8 against 50.1 for the rest.

![channel share and speed](images/channel_share_and_speed.svg)
![lead to won by channel](images/lead_to_won_by_channel.svg)

## Method
Cleaning rules (same as `Queries.pq`):
- 5 won leads were flagged unqualified. They are counted as qualified: 135 becomes 140, and the qualified-to-won rate moves from 20.7% to 20.0%.
- 4 won deals have a close date before the created date. Their days-to-close is left blank, so average days to close uses the 24 valid deals. The deals still count as won.
- A campaign with no qualified leads shows a blank rate, not 0%.

## Validation
`analysis.py` asserts 350 unique leads, 140 qualified, 28 won, 24 valid close times and 4 invalid ones. The checks pass. `Expected_Results.json` holds the same reference figures.

## What I would check next
1. Compare cost per won deal by channel: no spend data is in this file.
2. Test what makes Paid Search leads convert poorly.
3. Check whether Referral can scale, or whether it only works at this volume.

## Limits
Small synthetic sample. Channel differences show association, not cause. Paid Search and Webinar each have only 4 wins, so their rates and close times are unstable. Referral leads may be better because they arrive already qualified by a person.

## Files
`Synthetic_Inputs.xlsx`, `analysis.py`, `Expected_Results.json`, `Queries.pq`, `Measures.dax`, `.pbix` draft.

## Run it
```
pip install -r requirements.txt
python analysis.py
```
Reads `Synthetic_Inputs.xlsx`, runs the checks, prints the tables, and writes the CSV summaries and the charts in `images/`.

## Power BI status
A generated `.pbix` draft is included. It has not been opened or tested in Power BI Desktop, and the M and DAX in `Queries.pq` and `Measures.dax` have not been run there. Relationships, refresh, visuals and slicers still need native testing. Every number in this README comes from `analysis.py` (pandas), not from Power BI.

---
Synthetic data, prepared with assistant support. Not prior independent work and not a real company engagement. No employer or customer data is included.
