English translation of `codebook_20261204.md` (Japanese original; sha256 5f638244378fdaacbeab624a7611ffa1e3ade6ff9804ef175255008ae757ae69).
The Japanese original is the text that was fixed before tabulation. This translation was made on 2026-12-04, after the analysis, and adds nothing to it.

# Coding rules (fixed version)　2026-12-04

This version is the fixed one. The time of fixing is the commit time of the git commit that contains this file. After fixing, the body is not rewritten; corrections are appended at the end with dates. The history since the draft is in the git history (codebook_draft_20261203.md).

## 0. What had been seen before the fixing

Before the fixing, the following were seen at R0 (feasibility check). They are written without hiding.
- The overt-type cases and the number of individuals (r0/overt_merge.md, r0/overt_recount.md). This is the result of one model reading excerpts of announcements.
- The provisional overlap figure seen from the overt type, and the number of individuals described as linked to a state.
- Short explanations for each case (which group, whether an insider, whether extortion only).
- The counts of whether a statement exists (age; nationality or residence country; custody).
Not seen: the distributions by type of the contents of age, nationality, residence country and custody; the solo share; the investment markers; the overlap seen from the covert type; the judgment results on the covert side (only the counts by word rules).

## 1. Unit and scope

- The unit is the individual. Each individual named in a public record gets one row, and the same person appearing in several records is merged.
- There are three sources.
  1. US Department of Justice announcements. The retrieval set is r0/raw/doj/releases.jsonl and releases2.jsonl (API title search; the terms are in r0/doj_terms.py and r0/doj_fetch2.py). Indictments that can be officially reached from the announcement page are used only for the purpose of picking up names.
  2. Sanctions designations (US OFAC CYBER2, 3 and 4, the UK Cyber regulations, EU CYB, Australia Cyber; the 2026-12-02 version). The type is assigned from what is written about the individual in the UK designation reason sentences and in US Treasury announcements.
  3. Pages of public bodies outside the US (police, prosecutors, courts, government wanted notices) on which an individual's name could be confirmed (how r0/nonus_overt.csv was made. The covert side is searched in the same sources by the same criterion).
- Individuals who appear only in press or vendor reports are not included.
- Period: record dates from 2014-01-01 to 2026-12-03 (the retrieval date).
- Conduct in scope: acts of breaking into other parties' systems or data from outside, or of using malware, that involve stealing data, credentials or access, or demanding money from victims. We do not restrict by motive; the motive is recorded as an item.
- Individuals linked to a state are also included, and marked. A state relationship is "yes" if it is stated in either the announcement or the sanctions designation reason, and the source is recorded.
- Out of scope (only the number of individuals is counted separately): destruction with neither data theft nor a demand; insiders only (employees or contractors who steal from, or threaten, their workplace; the outsider in a case where an outsider recruited an insider is in scope); business email compromise, investment fraud or romance fraud only; DDoS only; theft of cryptocurrency or deposits themselves only; SIM swapping only; sexual extortion of individuals; child exploitation; those who provided only infrastructure used by many criminals (bulletproof hosting, selling crypters, running exchanges or mixers).

## 2. Definition of types

The type is divided by whether the victim's becoming aware of the harm is part of the mechanism of earning. It is not divided by whether data is stolen (double extortion steals, but because it comes forward to the victim it is the overt type).

- Overt type (overt): took part in an act of coming forward to the victim and demanding money. Developing, operating, attacking as an affiliate, and negotiating for ransomware; extortion by theft without encryption; laundering for a specific overt-type group or attack.
  - Subtypes: ransomware (encrypting or locking and demanding ransom) / extortion_only (without encryption, threatening, for example, to publish stolen data, and demanding money).
  - Ransomware where the victim is an individual is also included, and marked (victim_individual).
- Covert type (covert): took part in an act of selling to third parties, or using for oneself or one's affiliation, data, credentials or access stolen without telling the victim. The subtypes are card (card-data theft, carding), db_sale (theft and resale of databases), stealer (information-stealing malware), access_broker (selling initial access, including distributors who distribute others' malware for pay), market_admin (running a market or forum for stolen data), bank_trojan (credential theft and fraudulent transfers with banking malware), espionage (taking information out for a state or a third party), other_covert.
- An individual can have several acts. Each act gets a type, a subtype and the activity period stated in the record (start year to end year).
- Type of individual: overt only / covert only / both (overlap).
- What does not count as overlap: within the same case, publishing or selling the data of a victim who does not comply with the demand (it is part of the threat, so it stays the overt type).
- Where the counterparty of the access or distribution was a ransomware group: the seller is covert type (access_broker) and is marked "supply to ransomware". It does not count as overlap. However, if the record states that the individual received a share of the ransom or took part in the attack itself, an overt-type act is also added, and the individual is marked "overlap through supply".
- Direction of overlap: the type with the earlier activity period stated in the record is taken as the origin type. If no period is stated, "direction unknown".
- Level of attribution: if the conduct is written as that individual's own conduct, it is person. If only the conduct of a group is written and the individual is written only as a member or in a role, it is group. **Only person enters the main analysis.** Individuals at group level are kept separately, and the case where they are included with the group's type is given under "checks that the result does not collapse." This is so that we do not newly assert an attribution that the records do not state.

## 3. Items (only facts stated in the record. Nothing is filled in by guessing)

| Item | How it is taken |
|---|---|
| Age | The age stated in the record. If none, computed from date of birth and the record's date. If neither, missing. If in several records, the age at the first record about the conduct in scope |
| Nationality | The nationality stated in the record (several possible) |
| Residence country | The residence or location stated in the record |
| Role | development / operation and management / carrying out intrusion (including affiliates) / providing or distributing access / negotiation / laundering and cashing out / running a market / seller / other |
| Group | The group name or malware name stated in the record |
| Number of accomplices | The number of individuals named in the same record (including the individual). The number of unnamed accomplices is a separate column |
| Custody | arrested / extradited / at large (including wanted) / held in another country / not stated. If in several records, the latest |
| Stage | sanction only / wanted only / charged / guilty plea or conviction / sentenced |
| Activity period | The start year and end year for each act |
| Amount obtained / number of victims | If the record has a number |
| State link stated | yes / no, and the source |
| Motive | sale or misuse / ransom / reputation or showing off (free publication) / curiosity / state task / not stated |
| Solo | If, in every record in which the individual appears, there is no accomplice's name, no group name and no unnamed accomplice, "solo" |
| Investment markers | The presence of each of the following statements, one by one: developing own malware / buying access, tools or vulnerabilities / exploiting a vulnerability / researching the target's finances or insurance |
| Lives in an extradition-treaty country | Whether the residence country has a criminal extradition treaty with the US. We save in r1/ the list from the latest version of the US State Department's Treaties in Force, and record the version and the retrieval date. If the residence country is missing, missing |
| Language sphere | Assigned mechanically from nationality (from residence country if nationality is missing). Russian-speaking / former Soviet Union = the 15 former Soviet states (Russia, Ukraine, Belarus, Moldova, Estonia, Latvia, Lithuania, Georgia, Armenia, Azerbaijan, Kazakhstan, Kyrgyzstan, Tajikistan, Turkmenistan, Uzbekistan). English-speaking = US, UK, Canada, Australia, New Zealand, Ireland. Other |
| Marks | victim_individual / supply to ransomware / overlap through supply / level of attribution (person, group) / source (US Department of Justice, sanctions, non-US) |

## 4. Procedure of judgment

- What is read: for the US Department of Justice, all announcements whose type by r0/doj_classify.py is overt, covert, both or state, and all of the R0 candidates (r0/overt_check/index.json and index2.json). The full text (HTML tags removed; the part beyond 20,000 characters is cut) is read. For sanctions and non-US, the original text about the individual.
- The first-pass coding is by Claude Sonnet (a subagent), for all records. Type, subtype, role, and in scope or out of scope are also judged for all records by a model of a different family (a local LLM on a separate machine, Ollama qwen3.6), and the agreement rate (κ) is given. If qwen3.6 cannot return output in the required format for more than 10% of the records, the second model is replaced with Claude Haiku, and it is stated that it is the same family.
- Rows that disagree are kept as "disagreement," and the main analysis is given both for the rows where the models agreed only and for all rows (the first pass's judgment). No human second judge is placed.
- The judgment instructions are tried only on announcements from outside the analysis period (2013 and earlier) and their form is corrected, and before any record within the period is read, they are committed as prereg/coding_prompt_v1.md. They are not changed after that.
- Name merging is done by script (nearly the same surname plus nearly the same given name, or containment of name words. For sanctions, matching date of birth is also used. The rules of r0/overt_merge.py). The list of merged groups is kept.
- For each row, the URL of the record that served as the basis and the relevant sentence are kept.
- The analysis script (r1/analysis.py) is written and committed before the coding results are read.

## 5. Main analysis

The comparison is between overt-only individuals and covert-only individuals. Individuals with both are treated separately under 5 (overlap), and under 1 to 4 and 6 to 9 they are shown side by side as the "both" group.

1. Difference in median age (overt − covert).
2. Difference in the share with Russian-speaking / former Soviet Union nationality. Log odds ratio.
3. Difference in the at-large share.
4. Number of accomplices per case.
5. Overlap share: among individuals with overt-type conduct, the share who also have covert-type conduct on record; the reverse; the direction.
6. Difference in the solo share.
7. Difference in nationality concentration (the share of the top 3 countries and HHI).
8. Difference in the share with one or more investment markers.
9. Difference in the share living in an extradition-treaty country.

Interval: case-level bootstrap (2,000 times, 95% percentile interval). A case is a connected component joining individuals whose names appear together in the same record. A missing value is dropped for that item only, and the share missing by type is shown alongside.

Checks that the result does not collapse: excluding individuals linked to a state / only financially motivated individuals / excluding the case with the largest number of defendants / separating charged and arrested individuals / splitting before and after 2021 / excluding English-speaking youth collectives (The Com family) / the US Department of Justice only versus all sources / excluding bank_trojan from the covert type / excluding espionage from the covert type / restricting the overt type to ransomware only / excluding victim_individual / including group-level individuals with the group's type / removing overlap through supply from overlap / only the rows where the two models agree.

Cross-check with independent country-level data: the rank correlation between the country scores of the World Cybercrime Index "attacks and extortion" and "data and ID theft" and the share of nationalities in this data.

## 6. Scope of the claims

The claims are limited to individuals who appeared in public records. They are not extended to criminals as a whole who have not been caught. The sources lean toward the US Department of Justice, and outside the US lean toward countries that publish names (mainly Germany). For the covert type, the loss from title search is expected to be larger than for the overt type, and recall is not measured. What is published is aggregates and case-level links to public materials. A list of personal names is not published.

## 7. Number of individuals at the time of R0 (for reference)

Overt-type individuals whose individual conduct was confirmed are 102 (US Department of Justice 86, sanctions only 8, non-US only 8). Another 46 individuals are those with only a statement at group level or only a role. Covert-type individuals are 716 by word rules (not read and judged). These will be counted again in the actual coding, so these numbers may change.

## Amendment 2026-12-04 (at the fixing of the instructions. Before any in-period record was read under the fixed instructions)

Background: a draft of the instructions was tried on 28 announcements from 2013 (r1/pilot/), and 20 points where there was hesitation were corrected. The corrected version was tried again on 39 announcements from before the period (the 28 above plus 11 with "extort" in the title) (r1/pilot2/), and 8 more points were corrected. The second model (qwen3.6:35b-a3b-q4_K_M) returned output in the required format on all 39, so it is not replaced. The fixed versions are prereg/coding_prompt_v1.md (first pass) and prereg/second_model_prompt_v1.txt (second model).

What was decided in putting the rules of the body into operation (where the body is read differently, it is written as "change of reading"):

1. Scope of intrusion: includes collecting credentials or card data by phishing or fake sites, logging in with stolen or bought credentials, intrusion into a former workplace after leaving (after the access had ended), and an outsider getting an insider to plant malware or hand over access.
2. Insider: using what was obtained with access given while employed to threaten after leaving is also insider conduct. A trade-secret case in which an insider merely took things out with their own access is out of scope even if requested by an outside company or state (because there is neither intrusion nor malware).
3. Theft of monetary value itself: includes gift-card balances, points and benefits. If only entering an account with another person's credentials or personal information and moving money, it is out of scope; if it is written that they themselves stole that information, it is in scope.
4. Sexual extortion: even if there is intrusion or a demand for money, it is out of scope as "sexual extortion of individuals."
5. Destruction: if stolen credentials were used only as a means of destruction, it is out of scope.
6. Overt-type demand: limited to an economic benefit (money, work, goods, services) (change of reading: the body said "money"). If the demand is only non-economic, such as an apology or resignation, it is not made overt type but covert type other_covert.
7. Covert type: any theft with no demand is covert type, including free publication (change of reading: the body said "selling, or using for oneself or one's affiliation").
8. Theft in order to extort is not by itself a covert-type act. A covert-type act is added only when it is written that data were sold or used apart from the demand, or that data were stolen from another victim to whom no demand was made.
9. Laundering and cashing out: if for a specific group or case, it is an act of that type (the body wrote only about the overt type. The covert type is treated the same way). Contracting laundering for unspecified criminals is providing infrastructure and is out of scope.
10. Antivirus-evasion checking services and proxies are added to the provision of infrastructure. Those who made or sold the tools for stealing or threatening themselves are in scope.
11. skimming is added to the subtypes (stealing card data only with devices attached to machines). In the main analysis, individuals with only skimming are excluded as out of scope (because it matches neither intrusion nor malware). The case where they are included is given as a check.
12. The subtype is, for one act, the first that applies in the order espionage → bank_trojan → stealer → access_broker → market_admin → skimming → card → db_sale → other_covert. stealer includes keyloggers and remote-access tools.
13. Level of attribution: if the conduct is written with a verb, in a sentence naming the individual or a sentence whose subject is the indicted people, it is person. If only affiliation or title, it is group.
14. In an announcement in scope, there are individuals who themselves are out of scope (only infrastructure provision, recruited insiders and so on). Their names are picked up, no type is assigned, and they are counted only toward the number of accomplices.
15. Custody: "arrested" includes surrender, being in detention, and appearing in court and receiving a guilty plea or sentence. The value "deceased" is added and removed from the denominator of the at-large share.
16. Stage: where only an arrest is written, it is put under "charged."
17. Motive: made so that several can be recorded, and "other (ideology, revenge and so on)" is added. The check "only financially motivated individuals" is those for whom at least one of sale or misuse, or ransom, is written.
18. Solo: group names and malware names are recorded separately, and only the group name is used to judge solo. The presence of a statement that can be read as there being accomplices (co-conspirators, a conspiracy charge and so on) is recorded.
19. When one announcement contains several unrelated cases, they are divided by case number, and accomplices are counted for each case.
20. Nationality only when there is national, citizen or a nationality adjective. "of a place name" is the residence country.
21. For "buying" of the investment markers, includes renting and paying a usage fee. Affiliate contracts that only pay a share of revenue are not included.

What was decided in the procedure of tabulation (r1/merge.py, r1/analysis.py, r1/agreement.py. Committed before the results are read):

22. One limit is added to name merging: if both birth years are known and differ by more than 2 years, do not merge.
23. Language sphere: if there are several nationalities, assign in the order former Soviet Union → English-speaking → other.
24. How attributes are taken: age from the first record about the conduct in scope, residence country from the first record that states it, custody from the last record that states it, stage the most advanced.
25. The number of accomplices per case takes the case (connected component) as the unit and compares cases in which everyone is overt-only with cases in which everyone is covert-only. The mean taking the individual as the unit is shown alongside.
26. Extradition: the US State Department's Treaties in Force could not be obtained (2026-12-04, 403). Instead we use the list in the note to 18 U.S.C. § 3181 (the 2024 edition on govinfo) (change of reading). A country not on the list is "no treaty." Three Yugoslav successor states for which the treatment of succession is noted as under consideration (Bosnia and Herzegovina, North Macedonia, Montenegro) are missing. People living in the US are counted as "yes."
27. The list of group names of the The Com family is THECOM in r1/merge.py.
28. "Bimodal" for C8: in 5-year bins, two separate bins each hold at least 10% of the total, and between them there is a bin lower than both.
29. The κ for C9: for individuals picked up by both models, the agreement of the labels formed by pairing type and subtype.
30. Two checks are added (stated in the table as additions after the fixing): including individuals with only skimming / excluding individuals with only laundering or cashing out.
31. So that no partial tabulation is produced, analysis.py does not run until the coding of all records is complete.
32. What is read is 1,728 announcements (r1/build_chunks.py. Overt side 485, state 304, covert 939). 45 batches.

What the AI system that carried out the analysis (Claude) had seen at the time of this amendment: as in §0 (the R0 pilot count), and the judgments of the 39 trial announcements from outside the period. It has not seen the results of having in-period records read under the fixed instructions.

Continuation of the amendments (2026-12-04, in the course of the actual coding. The tabulation has not yet been run even once):

33. Non-US sources are searched afresh by the same criterion whatever the type (German Federal Criminal Police Office wanted notices, EU Most Wanted, the official Operation Endgame site, and all UK NCA news pages that match the terms). The 2 records found by searching individually for the overt type alone at R0 (the UK CPS, a Finnish court) have not been searched in the same way on the covert side, so individuals who appear only in those records are not put into the main analysis, and the case where they are included is given as a check (the checks added after the fixing became three).
34. Sanctions: US Treasury announcements (one announcement is one record, with the SDN list entries attached at the end), UK designations (one record per designation date, with the designation reason sentences and the entries), and the entries of other lists are coded with the same instructions.
35. There is one announcement whose body was empty (judged from the title alone).
36. For German Federal Criminal Police Office wanted notices, everyone listed under "Cyberkriminalität" is picked up (regardless of type). The 2 pairs that the collection agent added from outside that list (2 individuals from the "Erpressung" list, 2 individuals from the "Computersabotage" list) are outside the way of searching regardless of type, so they are treated the same as the individually searched records in 33 (source = nonus_adhoc. Individuals who appear only in those records are not put into the main analysis, and the case where they are included is given as a check). This was decided before the tabulation was run and before the coding of the non-US batches was read.
37. For the date of UK NCA records, the sitemap's update date is used, because the pages carry no date (it may differ from the actual publication date). The year of the conduct is taken from the body, so the date is used only for ordering the records. There are 97 non-US records (IDs 30001 to 30097, batches n01 to n03).
38. Correction of name merging (2026-12-04, after all the first-pass coding was complete and before the tabulation was run. In the inspection of the merging, only names, ages, record numbers and the body of the records were looked at, and no tabulation by type was seen):
    - The limits (do not merge if birth years differ by more than 2 years; do not merge different individuals within the same record) are applied per group, not per pair. Per pair, individuals with different birth years had been connected through an intervening mention with no known birth year (1 group). Mentions whose names are exactly the same are merged first, then spelling variants and aliases are examined.
    - Words that precede a surname (de, dos, van, al and so on) are not counted toward the "2 or more words" of word containment. Different individuals had been merged through a surname-only alias ("Dos Santos") (1 group).
    - In the inspection, 8 groups in which the same person had been split into 2 because of discrepancies in the age stated in announcements, and 3 groups that were not merged because the spellings were far apart, were confirmed against the body of the records (same case, same alias, same residence, same charge) and merged by hand (the basis for each group is in r1/merge_overrides.tsv). For age, the age at the first record is used, as in 24.
    - 2 groups that could not be said to be the same person even after checking (1 group with the same surname and given name whose ages differ by 9 years or more, 1 group in different cases whose ages differ by 3 years or more) were left separate.
    - After merging there are 1,280 individuals (2,430 mentions in total). The 9 mentions written with the surname only are not counted as individuals.
39. Review of the scripts (2026-12-04, before the tabulation was run. A separate reviewer checked merge.py, analysis.py and agreement.py against the rules. The reviewer opened neither the output of the actual coding nor the table of individuals). The discrepancies found were corrected as follows:
    a. Attributes (age, nationality, residence country, custody, stage, motive) are taken from all the records in which the individual's conduct in scope appears (as in 24). The script had restricted them to person records only. The investment markers and victim_individual are taken from person records if there are any, and from the statement about the group if not.
    b. Dates of UK NCA records (correction of 37): if the publication date is written at the end of the article, it is made the date of the index (65 of 85). For the 20 where there was none, the sitemap update date is left, and that date is not used for estimating the birth year from age or for computing age from date of birth. The text and IDs of the batches have not been changed.
    c. Records made from sanctions lists (the UK per-designation-date records, the remaining records of the lists) were bundled by date only for collection convenience, so individuals who appear in the same such record are not made into the same case. They are also not counted in the number of named individuals. A US Treasury announcement is one announcement, so it is treated the same as other announcements.
    d. The judgment of solo follows the body (none of an accomplice's name, a group name, an unnamed accomplice). For "unnamed accomplice," in addition to the column for the number, the statements that can be read as there being accomplices (18) are used. The scoring of U2 and C11 is done on this basis. The case where this statement is not used is shown side by side for reference.
    e. Supplement to U1 (length of the activity period): the number of years from the minimum of the start years of the acts to the maximum of the end years (if there is no end year, substitute the start year. If there is not a single start year, missing). Medians and the difference by type are given for reference. It is not used for scoring (the scoring threshold is on age only).
    f. C8 is scored on overt-only individuals (the same group as main analysis 1). C12 is scored on individuals with overt-type conduct (overt only + both. The same denominator as when counted at R0). The value for the other denominator is also shown for reference.
    g. Reading of the checks: "excluding the case with the largest number of defendants" excludes the case (connected component) with the most individuals entering the main analysis. "Separating charged and arrested individuals" divides into individuals whose custody was secured and those for whom it was not. "Before and after 2021" divides by the date of the first record.
    h. The share at which the second model "cannot return output in the required format" is counted with the record as the unit: the share of records that could not be read or contained an out-of-vocabulary term.
    i. analysis.py does not run unless the second model's judgments, persons_doj.csv and agreement.json are all present.
    j. The country names of the World Cybercrime Index are aligned to the same spelling as the table of individuals and then matched. We corrected a bug in which the country-name alias table did not match spellings carrying a dot (the coded output did not contain such spellings).
    k. The types of the columns of the coded output (number, boolean, list) were counted, and there were no deviations. There were no duplicate IDs either. The only nationality or residence-country spellings that did not match the country table were 3 countries with no treaty.
    What was pointed out but not changed: the check "the two models agree" compares the type of the first pass at the person level of attribution with the type of the second model. For 1 non-US record (a page listing suspects) there is no publication date, and the retrieval date (2026-12-04) is used as its date.
40. Rerun of the second model (2026-12-04 03:12 to 03:52, before the tabulation was run): in the course of the first run of judgments (ended 03:09), the forwarding from the working machine to the model host broke at 02:35 and 03:09, and 444 records of US Department of Justice batches 025 to 031 and 040 to 045 were not judged because of connection errors (the model returned no response. All 1,447 records for which a response was returned could be read in the required JSON form). Only the missing IDs were rerun with the same model, the same instructions and the same settings (temperature 0). IDs for which a response had been returned were not touched. After the rerun, all 1,891 records have a response, those not readable as JSON are 0, and there is 1 out-of-vocabulary term. Connection errors are not counted under the "cannot return output in the required format" of 39h (they are counted in the last line after the rerun). The rows of connection errors from the first run are kept in r1/coded2/ (for the same ID, the later row is used).
