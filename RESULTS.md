# Historical non-clinical evaluation (2026-12-30)
Derived summary from the original local report and aggregate experiment. The raw source is intentionally not included.

| Group | Cases | Text divergence | Abstention |
| --- | ---: | ---: | ---: |
| Prior regression kit | 14 | 5 | 2 |
| Sequential pairs | 6 | 2 | 0 |
| 300 ms overlap | 6 | 6 | 0 |
| 800 ms overlap | 6 | 6 | 0 |
| 300 ms overlap, voice B -9 dB | 6 | 6 | 0 |
| Noise and hesitation controls | 2 | 0 | 1 |
| Total | 40 | 25 | 3 |

80 local ASR calls. 28/28 regression outputs (text and return status) matched the previous run. All 18 new overlaps had textual divergence; zero produced a localized temporal warning or abstention. In Cohere's new cases, seven unequivocal numerical errors and two ambiguous fusions required review. All nine had textual differences, so seven numerical errors are not seven fully silent failures. An observed value of twelve was omitted by both engines in one 800 ms case, where the difference was punctuation; both engines also omitted thirteen in another 800 ms case. One prior contradiction had both engines omit the second voice saying open while retaining closed and gave no alert.

Two of six sequential pairs diverged; one was an ambiguous fusion (15.50). Noise was vetoed by VAD in both engines. No compatible real overlap detector was available; temporal specificity, false positive rate and IoU cannot be measured. Original reports verified exact reconstruction of 24 mixes from 48 aligned stems; signal support is not phonetic alignment. Estimated processing total 135.72 seconds, cumulative sampled CPU time 259.17 seconds and maximum sampled working-set sum 650.9 MiB; shared pages and short-lived processes affect those estimates.

The original independent contract simulation exercised 12 failure paths, two state controls and three IoU checks. This is not real detector validation. No independent human listening was performed. The evaluation did not meet the safety criteria and did not proceed to clinical use.