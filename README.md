# Identity and access review | 25 test accounts

**Rifat Abuelenin · Independent Python lab · 31 December 2026**

Seven of eight findings cleared in the second inventory. Guest G02 still has an overdue review. The sponsor should confirm the business need and record a decision before closing it.

[Read the three-page report](IAM_Review.pdf) · [Inspect the evidence](evidence/changes.csv) · [View dashboard source](index.html)

## Explore the results

Download and extract the project. Open **index.html** in a browser and select **Open** to isolate G02. The dashboard works offline.

| Check for enabled accounts | Initial | Remaining |
| --- | ---: | ---: |
| Administrator without an MFA requirement | 2 | 0 |
| Departed employee still enabled | 1 | 0 |
| Assigned role differs from approved role | 3 | 0 |
| Guest missing a sponsor or valid current review date | 2 | 1 |

## Reproduce the comparison

Use Python 3.10 or later with the standard library. Run from the extracted folder.

```sh
python3 review.py
python3 -m unittest -v
```

The script compares [before.csv](before.csv) and [after.csv](after.csv) by account ID and rule, using a fixed review date of 2026-12-31. It rebuilds the HTML dashboard, CSV change log and [JSON results](evidence/results.json). The PDF and [test log](evidence/tests.txt) document the original run.

Both snapshots are synthetic. The second models proposed corrections. The checks use one role per account and explicit policy fields. They do not measure inherited access, effective MFA enforcement or session revocation. No live tenant was accessed. Severity reflects lab judgments.

## References

- [NIST SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) — AC-2, AC-6 and IA-2.
- [Microsoft Learn · Require MFA for administrators](https://learn.microsoft.com/en-us/entra/identity/conditional-access/howto-conditional-access-policy-admin-mfa)
