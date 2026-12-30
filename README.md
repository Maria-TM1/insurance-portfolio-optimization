# Home insurance portfolio optimisation

An independent Python case study using fully synthetic data. Given an existing
book and eight new home insurance applications, which policies should an
underwriter accept to maximise expected underwriting margin within a risk appetite?

## Start here: where the numbers come from

Imagine an insurer with an existing book of home policies. Eight households apply
for cover and the insurer can accept up to four. Each row in
[`applications.csv`](applications.csv) represents one application. All inputs
were invented for this exercise. They do not come from an insurer or customer records.

Take **C02**, a coastal home. Its annual premium is €790, its assumed annual
claim frequency is 0.08, the average claim costs €3,000, and annual expenses
are €95. In a group of 100 comparable policies, 0.08 means we expect about
eight claims per year. Spread over those 100 policies, expected claims
cost €240 per policy. The expected annual margin is **€790 − €240 − €95 = €455**.

We also assign C02 **€1,300 in claims under an illustrative adverse scenario**.
That amount is a separate input, chosen for the exercise. The existing book
contributes €3,500 in the same scenario. The model adds the amounts for the
accepted applications and checks the total against the €9,000 limit.

## What the chart shows

| How we choose | New policies | Expected extra margin | Total stressed claims | Within both risk limits? |
|---|---:|---:|---:|:---:|
| Highest margin first | 4 | €1,820 | €11,100 | No |
| Highest margin first, checking limits at each step | 2 | €933 | €8,550 | Yes |
| Optimise the whole selection | 4 | €1,674 | €8,600 | Yes |

![Expected margin and stressed claims by strategy](results/comparison.svg)

The optimal selection is **C02, C03, I01 and U01**. Their margins sum to
**€455 + €432 + €403 + €384 = €1,674**. Their scenario losses add up to
**€1,300 + €1,250 + €1,250 + €1,300 = €5,100**. Adding the existing book's
€3,500 gives **€8,600**, below the €9,000 cap. Coastal insured value reaches
€220,000, exactly the regional cap. The chart shows the stress cap and the
[comparison table](results/comparison.csv) also checks exposure by region.

**Takeaway:** the individually most profitable policy, C01, uses enough
coastal exposure and stress capacity to block a more profitable mix. The
optimised selection adds **€741 in expected margin** over the rule that
checks the caps one application at a time. This is a result for the toy data.

## Reproduce

With Python 3.11 or later, run:

```sh
python -m pip install -r requirements.txt
python portfolio.py
```

See [the comparison table](results/comparison.csv) for selected policies and
constraint checks.

## Model

Each application has a binary acceptance decision. The objective maximises
incremental expected margin: premium minus expected claims (annual frequency
times mean claim severity) minus operating expense. The portfolio can add at
most four policies. Total insured value per region, including the existing
book, is capped at €220k. Aggregate claims in one prescribed adverse scenario
are capped at €9,000, including €3,500 from the existing book.

The benchmarks rank applications by individual margin. The first takes the
top four regardless of risk, while the second checks every limit after each
acceptance. The mixed-integer linear programme optimises the joint selection.
The synthetic inputs are intentionally designed to show where a greedy
approach can miss a better combination.

## Limitations

The scenario amounts are illustrative inputs. They are neither estimated
tail probabilities nor a regulatory capital calculation. The model omits
reinsurance, calibration against claims history and uncertainty in premiums
and losses. A production extension would validate loss assumptions, use several
correlated stress scenarios and check how selections change under revised limits.
