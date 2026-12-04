English translation of `predictions_20261204.md` (Japanese original; sha256 b29421c386929d7ed26bdb3f1bdf8dd8cd8ba32f8377fb9e60212842871c8852).
The Japanese original is the text that was fixed before tabulation. This translation was made on 2026-12-04, after the analysis, and adds nothing to it.

# Predictions fixed in advance (fixed version), 2026-12-04

This version is the fixed one. The time of fixing is the commit time of the git commit that contains this file. The predictions themselves remain as they were entered on 2026-12-03 and were not changed at the fixing. The only addition is the "scoring thresholds" at the end.

These are predictions fixed before coding. They are not rewritten after fixing. Scoring takes place when the result of the "main analysis" in the codebook is available.
The author's predictions and the predictions of the AI system that carried out the analysis (Claude) are written separately. The author's predictions copy the author's own words as they were said.

## The author's hypothesis (words of 2026-12-03)

"offenders who quietly steal personal information and offenders who confront victims with ransomware may differ completely in their attributes"

## The author's predictions (received in a working session at 23:25 JST on 2026-12-03. At that point no one had seen any tabulation of attributes)

The author's words (verbatim):

"The quiet ones are young and solo offenders; the ones who come forward are veteran or organized crime. Those who steal quietly are scattered all over the world, while those who threaten are concentrated in particular regions such as North Korea; the quiet ones spend no money and take no risks; the ones who threaten gather information on vulnerabilities and on companies, and their methods and so on seem to have cost capital."

Transcription into a scorable form (made by the AI system; how each is measured is given in the corresponding codebook item):

| ID | The author's prediction | How it is measured | Measurable from public records? |
|---|---|---|---|
| U1 | The covert type is young, the overt type is older (veteran) | Difference in median age. As a supplement, the length of the activity period stated in the record | Measurable |
| U2 | The covert type is solo, the overt type is organized | The share of individuals with no accomplice and no group name in the record. The number of accomplices per case | Measurable (accomplices who do not appear in the record cannot be seen) |
| U3 | The covert type is scattered across the world, the overt type is concentrated in particular regions (North Korea and others) | Nationality concentration (the share of the top 3 countries, and HHI). The share of individuals with a stated state link | Measurable |
| U4 | The covert type does not invest capital. The overt type gathers information on vulnerabilities and companies, and its methods cost capital | The share with investment markers (a statement of: developing own malware / buying access, tools or vulnerabilities / exploiting vulnerabilities / researching the target's finances or insurance) | Only in part. Limited to what the record states |
| U5 | The covert type does not take risks | Not directly measurable. As near quantities, we give the at-large share and the share living in a country with an extradition treaty with the US | Near quantities only |

What prompted the idea (received at 23:26 JST on 2026-12-03. The author's words verbatim. "覆った" can be read as a typo for "思った"):

"What made me think so was that the intruder, although in a position to deploy ransomware or anything else, only quietly took information. 'This one is a specialist who takes no risks and only ever works quietly,' I thought."

| ID | The author's prediction | How it is measured | Measurable from public records? |
|---|---|---|---|
| U6 | The covert type is made up of specialists who only act quietly (they do not threaten even when they are in a position to) | Among individuals of the covert type, the share who also have overt-type conduct on record (the lower, the closer to the prediction). The author gave no number | Measurable at the level of individuals. The layer of cases of "could have threatened but did not" cannot be measured from public records (this concerns the victim layer of candidate 2) |

Unanswered: the expected number for the overlap share (asked twice on 2026-12-04 with no answer. The number is fixed as unanswered).

## The AI system's predictions (entered before the R0 pilot count. No tabulation of attributes by type had been seen)

Probabilities are subjective probabilities. Scoring is by the Brier score.

| ID | Predicted result | Probability |
|---|---|---|
| C1 | The absolute value of the difference in median age (overt − covert) is under 3 years | 0.60 |
| C2 | The share with Russian-speaking / former Soviet Union nationality is at least 15 percentage points higher for the overt type than for the covert type | 0.55 |
| C3 | The at-large share is at least 15 percentage points higher for the overt type than for the covert type | 0.65 |
| C4 | Among individuals of the overt type, the share who also have covert-type conduct on record is 10% or more | 0.70 |
| C5 | The same share is 30% or more | 0.20 |
| C6 | Among individuals of the covert type, the share who also have overt-type conduct on record is under 10% | 0.80 |
| C7 | Among dual-type individuals whose direction is known, 80% or more have the direction covert to overt | 0.70 |
| C8 | The age of the overt type is bimodal when English-speaking youth collectives are included, and the median rises by 2 years or more when they are excluded | 0.50 |
| C9 | The agreement (κ) of the two models on type and subtype is 0.80 or more | 0.60 |

C10 to C13 were added at the same time in response to the author's predictions (neither the result of the pilot count nor any tabulation of attributes had been seen).

| ID | Predicted result | Probability |
|---|---|---|
| C10 | The share of the top 3 nationalities is higher for the overt type than for the covert type | 0.65 |
| C11 | The share of individuals with no accomplice and no group name in the record is at least 10 percentage points higher for the covert type than for the overt type | 0.45 |
| C12 | Individuals with a stated state link are under 10% of the overt type | 0.75 |
| C13 | The share of individuals with one or more investment markers is higher for the overt type than for the covert type | 0.60 |

The AI system's view: the strong form of the hypothesis (completely different) is unlikely to be supported within the scope of public records. This is because the core of the organizations includes individuals who moved over from banking malware or card-data theft. On the other hand, it expects differences in the at-large share and in nationality concentration.

## What had been seen at R0 pilot count before the fixing (entered 2026-12-04. Left on record without hiding)

- In the pilot count made by reading and judging 388 overt-type candidates (r0/overt_merge.md), both the AI system and the author saw the provisional overlap figure seen from the overt type (of 91 US Department of Justice defendants, 24 also have covert-type conduct described) and the number of individuals whom the announcements describe as linked to a state (9 of 91). The rules were from before the fixing, and what was read was excerpts of the announcements.
- The author also heard the intermediate figure per batch (21 of 83 in total) before answering about an expected number. **The author's expectation of the overlap share seen from the overt type cannot be recorded as a "prediction made before seeing."** If it is recorded, it must be stated as "the expectation after seeing the provisional R0 figures."
- C4, C5 and C12 were entered before the pilot count and will not be changed. Scoring is done on the results of the actual coding. This states here that, at the time of scoring, they have not been changed even after seeing the provisional R0 figures.
- From the short sentences of reasons for the judgments, the content of the cases (solo or group, insider, which group) came before the eyes of the AI system. C1 to C13 are not changed from here on.
- What no one has yet seen: the overlap seen from the covert type (C6, U6), the distributions by type of the contents of age, nationality and custody, the solo share, and the investment markers. The number the author can still be asked to expect is the overlap seen from the covert type (U6).

## Scoring thresholds (2026-12-04, placed by the AI system at the fixing. The author's words contain no numbers)

For the author's predictions, "supported / not supported / undetermined" is assigned by the following thresholds. The interval is the 95% bootstrap interval of codebook §5. The comparison is between overt-only individuals and covert-only individuals.

| ID | Condition for "supported" | Condition for "not supported" |
|---|---|---|
| U1 | The difference in median age (overt − covert) is 3 years or more, and the interval does not contain 0 | The upper end of the difference interval is under 3 years |
| U2 | The solo share is at least 10 percentage points higher for the covert type, and the interval does not contain 0 | The upper end of the difference interval is under 10 percentage points |
| U3 | The share of the top 3 nationalities is higher for the overt type, and the interval does not contain 0 | The difference interval straddles 0 and the point estimate is under 5 percentage points, or the covert type is higher |
| U4 | The share of individuals with one or more investment markers is higher for the overt type, and the interval does not contain 0 | The difference interval straddles 0 and the point estimate is under 5 percentage points, or the covert type is higher |
| U5 | Both the at-large share and the share living in a country without an extradition treaty are higher for the covert type (when the author's "takes no risks" is read as being in places where one is hard to catch) | Both are higher for the overt type |
| U6 | Among individuals with covert-type conduct, the share who also have overt-type conduct on record is under 10% | 20% or more |

If neither condition applies, the result is "undetermined." U5 cannot directly measure the author's words, so its result is presented as one way of reading.
