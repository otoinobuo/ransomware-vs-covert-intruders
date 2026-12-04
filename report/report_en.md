# Do Ransomware and Extortion Actors Differ from Quiet Intruders? A Comparison of Individuals Named in Public Cybercrime Enforcement Records, 2014–2026

Nobuo Otoi  
ba-cybersecurity.com, Tokyo, Japan

Preprint, version 1.0, December 2026

## Abstract

Are intruders who steal data quietly and intruders who confront victims with a demand different people in public enforcement records? Two language models coded 1,891 records (U.S. Department of Justice releases, sanctions, non-U.S. notices); rules, script and predictions were fixed before tabulation. Conduct was attributed individually to 649 individuals: 77 with overt conduct only (ransomware or other extortion), 507 with covert conduct only (theft with no demand) and 65 with both. In the pre-specified comparison of single-type groups, no 95% interval excluded zero for age, solo offending, nationality, custody or investment markers. Post hoc, the line between types accounts for 0.0% to 4.6% of variation across eight attributes, and subgroups differ on both sides. Former-Soviet nationality or residence is recorded for 65 of 94 individuals with ransomware (69.1%) and 3 of 46 with only extortion without encryption (6.5%); the contrast holds without the largest cases and among those in custody, but not for first records before 2021. Among covert-only individuals it runs from 13.4% (other covert conduct) to 83.9% (banking trojan) across the eight subtypes with 30 or more individuals. Among the 449 with a stated custody status, a recorded state link accounts for 34.9% of variation in being at large [13.2, 54.6], or 6.9% if unstated statuses count as custody. The contrasts are bound up with how individuals come to be named and do not describe offenders generally. The models agreed on type for 81.2% of the 649 and on kind of extortion for 73.9% of the 142.

## 1. Introduction

During the response to an intrusion, the author watched an intruder who held the access needed to deploy ransomware and did not use it. The intruder copied data and left without a word to the victim. The natural reading was that this was a specialist: someone who only steals, who avoids the risk that comes with confronting a victim, and who belongs to a different population from the people who announce themselves and demand payment.

That reading can be written down as a set of expectations. Those who steal quietly would be young and work alone, scattered across the world, spending little and taking little risk. Those who confront victims would be seasoned or part of organized crime, concentrated in particular regions, and would invest in vulnerabilities, in tooling and in research on the target. The author stated these expectations before any data were tabulated; they were then divided into six scored predictions with thresholds (Section 3.6).

**What we measure.** The unit is the individual, and the type comes from the conduct that a public record attributes to that individual. We call conduct overt when the victim is told and a payment or other benefit is demanded. Its two subtypes are ransomware and extortion without encryption. Double extortion is overt, because the revenue mechanism depends on the victim learning of the offence. We call conduct covert when the victim is not told and the data or access are sold or used. Covert conduct is every form of theft without extortion, and it is broad. It includes card fraud, database sale and stealers, and also espionage (128 individuals) and an "other covert" subtype (215 individuals), which is the largest of its nine subtypes. We therefore call these individuals quiet intruders and their conduct covert conduct. The main comparison covers 649 individuals to whom the records attribute conduct as individuals: 77 with overt conduct only (overt-only), 507 with covert conduct only (covert-only) and 65 with both (dual-type). Individuals with overt conduct are the overt-only and dual-type individuals together, and individuals with covert conduct are the covert-only and dual-type individuals together. We write overlap for the case in which both types are on record for one individual. The overlap share on the overt side is the share of individuals with overt conduct who also have covert conduct. The overlap share on the covert side is the share of individuals with covert conduct who also have overt conduct. The two shares have the same numerator, so we do not compare their sizes.

We mark each result by the stage at which its rule was fixed. A result is *pre-specified* if its rule was fixed before the final coding instructions were applied to records, *specified before tabulation* if the rule was fixed after coding began and before the single tabulation run, and *post hoc* if we chose it after seeing results. The times come from the author's private repository, and no outside registry holds them.

**The strongest objection and our answer.** Public records are a sample of individuals who were named, not of offenders in general. We therefore limit every claim to individuals who appear in these records. We check the main reading by source (records of the U.S. Department of Justice alone), by custody status and by period, among other conditions. These checks show which findings depend on how individuals come to be named. They do not turn named individuals into a sample of offenders. An individual with no extortion on record may still have extorted, and a record's silence is not evidence of absence.

**What we found.** We give the findings by the stage at which each analysis was fixed.

*Pre-specified: no difference was shown between the two single-type groups.* The 95% intervals for the differences between overt-only and covert-only individuals include zero for age, solo offending, concentration of nationality, former Soviet Union (FSU) nationality or residence, being at large and investment markers (Table 2, Figure 1). In the main analysis the intervals exclude an overt-only group older by 3 years or more and a covert-only group more often solo by 10 percentage points or more. These two values are scoring thresholds set when the predictions were recorded, each exclusion is one-sided, and in 6 of the 19 alternative conditions each of them fails (Table B2). We therefore write that no difference was shown, and we do not write that there is none.

*Post hoc, and the centre of this report: the line between the types accounts for little, and groups differ on both sides of it.* We asked how much of the variation among the 649 individuals a single dividing line accounts for (Section 4.3, Table 3b). The line between individuals with overt conduct and covert-only individuals accounts for 0.0% to 4.6% of the variation in each of eight attributes, and the pre-specified pair of single-type groups for 0.0% to 1.5%. Small is not none: for own malware and investment markers the share is more than a line drawn at random around as many individuals usually gives, and for origin, custody and residence it is not (Table B19). We then split each side by subtype (Section 4.4, Table 4, Figure 2). On the overt side, the 96 individuals with ransomware on record (R) and the 46 whose only overt conduct is extortion without encryption (X) differ by 62.6 points in FSU nationality or residence [33.2, 80.0] and by −67.0 points in living in a country with a U.S. extradition treaty [−83.0, −40.0]. When the 142 individuals are split at random by case into groups of these sizes, a gap in FSU nationality or residence as large as the one between R and X appears in about 0.1% of splits (Table B19). Among covert-only individuals, the 74 with stealer or banking-trojan conduct (M) differ from the 313 with neither that nor espionage (O) by 34.9 points in FSU nationality or residence [13.5, 53.5]. The banking-trojan individuals carry this difference; for the individuals in M with stealer conduct only, a difference from O is not shown (+13.4 points [−4.9, 36.8]). The groups differ across the type line as well: R differs from O by 49.2 points in FSU nationality or residence [21.3, 66.2], and X from M by −48.3 points [−68.4, −25.7] (Table 4a gives all ten pairs). We do not compare a difference between two subgroups with the difference between the types, because the second averages over subgroups. We chose the subgroups and the lines after seeing the results, the groups are small, and the intervals are not corrected for the number of comparisons.

*Post hoc: what goes with being at large and with residence.* Among the 449 individuals with a custody statement, a recorded state link accounts for 34.9% of the variation in being at large [13.2, 54.6], and whether an individual's records come from the Department of Justice alone for 32.3% [11.3, 51.8]. For treaty residence, among the 512 individuals with a known residence, the two shares are 29.6% [18.8, 40.2] and 27.0% [12.1, 40.0]. The two lines overlap, so their shares cannot be added, and the at-large shares move with the 200 individuals whose custody is not stated: counting all of them as in custody gives 6.9% and 11.9% (Table 3b). The 120 covert-only individuals with espionage conduct (E) show how these lines work. The codebook defines espionage as taking information for a state or a third party, and 111 of the 120 have a state link on record. Custody is stated for 49 of them, and 40 of the 49 are at large (81.6%); all 40 are at the stage of an indictment. We read this share as a property of how state-linked defendants abroad are charged and announced, and for this group we count state link, custody and residence as one fact.

*Post hoc: how far the contrast between the two kinds of extortion holds.* The contrast between R and X in origin and residence stays outside zero without the largest case, without the five cases that hold half of R, within Department of Justice records alone, among individuals in custody, and among individuals whose kind of extortion both models agree on (Table 4b). It includes zero among individuals first recorded in 2020 or earlier, where R has 18 individuals; 78 of the 96 first appear from 2021. FSU nationality or residence and treaty residence are close to one fact in these records, so we count them once. The age difference (+8.5 years [2.5, 12.0]) reaches zero under several of these conditions, and the difference in being at large excludes zero only in the full sample and among individuals first recorded from 2021. The own-malware marker goes with the developer role: every individual in R and in M who carries the marker has that role, so the marker is partly built into both groups.

*The hypothesis as the author worded it.* The author's hypothesis sentence names ransomware (Section 3.6). Individuals in R differ from the 507 covert-only individuals by +41.9 points in FSU nationality or residence [14.3, 59.5] and by +30.6 points in own malware [10.5, 44.5]. The FSU interval reaches zero without the five largest cases of R, when cases that share a group name are resampled together [−0.1, 61.2], and among first records in 2020 or earlier. R is not shown to be older at the time of the record (+2.0 years [0.0, 4.0]). The expectation that quiet intruders are young and solo is not met by covert-only individuals. In the main analysis X, which the codebook places on the overt side, is younger than covert-only individuals (−6.5 years [−9.0, −0.5]). Under the five conditions that change who is in X the interval includes zero. X is more often solo than covert-only individuals (+14.1 points [1.0, 29.1]), with a lower end near zero, and is not shown to differ from O (+8.2 points [−5.4, 23.2]).

*Both types on record.* Of the individuals with overt conduct, 45.8% [24.6, 63.5] also have covert conduct on record. Of the individuals with covert conduct, 11.4% [4.7, 20.1] also have overt conduct on record, and across the conditions of Table 5a this share runs from 4.9% to 19.0%. We read the two shares as two separate values. For 59 of the 65 dual-type individuals the two types are written in one record, which does not show that anyone changed trade. Most dual-type individuals belong to R and come from a few cases and a few pages of agencies outside the United States (Section 4.6).

**Contributions.** (a) Data and rules for comparing individuals of the two types on the same items: 1,891 records and 1,280 individuals, with the pre-specified part and the post hoc part kept apart. (b) The post hoc observation that the line between the types accounts for little of the variation among named individuals while subgroups differ on both sides of it, with the conditions under which the contrast between the two kinds of extortion holds and fails, and with a measure of how much a state link and the source of the record account for. (c) The overlap shares and their dependence on case, source, type assignment and subtype. (d) A measurement of how far the coding of the two language models can be trusted: agreement on type and on the kind of extortion, a re-reading in mixed batches, a second judgement of attributes and a sample of announcements we did not read. (e) A release without personal names. We record the scoring of the predictions, and we do not count it among the contributions.

## 2. Related work

**Offender profiles from prosecution and sentencing records.** Several studies describe cyber offenders from records of cases that reached the courts. Hadzhidimova and Payne studied international cyber offenders prosecuted in the United States. They report that the average age was slightly higher than in studies not limited to international offenders, that offenders came from China and from countries such as Romania, Estonia, Ukraine, South Africa and Nigeria, and that sentences for cyber fraud and identity theft were longer than for other types [hadzhidimova2019]. Payne and co-authors used labeling theory to examine the patterns, characteristics and sanctions of a sample of cybercrimes, and compared them with traditional, white-collar and international crimes [payne2019]. Harbinson and Selzer examined 813 cyber-dependent offenders under federal supervision in the United States. They report that these offenders were more often white and male, were 38.2 years old on average, and mostly scored as low risk [harbinson2019]. Hutchings and Collier characterised cybercrimes committed inside and outside the workplace [hutchings2019]. Two reviews cover the profiling of cybercriminals [bada2021] and cyber-dependent crime more widely [maimon2019]. We take from these studies the practice of counting attributes of named people from official records.

**Geography at the level of countries.** The World Cybercrime Index is built from an expert survey run from March to October 2021. The experts nominated the countries they consider the largest sources of each of five categories of cybercrime, and they ranked each nominated country by the impact, professionalism and technical skill of its offenders. The authors conclude that a small number of countries house the greatest threats [bruce2024]. The Index measures countries from expert judgment. Our data describe individuals and come from enforcement records, and the appendix compares the national mix of our individuals with the Index. Kshetri discusses the current status and key drivers of cybercrime in the former Soviet Union and Central and Eastern Europe [kshetri2013]. The former Soviet Union, which our FSU marker covers, is part of that region.

**The two types, studied separately.** Work on stolen data has analysed forums and channels. Hutchings and Holt analysed 13 English- and Russian-speaking stolen data forums as a crime script, from the supply of tools to the sale of data and the services that turn data into money [hutchings2015]. Holt and co-authors explored the revenues and profits of participants in stolen data markets [holt2016]. A review of 15 years of research on stolen data markets finds that market lifespans have shortened and that research covers few markets and few languages [marjanov2025]. A study of Telegram collected 1,521 stolen data channels and 14 million messages, and finds that many channels operate in languages other than English [marjanov2026]. Nurmi and co-authors studied the finances and operations of malware through the value chain from infections to compromised access [nurmi2023].

Work on ransomware has analysed attacks, groups and payments. Matthijsse and co-authors built a crime script of ransomware attacks [matthijsse2023], and in a later study they examined victim and offender interactions in LockBit negotiation chats [matthijsse2026]. Whelan and co-authors reconceptualise organised cybercrime through the case of ransomware [whelan2024], and they analyse the evolution and activities of ransomware groups [whelan2025a]. Several studies look inside groups: the business of Conti [gray2022], its structure [paternoster2025] and its human resources practices [martin2025], and the business operations of LockBit [gray2025]. A study of law enforcement interventions against groups finds that nearly half of the interventions it examines led groups to cease operations [meurs2024a]. Other work covers the ransomware payments economy [oosthoek2023], the modern ransomware ecosystem [cable2024], the profitability and credibility of double extortion [meurs2024b], and ransomware research in the era of data exfiltration [mcintosh2025]. A third line concerns the state: concentration and targeting patterns among Russian-affiliated groups [brantly2026], state and cybercriminal alignment in the ransomware ecosystem [nershi2025], and ransomware groups as cyber proxies, pirates and privateers [martin2023]. Each of these sets of studies draws on its own sources.

**Specialization or versatility.** Criminology has asked whether offenders specialize, for example in juvenile court careers [farrington1988]. For cybercrime, Leukfeldt and co-authors proposed a typology of cybercriminal networks that runs from low-tech all-rounders to high-tech specialists [leukfeldt2017a]. Leukfeldt and Holt studied 37 offender networks. They find that almost half specialized in certain forms of cybercrime while the other half committed various crimes on and offline, and they suggest there may be limited value in treating cybercriminals as a distinct offender group [leukfeldt2022]. Bekkers and Leukfeldt explore hybrid offending among financially motivated cybercriminals [bekkers2026]. Among the individuals in the Conti chat leak, 4% had specialized discussions and 96% were all-rounders [ruellan2024]. A database of 29 individuals charged with or convicted of offences associated with The Com shows that most of them engaged in several forms of harmful behaviour [clemmow2026]. Lusthaus and co-authors ask whether the Gozi group is a criminal firm in cyberspace [lusthaus2023], and a later study by Lusthaus and co-authors covers network structure, criminal cooperation and external interactions of cybercriminal networks in the United Kingdom and beyond [lusthaus2024]. Our question is narrower: whether individuals with extortion on record are the same individuals who steal quietly.

**Industry reporting.** Industry reports also describe offenders. Two press accounts [register2026], [helpnet2026] describe the Security Navigator 2026 of Orange Cyberdefense. According to these accounts, the report collected publicly announced law enforcement actions and shows the mix of crime types within age bands. We did not obtain the report itself, and we do not use it as a source for our data. The two accounts describe no comparison of individuals of the two types on the same items, and no share of individuals with conduct of both types.

**The gap.** Among the studies cited in this section, whose bibliographic records we checked, we found none that places individuals of the two types on one set of attributes drawn from the same kind of record. The nearest work compares countries [bruce2024], describes cyber offenders in general [hadzhidimova2019], [payne2019], or studies one type at a time [hutchings2015], [gray2022]. This study takes the aggregation of attributes from enforcement records from [hadzhidimova2019] and [payne2019], the contrast between specialists and versatile offenders from [leukfeldt2022] and [farrington1988], and the use of enforcement actions as data from [meurs2024a]. It applies them to named individuals in records of both types, under rules, a script and predictions fixed before tabulation, and it reports the post hoc part separately.

## 3. Data and method

### 3.1 Sources and retrieval

The unit of analysis is an individual named in a public enforcement record. Records are dated 2014 to 2026. Press and vendor reports are not sources. The data come from three sources, 1,891 records in all.

**US Department of Justice (DOJ): 10,512 releases retrieved, 1,728 read.** The justice.gov interface filters only on the title, so we searched titles in two rounds. The first round used about 115 terms (ransomware, extort, hack, malware, botnet, carding, group names, nationality words and others) and returned 7,267 releases. After a first count (Section 3.6), 67 further terms added 3,245. This gives 10,512 unique releases dated 2014-01-02 to 2026-12-02.

We chose what to read with word rules on title and body. The rules label a release as overt-side, covert-side, both, or state-related. The overt side has a catch-all: a release with "ransom" or "extort" in the title or body, plus an intrusion word, is read. The covert side has none. We read 1,728 releases (overt side 485, state 304, covert side 939) and did not read the other 8,784. The overt side includes 388 candidates picked for the pilot count before the rules were fixed (Section 3.6) and 97 from the second round. Text beyond 20,000 characters was cut in 8 records (3 DOJ, 3 sanctions, 2 non-US), which hold in-scope conduct for six individuals in the main comparison.

We did not measure recall. Title search misses releases whose titles contain none of the terms, and full-text search was blocked (access denied). The word rules leave 8,784 releases unread, and we expect the covert side to lose more than the overt side, because card-fraud releases often carry titles such as "identity theft". We tested coverage against two lists. A computer-crime section list of 83 releases (70 from 2016, 13 recent) had 43 in the first-round set (52%) and 50 in the final set (60%); the rest are copyright, counterfeiting and trade-secret releases, judged from the title. All 43 releases on that list with a search term in the title were in the set, which shows only that title search finds titles with the terms. A second list, 25 links on an enforcement fact sheet, had 11 in the first-round set (44%, a rough lower bound, because it leans towards large cases). Two samples of 20 releases each from the groups the rules did not select held no missed in-scope release, so the miss rate in those groups is at most about 14%. Section 3.9 adds a random sample of the unread releases.

**Sanctions, 66 records.** We used designations under the US OFAC cyber programs (CYBER2, CYBER3, CYBER4) and the UK, EU and Australian cyber regimes, as listed on 2026-12-02. All 271 designated individuals appear in at least one record: 51 US Treasury announcements with list entries appended, 13 UK records (one per designation date, with the stated reasons), and 2 records of list entries only (5 US designees with no announcement found, 4 designated only by the EU). Only the UK reasons and the Treasury announcements state conduct; the EU reasons could not be retrieved.

**Non-US agencies, 97 records.** We took pages by one criterion whatever the type of offence: German Federal Criminal Police Office wanted notices listed under cybercrime, the EU Most Wanted list, the Operation Endgame suspects site, and UK National Crime Agency news pages matching the search terms (85 of 476 articles). Europol, Eurojust and national police sites were not searched. Two NCA pages returned 404 and EU Most Wanted detail pages 403; we did not work around them.

Four records did not come from this uniform procedure. Two were found by searching for overt conduct only (a UK Crown Prosecution Service page and a Finnish court record). Two were added from German Federal Criminal Police Office lists outside the cybercrime list (extortion, computer sabotage). The four individuals who appear only in these records are left out of the main comparison and included in a check (Section 4.7).

### 3.2 Types and scope

One question assigns the type: is the victim's awareness of the intrusion part of how the actor earns? An **overt** act involves coming forward to a victim and demanding payment. Its subtypes are ransomware (encryption or locking, with development, affiliate attacks, negotiation and laundering for that group) and extortion without encryption. Double extortion is overt, since the victim is told. A **covert** act is any theft of data, credentials or access without a demand, followed by selling, using or freely releasing it, so covert conduct is wider than data theft for sale. Its subtypes are card, database sale, stealer, access broker, market administrator, banking trojan, espionage and other covert, with skimming as a further subtype. One subtype is chosen per act by a fixed order of precedence (Appendix A, row 12).

An individual can have several acts. Individuals with only overt acts are *overt-only*, only covert acts *covert-only*, and both *dual-type*; a dual-type individual has both types *on record*. We do not claim that anyone moved between types. Two things do not make an individual dual-type. Stealing data to extort the same victim, and publishing or selling the data of a victim who refused to pay, belong to the overt act. Selling access to a ransomware group is covert, flagged as supply to ransomware, unless the record says the seller took a share of ransom or joined the attack; then an overt act is added and flagged.

The scope is intrusion or malware used to steal data, credentials or access, or to demand payment. We excluded and counted separately: destruction without theft or demand; insiders using only their own access; business email compromise, investment and romance fraud; DDoS; theft of cryptocurrency or deposits only; SIM swapping; sexual extortion of individuals; child exploitation; and infrastructure open to any criminal (bulletproof hosting, mixers). We left 429 skimming-only individuals out of the main comparison, because skimming with attached devices involves neither intrusion nor malware; a check includes them.

An individual is *individually attributed* if the record states the individual's conduct, in a sentence naming the individual or one whose subject is the people charged. An individual described only as a member or title holder is *group-level only* (157 individuals). Only individually attributed individuals enter the main comparison, so we assert no attribution the records do not make. A check adds the group-level individuals with the group's type.

### 3.3 Coding with two language models

The first model, Claude Sonnet, coded all 1,891 records in 52 batches, each read by a separate instance of the model (45 DOJ, 4 sanctions, 3 non-US). A DOJ batch holds up to 45 releases (median 42). We built the DOJ batches by word-rule group: batches 1 to 14 hold the overt-side group, 15 to 23 the state group and 24 to 45 the covert-side group. The first model therefore read batches in which most releases already matched one type (Section 3.9 re-reads a sample in mixed batches).

For each record the first model coded scope, acts, roles, flags and the attributes in Section 3.5, and for each act it quoted at most 25 words from the record. A script checked that every quotation occurs verbatim in the record text after whitespace is normalised; none failed. This shows that the quoted words exist, not that they support the code. The coding read the announcement text (for DOJ the press release, for sanctions the reasons and the announcement, for non-US sources the agency page), not the indictments behind it.

A second model from a different family, qwen3.6 (35b-a3b, q4_K_M, 4-bit quantisation), run through Ollama at temperature 0 with thinking off and JSON output, coded the same records one per call. It returns scope, individual or group basis, act types and subtypes, and roles, but no quotations or attributes. Its instructions are in English; the first model's are in Japanese. The attributes in the main comparison therefore come from the first model alone (Section 3.9 adds a second judgement).

We fixed the final instructions before any in-period record was read under them (01:08, Section 3.6). Before that, we had read in-period material in the pilot count. The first model had read excerpts of 388 overt-side DOJ candidates (80% of the 485) under draft rules, and the designation reasons of 53 sanctioned individuals and the pages of 34 non-US individuals had also been read. The instructions were then tried on 28 releases from 2013 and revised at 20 points, then on 11 more from before the period with "extort" in the title and revised at 8 more. The second model returned the required format on all 39 trial records.

No human coded a second time. We use two models, which have been tested as annotators [gilardi2023], [ziems2024], and report raw agreement and Cohen's κ [cohen1960] in Section 4.8, for all records and for the individuals of the main comparison. Disagreements are kept. The main analysis uses the first model's codes, and one check keeps only individuals whose type both models agree on.

An AI system of the first model's family (Claude, Anthropic) ran the collection, coding, tabulation and drafting and turned the author's statements into scored predictions, under the author's direction; "we" includes it. Its own 13 predictions, recorded before tabulation, are in the release (Brier score 0.362 [brier1950]). The author reviewed the output and takes full responsibility for the content.

### 3.4 Name merging and cases

A script merges mentions of one individual across records. Exact name matches are merged first. Then two mentions are merged if they share at least two name words (not counting particles such as "de" or "al") and one set contains the other, or if surname and given name are each close in spelling (similarity at least 0.85 and 0.80). Mentions are not merged if birth years are known and differ by more than two years, or if they are different individuals named in one record. These limits apply to the whole group, not to a pair. The script merged 131 groups on spelling differences, refused 41 pairs because of conflicting birth years and refused 3 pairs named in one record.

We inspected the merges, reading names, ages, record numbers and record text. Nothing was tabulated by type, but the text states what each individual did, so the types could be seen. The inspection found one group joined across different birth years and one joined through a surname-only alias; we fixed both in the script. It found 11 groups split by inconsistent ages or spellings, and we merged them after reading the record text (reasons in `merge_overrides.tsv`). Two groups could not be confirmed as the same individual and were left apart. Merging gave 1,280 individuals from 2,430 mentions. Mentions with a surname only (9) are not counted as individuals. Agencies spell Russian-language names differently, so some splits probably remain. We did not vary the merging rules; Section 4.5 reports for how many dual-type individuals the two types come from separate records that only merging joins.

A **case** is a connected component of individuals who are named together in the same record. Entries compiled from sanctions lists (UK designation dates, remaining list entries) only group individuals by date, so individuals in the same such record are not connected. Two announcements about the same group give two cases. The data have 477 cases, 312 of them in the main comparison.

### 3.5 Measures

Every measure uses only what records state; a missing value stays missing.

| Measure | Definition |
|---|---|
| Age | Stated age, or computed from date of birth and record date, at the first record of in-scope conduct |
| Nationality | Only if stated as national, citizen or a nationality adjective ("of a place" gives residence) |
| Residence | The first record that states it |
| FSU (former Soviet Union) nationality or residence | Any of 15 former Soviet states; with several nationalities, FSU first, then English-speaking, then other; residence if nationality is missing |
| Nationality concentration | Share of the three most common nationalities; Herfindahl-Hirschman index (HHI) |
| At large | Custody at the latest record: at large, versus arrested (including surrender, detention, a plea or sentence in court), extradited or held abroad. Deceased and not-stated are left out |
| Solo | No co-offender name, group name, unnamed accomplice or statement implying co-offenders in any record |
| Investment markers | At least one of: developed own malware; bought, rented or paid to use access, tools or vulnerabilities; exploited a vulnerability; researched the target's finances or insurance |
| Extradition-treaty residence | Residence in a country with a US extradition treaty (list in a note to 18 U.S.C. § 3181, 2024 edition); unlisted countries count as no treaty, three Yugoslav successor states as missing, US residence as yes |
| State link | A state relationship stated in the announcement or the designation reason, for the individual or for the individual's group |
| Activity span | Years from the earliest start to the latest end among an individual's acts |
| Case size | Individuals named in a case, by case type (overt, covert, mixed) |

### 3.6 What was fixed and when, and what had been seen

We mark each result by when its rule was fixed. A choice is *pre-specified* if it was fixed before any in-period record was read under the final instructions, *specified before tabulation* if it was fixed after reading began and before the single tabulation run, and *post hoc* if we made it after seeing results. The times are commit times in the author's private git repository (JST, 2026-12-04). No outside registry holds them, so a third party cannot check them.

| Stage | Fixed at (commit) | What was fixed |
|---|---|---|
| Pre-specified | 00:35 (20491ed) | Codebook: unit, types, measures, main comparison, checks, scope. Predictions and their scoring thresholds. |
| Pre-specified | 01:08 (420cef8) | Coding instructions for both models; analysis script; amendments 1 to 32 (Appendix A). |
| Specified before tabulation | 01:08 to 03:52, including 02:23 (8e1f24e) and 03:52 (21c8148) | Amendments 33 to 40: collection of non-US and sanctions records (during coding); name-merge corrections, a review of the scripts, a rerun of the second model (after coding). |
| Post hoc | from 05:06; extra-coding batches and instructions at 05:56 (d76af32) | Everything in Section 3.9. |

The single tabulation ran at 03:53 to 03:55 (c31c621), 3 h 18 min after the first rules and predictions were fixed, 2 h 45 min after the instructions and scripts, 1 min after the last amendments, and 4 h 28 min after the author's first statements (23:25 the evening before).

**Seen before the rules were fixed (00:35).**

- *Pilot count.* The first model read excerpts (the opening 2,800 characters and the matching sentences) of 388 overt-side DOJ candidates under draft rules and judged whether each case was overt, whether covert conduct was also described, who the defendants were, and whether age, nationality or residence, and custody were stated. We then saw 155 overt cases and 91 named defendants after merging, 24 of them with covert conduct also described and 9 with a state link. The author also heard a partial count (21 of 83) before being asked about overlap, so the author's expectation about the overt-side overlap was not recorded before counts. The short reasons given for each verdict, which say what each case was, were read as well.
- *Word-rule counts.* Named individuals in DOJ releases by word-rule type were 78 overt, 716 covert and 54 both. The two overlap shares could be read from this: 54 of 132 (40.9%) on the overt side and 54 of 770 (7.0%) on the covert side. The scoring thresholds for U6 were set with this table in hand.
- *Sanctions and non-US pages.* Types had been counted for the 271 sanctioned individuals (overt 29, both 24, covert 7, state 103, other 108), partly without reading the designation text, from what was already known about the designated individuals and groups, with a note that one group (TrickBot) could count as both. The designation reasons of the 53 overt or both individuals were then read and the pages of 34 non-US individuals checked. The count of individually attributed overt individuals was 102 (DOJ 86, sanctions 8, non-US 8).

Not seen: distributions of age, nationality, residence and custody by type; the solo share; investment markers; any coding result for the covert side.

**Seen between coding and tabulation (01:08 to 03:53).** Record text was read in the name-merge inspection (Section 3.4), and the country names in the coded output were seen when they were matched with the Cybercrime Index list. A quality-control script counted field types and duplicate identifiers. A separate language-model review compared the scripts with the rules without opening the coded output or the individual table. Nothing was tabulated by type.

**Predictions.** On 2026-12-03 the author stated one hypothesis sentence, in Japanese; in translation, "offenders who quietly steal personal information and offenders who confront victims with ransomware may differ completely in their attributes". At 23:25 the author gave one sentence of expectations, which speaks more broadly of "those who come forward" and "those who threaten" (quiet intruders are young and solo, spread across the world, low-cost and risk-averse; those who threaten are seasoned or organised, regionally concentrated and invest in vulnerabilities and tooling). The hypothesis sentence names ransomware. The codebook defines the overt type more widely, as any extortion with or without encryption, which follows the broader wording of the expectations; the pre-specified condition that restricts the overt type to ransomware is the comparison closest to the wording of the hypothesis sentence (Section 4.7). At 23:26 the author gave one sentence on what prompted the idea: an intruder who could have deployed ransomware and only copied data. The author gave no numbers. These statements were split into six predictions, U1 to U5 (age, solo, concentration, investment, risk) and U6 (quiet intruders are specialists who do not extort), and a measure was chosen for each. U6 is a reading of the prompting story; the author did not state it as a prediction. "Takes no risk" was read as "is hard to catch" and measured by custody and extradition-treaty residence. The scoring thresholds (such as 3 years of age or 10 percentage points) were set at 00:35, after the pilot counts above. The split, the measures and the thresholds are not the author's own.

### 3.7 Statistical analysis

We compare overt-only with covert-only individuals on nine measures: median age; FSU share, with a log odds ratio (0.5 added to each cell); at-large share; individuals named per case; overlap (the share of individuals with overt conduct who also have covert conduct on record, the reverse, and the direction); solo share; nationality concentration (top-3 share and HHI); investment-marker share; and extradition-treaty residence. Dual-type individuals are shown alongside. Differences are overt minus covert. This comparison is pre-specified.

Intervals come from a case-level bootstrap [efron1979]: 2,000 draws of cases with replacement (seed 20261204), reporting the 2.5th and 97.5th percentiles. A case drawn twice counts as two cases. We resample whole cases because people named together are not independent [cameron2008]. An interval is shown only if the measure is defined in at least half of the resamples. A missing value drops the individual from that measure only, and we report missing shares by type. A cell with zero individuals gets an interval of no width.

We repeat the comparison under 19 alternative conditions: 16 in the first rules (00:35), 2 added with the instructions (01:08) and 1 added during coding. Among them: dropping state-linked individuals, the largest case, English-speaking youth collectives (a flag carried by only 3 of the 649 individuals, so this condition tests little), banking trojans or espionage; keeping financially motivated individuals only; splitting by custody and by period; restricting the overt type to ransomware; adding group-level individuals; keeping individuals whose type both models agree on; and using DOJ records only. The three added conditions include skimming-only individuals, exclude laundering-only individuals, and include individuals found only in the four targeted or off-list records.

The tabulation script refuses to run until all coded records, the second model's output and the individual tables exist, so no partial tabulation was possible. It ran once, and we have not changed it since. Analyses done after seeing the results are in separate scripts and are labelled post hoc wherever reported. No correction for multiple comparisons is applied, and the post hoc tables contain 1,356 uncorrected intervals, some of which repeat a contrast shown in another table.

### 3.8 Changes after the first fixing

Forty dated amendments to the codebook followed the first fixing (Appendix A). We group them by when they were decided.

*With the instructions, before coding (1 to 32; pre-specified).* Three change the reading of the codebook: the overt demand widens from money to any economic benefit, free publication counts as covert, and the extradition list comes from another source (6, 7, 26). Skimming-only individuals leave the main comparison (11), and two checks are added (30), which can change a result.

*During coding (33 to 37).* Non-US sources are searched anew by one criterion whatever the type, and records found earlier by targeted searches stay out of the main comparison (33, 36). Sanctions records are defined (34), and UK NCA record dates come from the sitemap (37).

*After coding, before tabulation (38 to 40).* Name merging is corrected (38, Section 3.4). The codebook planned birth-date matches for sanctions entries; the script uses the name rules and the birth-year limit instead. The second model's first run lost 444 records to a lost connection to its host machine; we reran only those with the same model, instructions and settings (40).

*Review of the scripts (39).* A separate language-model review compared the scripts with the rules before the tabulation, without opening the coded output or the individual table. It found eleven points, 39a to 39k, and we fixed them. Eight concern data handling: attributes come from all of an individual's in-scope records (a); NCA records take the date printed at the end of the article, 65 of 85 (b); individuals in one sanctions-list record no longer form one case (c); activity span is defined (e); the second model's failure rate is counted by record (h); the script requires the second model's output (i); country names are matched with the Cybercrime Index list (j); output field types are verified (k).

Three bear on the scoring of predictions and were decided after coding was complete. Under 39d, U2 is scored with solo defined through statements that imply co-offenders; the definition without them is shown for reference. Point 39f sets the denominators for two of the 13 predictions mentioned in Section 3.3. Under 39g, "the largest case" means the case with the most individuals in the main comparison, the custody split means in custody against at large, and "before or after 2021" uses the date of the first record.

### 3.9 Post hoc analyses and additional coding

We added the following after seeing the main comparison. Section 4 reports the results and labels each as post hoc.

- *Dual-type comparison.* Dual-type individuals against overt-only and covert-only individuals on the same measures (from 05:06).
- *Further tabulations.* New cuts of the groups: all individuals with overt conduct against covert-only (main sample, without the largest case, DOJ records only), and the overt side split by kind of extortion and by whether covert conduct is also on record. Dependence of overlap: by subtype, by whether both types come from one record, with each case removed in turn, with cases re-merged by group name, under other ways of combining the two models' types, and by records per individual. Also the four investment markers separately, time periods, missing custody filled in four ways, agreement of the two models for the 649 individuals of the main comparison (by batch group and by position in the batch), age and nationality against a pattern match on the text, and rank correlations with the Cybercrime Index. We re-scored the predictions under all conditions.
- *Subgroups within each type.* We tabulated all eleven subtypes on the same measures, and we split the covert-only individuals into three groups that do not overlap: those with espionage conduct, those without it who have stealer or banking-trojan conduct, and the rest. No covert-only individual has both espionage and stealer or banking-trojan conduct, so the order of the split does not matter; which subtypes to pool was chosen after seeing the results. We compared these three groups and the two overt groups within and across types. For the contrast between the two kinds of extortion we added conditions: without the five cases with the most ransomware individuals, among individuals in custody, by period of first record, and with the kind of extortion taken where both models agree or where either model reports ransomware. We also computed the agreement of the two models on the kind of extortion, age at the start of the conduct, the solo share without statements that imply co-offenders, investment markers without own malware, the sources of each group's records, and the effect of the sample of unread releases on individuals already in the data.
- *Dividing lines, all pairs and random splits.* For each of eight ways of dividing the individuals in two, we computed the share of the variation in each attribute that the division accounts for: the between-group sum of squares over the total sum of squares, among individuals with a known value, with case-level bootstrap intervals. The eight are the type line, the pre-specified pair of single-type groups, ransomware on record, ransomware or stealer or banking-trojan conduct, espionage on record, a state link on record, records from the DOJ alone, and a first record from 2021. We compared all ten pairs of the five groups. We also split individuals at random by case into groups of the observed sizes and counted how often a random split gave a difference as large as the observed one. We did this for four sets: all 649 individuals (142 and 507), the 142 individuals with overt conduct (96 and 46), the 433 covert-only individuals outside M (120 and 313) and the 387 outside E (74 and 313). Cases are shuffled and added to the first group until it reaches the observed size, so group sizes vary from split to split (Table B19). This is a description and not a test, because we chose the observed splits after seeing the results. We tabulated the espionage group by state link, custody and stage, the ransomware group and the stealer and banking-trojan group by their parts, and all five groups by source of record.
- *Re-reading in mixed batches.* We drew 176 DOJ records at random: 60 each from the overt-side and covert-side groups and all 56 eligible state-group records. All had been coded in scope with an in-scope individual. We shuffled them into 8 batches of 22 and had the first model read them again under the same instructions, to see whether batch context shaped its codes.
- *Unread releases.* We drew 300 releases at random from the 8,784 unread ones, with no restriction on period. Both models read them under the same instructions, to estimate what the word rules missed.
- *Second judgement of attributes.* The second model judged age, nationality, residence, custody and six flags for each named individual in each record. We fixed this instruction before the run. Batches and instructions of the last three items were committed at 05:56, before any of these readings.

### 3.10 Ethics

We used only records that public agencies published. We did not access leak sites or stolen data. We publish no personal names: the release has aggregates, rules, scripts and links to public records at case level. We make no attribution the records do not make. Many individuals are at the stage of an indictment, sanction or notice and have not been convicted; a name in a record is not a finding of guilt.

## 4. Results

Differences are the first group minus the second, in years for age and in percentage points (pt) for shares. Intervals are 95% case-level bootstrap intervals, written [lower, upper]. We run no hypothesis tests; we say whether an interval includes or excludes zero. Each section opens with the stage of its analyses: pre-specified (fixed before the final coding instructions were used), specified before tabulation, or post hoc (Section 3.6).

### 4.1 Sample

The main comparison rests on 649 individuals (77 overt-only, 507 covert-only and 65 dual-type) in 312 cases, and the covert type covers far more than the sale of stolen data. Table 1 gives counts only. The rule that only individually attributed conduct enters the comparison was pre-specified; the additions to the collection made during coding, the name-merge fixes and the leaving out of the four individuals found only in targeted or off-list records were specified before tabulation (Section 3.8).

Name merging turned 2,430 name mentions into 1,280 individuals, 1,239 of them with in-scope conduct. We left out 157 individuals described only as a group, because their records state no conduct of their own, and 429 whose only conduct was skimming, which involves neither intrusion nor malware (Section 3.2). Of the 157, 123 enter a check that adds group-level individuals with the group's type, and the other 34 had skimming only (Table B9). The 312 cases are 48 overt-type, 237 covert-type and 27 mixed.

**Table 1. Sample**

| Item | N |
| :--- | ---: |
| **Records** |  |
| US Department of Justice (DOJ) press releases | 1,728 |
| Sanctions records | 66 |
| Records of non-US agencies | 97 |
| Records coded by both models (total) | 1,891 |
| **Scope judgment (does the record describe in-scope conduct?)** |  |
| in scope: yes | 1,029 |
| in scope: no | 851 |
| in scope: unclear | 11 |
| **Individuals** |  |
| Name mentions across records | 2,430 |
| Unique individuals after name merging | 1,280 |
| Individuals with in-scope conduct | 1,239 |
| **Not in the main comparison** |  |
| no in-scope conduct | 41 |
| found only in the four targeted or off-list records | 4 |
| described only as a group, no named individual conduct | 157 |
| skimming only | 429 |
| **Main comparison sample** | 649 |
| overt-only | 77 |
| covert-only | 507 |
| dual-type (both types) | 65 |
| **Cases (connected components)** |  |
| All cases | 477 |
| Cases in the main comparison sample | 312 |
| of which overt-type / covert-type / mixed | 48 / 237 / 27 |

*Counts only; no inference.* Records are 2014 to 2026. A case is a connected component of individuals named in the same record. Individuals are merged across records by name variants and birth year. The largest case is the case with the most individuals in the main comparison (which is also the case with the most dual-type individuals, 24 of 65).

Overt conduct has two subtypes. Of the 142 individuals with overt conduct (77 overt-only and 65 dual-type), 96 have ransomware on record and 47 have extortion without encryption; one has both (Table 5b). Covert conduct is broad. The largest subtypes are other covert (215 individuals), espionage (128), card (77) and stealer (71), and an individual can carry several. Most of the 215 with other covert conduct have an intrusion role and a motive of sale or misuse (Table B8a). We therefore speak of covert conduct and not of data theft.

In a post hoc comparison with the covert type limited to card, database sale, stealer, access broker and market administrator (103 overt-only, 207 covert-only and 39 dual-type individuals), the investment-marker difference excludes zero (+18.5 pt [+4.9, +31.0]) and the other nine differences include zero (Table B8b).

### 4.2 Pre-specified comparison of single-type groups

In the pre-specified comparison, the 95% interval of the overt-only minus covert-only difference includes zero for age, FSU nationality or residence, at large, solo offending, nationality concentration, investment markers and treaty residence (Table 2, Figure 1). The comparison and its items are pre-specified; who enters the groups, how cases are built and the solo definition used for scoring were specified before tabulation (Section 3.8). The comparison leaves out the dual-type individuals, which Section 4.3 returns to.

**Table 2. Pre-specified comparison: overt-only versus covert-only individuals**

| Item | Overt-only | Covert-only | Dual-type | Diff (overt-only − covert-only) | 95% interval |
|:-----------------------------------|-----------:|------------:|----------:|------------------:|---------------:|
| Age, median (years) | 32.50 | 33.00 | 34.00 | -0.50 | [-4.00, +2.00] |
| Activity span, median (years) (supplement to U1) | 1.00 | 2.00 | 0.00 | -1.00 | [-2.00, +0.00] |
| FSU nationality or residence, share | 34.7% | 27.3% | 64.6% | +7.4 pt | [-11.7, +26.1] |
| FSU, log odds ratio |  |  |  | +0.35 | [-0.62, +1.21] |
| At large, share | 13.6% | 21.9% | 70.2% | -8.3 pt | [-24.6, +7.7] |
| Named individuals per case, mean (case types: overt / covert / mixed) [a] | 1.81 | 2.51 | 5.15 | -0.70* | [-1.35, -0.01] |
| Named individuals per case, median (case types) [a] | 1.00 | 1.00 | 2.00 | +0.00 | [+0.00, +0.00] |
| Individuals named in the same record(s), mean per individual (incl. self) | 2.78 | 5.08 | 6.60 | -2.30* | [-3.73, -0.70] |
| Solo (no co-offender, group or unnamed accomplice on record), share | 11.7% | 12.0% | 4.6% | -0.3 pt | [-8.1, +8.9] |
| (reference) Solo, not using statements that imply co-offenders | 23.4% | 20.5% | 9.2% | +2.9 pt | [-8.1, +15.3] |
| Top-3 nationality share | 58.0% | 59.2% | 80.5% | -1.2 pt | [-17.3, +19.5] |
| Nationality HHI | 0.16 | 0.14 | 0.43 | +0.02 | [-0.07, +0.16] |
| Investment markers (at least one), share | 32.5% | 25.6% | 63.1% | +6.8 pt | [-9.8, +21.7] |
| Resides in a treaty country (US extradition treaty), share | 68.4% | 62.4% | 19.7% | +6.0 pt | [-11.9, +24.3] |

Overt-only versus covert-only comparison (n = 77 overt-only, 507 covert-only, 65 dual-type individuals; 312 cases). The comparison and the items are *pre-specified*; who enters (collection, name-merge fixes), how cases are built, and the solo definition used for scoring are *specified before tabulation* (Section 3.8). The dual-type column is descriptive and is not part of the comparison. Differences are overt-only minus covert-only; shares in percentage points (pt). 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). \* = the 95% interval of the difference excludes 0. Rows marked (reference) or supplementary are not part of the scored set. [a] For per-case rows the three columns are case types (overt / covert / mixed), not groups of individuals, and the difference is overt-type minus covert-type cases (cases: overt 48, covert 237, mixed 27). Scoring thresholds (3 years of median age for U1, 10 points of solo share for U2) were set when the predictions were recorded; they are not set by the hypothesis. The case-size and co-named-individuals rows are the only rows whose intervals exclude 0; they are not among the scored predictions. Activity span: the latest end year (the start year when no end year is given) minus the earliest start year of an individual's described acts; individuals without a start year are left out (60 overt-only, 365 covert-only, 53 dual-type individuals have a span). The dual-type median is 0.00 because 31 of the 53 dual-type individuals with a span have a span of 0 (a span of 0 means that the latest end year, or the start year when none is given, equals the earliest start year; overt-only 28 of 60, covert-only 113 of 365). Whether a zero comes from a missing end year or from an end year equal to the start year is not separated in the data used here.

![Figure 1](fig/fig1_prespecified.png)

**Figure 1.** Pre-specified comparison of individuals with overt-only conduct (extortion) and covert-only conduct (theft): difference, overt-only minus covert-only, in five shares (percentage points; left) and in median age (years; right). Points are the main-comparison differences and bars are 95% intervals from a case-level bootstrap (2,000 resamples); the vertical line at 0 marks no difference, so an interval that does not reach the line is a difference the data distinguish from zero. The red bars mark the scoring thresholds recorded with the predictions before coding: +3 years for age (U1) and, for solo, covert-only 10 points higher, which is −10 on this axis (U2); the other three shares had no numerical threshold. n = 77 overt-only and 507 covert-only individuals.

Two intervals are informative about size. Median age is 32.5 years for overt-only and 33.0 for covert-only (−0.5 [−4.0, +2.0]), and solo offending is 11.7% and 12.0% (−0.3 pt [−8.1, +8.9]). An interval that includes zero is not a finding of equality; it means no difference was shown. What these two intervals exclude is set by scoring thresholds, 3 years of median age (U1) and 10 points of solo share (U2), which were set when the predictions were recorded. In the main analysis the age interval excludes an overt-only group 3 or more years older, and the solo interval, whose upper end for covert-only minus overt-only is 8.1, excludes a covert-only group 10 or more points more often solo. Each exclusion is one-sided. In 6 of the 19 alternative conditions the age interval reaches the 3-year threshold, and in 6 the solo interval reaches 10 points (Table B2); there the threshold difference is not excluded.

For FSU nationality or residence (34.7% against 27.3%, +7.4 pt [−11.7, +26.1]) and at large (13.6% against 21.9%, −8.3 pt [−24.6, +7.7]) the intervals are wide in both directions. Solo depends on its definition: leaving out statements that imply co-offenders gives 23.4% and 20.5% (+2.9 pt [−8.1, +15.3]). Custody is not stated for 18 of 77 overt-only and 164 of 507 covert-only individuals; setting every such individual to at large, or every one to in custody, gives at-large differences of −13.4 and −4.4 pt (post hoc; Table B4b).

The overt-only group changes with time (post hoc, point estimates; Table 2b). Among overt-only individuals first recorded in 2020 or earlier (25 individuals) the median age is 28.0 and the FSU share 12.0%; from 2021 (52 individuals) they are 34.0 and 46.0%. The FSU difference is therefore −15.8 pt in the earlier period and +19.4 pt in the later one, and neither interval excludes zero (Table B1b). The at-large difference of −20.9 pt in the earlier period is starred there, but overt-only is 0% in every resample, so its interval reflects only the covert-only group (Table B9b). The pooled estimates average two different overt-only groups.

**Table 2b. Overt-only, covert-only and dual-type individuals by period of first record**

| Period | Item | Overt-only | Covert-only | Dual-type |
|:--------------------------------|:------------------|-----------:|------------:|----------:|
| First record in 2020 or earlier | Individuals (n) | 25 | 294 | 15 |
| First record in 2020 or earlier | Age, median (years) | 28.0 | 31.0 | 34.0 |
| First record in 2020 or earlier | FSU nationality or residence | 12.0% | 27.8% | 20.0% |
| First record in 2020 or earlier | At large | 0.0% | 20.9% | 77.8% |
| First record in 2020 or earlier | Investment markers (at least one) | 12.0% | 25.9% | 53.3% |
| First record in 2021 or later | Individuals (n) | 52 | 213 | 50 |
| First record in 2021 or later | Age, median (years) | 34.0 | 35.0 | 34.0 |
| First record in 2021 or later | FSU nationality or residence | 46.0% | 26.6% | 78.0% |
| First record in 2021 or later | At large | 20.5% | 23.4% | 68.4% |
| First record in 2021 or later | Investment markers (at least one) | 42.3% | 25.4% | 66.0% |

*Post hoc* (specified after the pre-specified results were seen); point estimates only, no intervals. n = 649 individuals (77 / 507 / 65). Period is the year of the individual's first record (2020 or earlier / 2021 or later). Shares are among individuals for whom the attribute is known (at large: among those with a custody statement; FSU: among those with a language-sphere label); age is the median over individuals with an age on record (the stated age, or the age computed from the date of birth, at the first in-scope record). Cells with few individuals (dual-type, 2020 or earlier: 15) are unstable.

Case size is the one measure of the scored set whose interval excludes zero, and we do not claim a difference. Overt-type cases name 1.81 individuals on average and covert-type cases 2.51 (−0.70 [−1.35, −0.01]); the upper end is within 0.01 of zero, and in 8 of the 19 conditions the interval includes zero (Table B1b). The comparison sets aside the 27 mixed cases; counting them with the overt-type cases gives +0.50 [−0.64, +1.92] (post hoc; Table B9c). The mean number of individuals named in the same record or records (2.78 and 5.08) also excludes zero [−3.73, −0.70]; it is not a scored measure, and we draw no conclusion from it.

### 4.3 All individuals with overt conduct, and the line between the types

Post hoc, counting the 65 dual-type individuals on the overt side makes the point estimates for FSU and at large higher and for treaty residence lower than in covert-only; the intervals that exclude zero are those for investment markers and for own malware, which is one of them (Table 3). The pre-specified comparison had left out 65 of these 142 individuals.

**Table 3. Individuals with overt conduct versus covert-only individuals (post hoc)**

| Item | Individuals with overt conduct (main) | Covert-only (main) | Diff, main | Diff, excluding the largest case | Diff, US DOJ records only |
|:-----------------------------------|------------------:|------------------:|------------------:|------------------:|------------------:|
| n individuals (overt conduct / covert-only) | 142 | 507 | 142 / 507 (312 cases) | 117 / 504 (311 cases) | 101 / 495 (304 cases) |
| Age, median (years) | 34.0 [30.0, 35.0] | 33.0 [31.0, 34.0] | +1.0 [-3.0, +3.0] | +0.0 [-4.0, +2.0] | -0.5 [-5.0, +2.5] |
| FSU nationality or residence | 48.6% [24.8%, 66.2%] | 27.3% [18.0%, 37.6%] | +21.3 pt [-2.1, +39.8] | +10.6 pt [-6.6, +27.6] | +6.9 pt [-11.6, +23.1] |
| At large | 38.7% [15.1%, 57.0%] | 21.9% [11.8%, 32.4%] | +16.8 pt [-7.7, +37.3] | +5.7 pt [-12.4, +23.7] | -6.1 pt [-19.5, +6.9] |
| Solo | 8.5% [3.7%, 15.0%] | 12.0% [8.6%, 15.8%] | -3.6 pt [-9.5, +3.4] | -1.8 pt [-8.7, +5.7] | -0.4 pt [-7.7, +7.9] |
| Top-3 nationality share | 66.5% [50.6%, 80.1%] | 59.2% [49.1%, 70.0%] | +7.3 pt [-11.3, +23.5] | +0.7 pt [-15.2, +18.9] | -5.9 pt [-20.5, +13.7] |
| Nationality HHI | 0.273 [0.126, 0.461] | 0.144 [0.109, 0.222] | +0.129 [-0.041, +0.301] | +0.040 [-0.071, +0.185] | -0.006 [-0.092, +0.104] |
| Investment markers (at least one) | 46.5% [32.0%, 56.7%] | 25.6% [19.2%, 32.1%] | +20.8 pt [+5.7, +32.7]* | +15.2 pt [+1.1, +27.1]* | +12.4 pt [-0.5, +24.7] |
| Own malware (one of the four investment markers) | 28.2% [12.6%, 41.5%] | 10.1% [7.1%, 13.5%] | +18.1 pt [+2.0, +31.6]* | +9.5 pt [-0.2, +19.0] | +4.5 pt [-3.8, +13.5] |
| Resides in a treaty country (US extradition treaty) | 43.2% [27.7%, 65.8%] | 62.4% [52.8%, 71.9%] | -19.2 pt [-36.2, +3.8] | -9.2 pt [-25.1, +8.5] | +2.7 pt [-14.8, +19.6] |
| State link on record | 22.5% [7.9%, 35.5%] | 23.9% [13.3%, 34.7%] | -1.3 pt [-18.4, +14.6] | -8.0 pt [-21.9, +7.4] | -16.5 pt [-26.7, -5.3]* |
| Individuals named in the same record(s), mean (incl. self) | 4.53 [2.56, 6.04] | 5.08 [3.79, 6.21] | -0.55 [-2.62, +1.29] | -1.57 [-3.01, -0.17]* | -1.79 [-3.19, -0.37]* |

*Post hoc.* Individuals with overt conduct = overt-only (77) + dual-type (65) = 142; covert-only = 507. The first two columns are the main analysis; the last three columns are differences (overt conduct − covert-only) in the main analysis, after removing the largest case (defined in the note to Table 1), and using US DOJ records only. Differences are in years, percentage points (pt) or index units. Age is the median over individuals with an age on record: the stated age, or the age computed from the date of birth, at the first in-scope record. 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). Own malware is one of the four investment markers, so its row is part of the investment-markers row above it. Intervals are not corrected for multiple comparisons (11 items × 3 conditions). \* = the 95% interval of the difference excludes 0. 

Against 507 covert-only individuals, the 142 individuals with overt conduct differ by +21.3 pt in FSU [−2.1, +39.8], +16.8 pt at large [−7.7, +37.3], −19.2 pt in treaty residence [−36.2, +3.8], +20.8 pt in investment markers [+5.7, +32.7] and +18.1 pt in own malware [+2.0, +31.6]. Without the largest case the first three point estimates fall to +10.6, +5.7 and −9.2. Investment markers remain (+15.2 [+1.1, +27.1]), and own malware reaches zero (+9.5 [−0.2, +19.0]). In US DOJ records only the first three are +6.9, −6.1 and +2.7, so at large and treaty residence change sign, and the intervals for investment markers (+12.4 [−0.5, +24.7]) and own malware (+4.5 [−3.8, +13.5]) include zero. The intervals are not corrected for the 11 items and 3 conditions.

A line between the two types accounts for little of the variation among the 649 individuals (post hoc; Table 3b). The line between the 142 individuals with overt conduct and the 507 covert-only individuals accounts for 0.0% to 4.6% of the variation across eight items, with an interval upper end of at most 14.9%; the pre-specified two groups (77 against 507) account for 0.0% to 1.5%. The range is 0.1% to 1.7% without the largest case, 0.0% to 2.4% in US DOJ records only and 0.1% to 3.3% with the second model's attributes. Small is not none. For own malware (4.6%) and investment markers (3.5%), a line drawn at random, by case, around as many individuals reaches the share of the type line in 0.28% and 0.56% of 40,000 draws; for FSU, being at large and treaty residence it does so in 10.0%, 17.7% and 12.6% (Table B19d). This is a description and not a test. The two markers are the items whose intervals exclude zero in Table 3, and the own-malware difference depends on the largest case.

Other lines account for more. Among the 449 individuals with a custody statement, a state link accounts for 34.9% of the variation in being at large [13.2, 54.6], and records from the US DOJ alone for 32.3% [11.3, 51.8]. Among the 512 individuals with a known residence, the two lines account for 29.6% [18.8, 40.2] and 27.0% [12.1, 40.0] of the variation in treaty residence. The at-large shares move with the 200 individuals whose custody is not stated. Counting all of them as at large gives 28.5% and 18.1%, and counting all as in custody gives 6.9% and 11.9%; filling the two sides of the state-link line in opposite ways gives anything from 0.0% to 58.8%. The two lines overlap, and together they account for 53.6% [30.0, 72.2]. Of the 60 individuals with a state link and a custody statement, 43 are in group E of Section 4.4 (Table B20e). A line around two other groups of Section 4.4, R and M together, accounts for 19.9% of the variation in own malware [10.3, 29.3]. We chose these eight lines after seeing the results, other lines could be drawn, and we do not add their shares or rank them.

```{=latex}
\begin{landscape}\footnotesize
```

**Table 3b. Share of variation explained by a single dividing line (post hoc)**

**(a) Share of variation explained by each dividing line**

| Dividing line | Individuals on the line / in the line's universe | Age (mean) | FSU nationality or residence | At large | Solo | Investment markers (at least one) | Own malware | Resides in a treaty country (US extradition treaty) | State link on record |
|:-----------------------------------|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| (a) Type: overt conduct on record | 142 / 649 | 0.1% [0.0%, 2.3%] | 3.6% [0.0%, 13.8%] | 2.7% [0.0%, 14.9%] | 0.2% [0.0%, 1.7%] | 3.5% [0.2%, 9.7%] | 4.6% [0.1%, 13.5%] | 2.7% [0.0%, 10.9%] | 0.0% [0.0%, 3.1%] |
| (b) Ransomware on record | 96 / 649 | 1.2% [0.0%, 4.5%] | 11.0% [1.2%, 26.2%] | 7.4% [0.0%, 25.8%] | 2.2% [1.1%, 3.8%] | 6.0% [1.0%, 13.5%] | 10.2% [1.2%, 22.0%] | 10.4% [1.5%, 22.4%] | 0.2% [0.0%, 4.7%] |
| (c) In group R or M (ransomware on record, or covert-only with stealer or banking-trojan conduct and no espionage) | 170 / 649 | 0.6% [0.0%, 3.4%] | 15.7% [3.5%, 31.9%] | 2.3% [0.0%, 14.3%] | 3.2% [1.2%, 5.7%] | 8.7% [3.2%, 17.0%] | 19.9% [10.3%, 29.3%] | 8.2% [0.6%, 21.0%] | 0.4% [0.0%, 6.0%] |
| (d) Espionage on record (all individuals of the main analysis) | 128 / 649 | 1.5% [0.1%, 4.5%] | 0.2% [0.0%, 6.6%] | 22.8% [3.1%, 47.1%] | 2.3% [0.7%, 4.5%] | 0.9% [0.0%, 7.0%] | 0.1% [0.0%, 1.8%] | 13.2% [3.6%, 26.8%] | 65.7% [39.5%, 87.5%] |
| (e) State link on record | 153 / 649 | 1.8% [0.2%, 4.6%] | 0.8% [0.0%, 8.4%] | 34.9% [13.2%, 54.6%] | 3.9% [2.3%, 5.9%] | 2.0% [0.0%, 9.0%] | 0.1% [0.0%, 2.2%] | 29.6% [18.8%, 40.2%] | — |
| (f) Records from the US DOJ only | 535 / 649 | 1.6% [0.1%, 4.3%] | 13.7% [1.3%, 30.2%] | 32.3% [11.3%, 51.8%] | 2.7% [1.3%, 4.4%] | 0.9% [0.0%, 4.9%] | 3.5% [0.0%, 11.8%] | 27.0% [12.1%, 40.0%] | 16.9% [4.4%, 29.8%] |
| (g) First record in 2021 or later | 315 / 649 | 1.8% [0.0%, 5.8%] | 1.6% [0.0%, 9.2%] | 1.3% [0.0%, 8.7%] | 0.8% [0.0%, 3.3%] | 0.9% [0.0%, 4.2%] | 0.6% [0.0%, 3.8%] | 1.3% [0.0%, 8.5%] | 1.0% [0.0%, 7.8%] |
| (h) The two groups of the pre-specified comparison (overt-only against covert-only; dual-type individuals left out) | 77 / 584 | 0.0% [0.0%, 1.7%] | 0.3% [0.0%, 4.3%] | 0.5% [0.0%, 3.3%] | 0.0% [0.0%, 1.0%] | 0.3% [0.0%, 2.9%] | 0.2% [0.0%, 2.4%] | 0.2% [0.0%, 2.7%] | 1.5% [0.0%, 4.6%] |

**(b) Individuals with a known value for the at-large and treaty-country items**

| Dividing line | Individuals (on the line / not) | With a custody statement, for the at-large item (on the line / not) | With a known residence status, for the treaty-country item (on the line / not) |
|:-----------------------------------|------------------:|------------------:|------------------:|
| (a) Type: overt conduct on record | 142 / 507 | 106 / 343 | 118 / 394 |
| (b) Ransomware on record | 96 / 553 | 66 / 383 | 78 / 434 |
| (c) In group R or M (ransomware on record, or covert-only with stealer or banking-trojan conduct and no espionage) | 170 / 479 | 126 / 323 | 138 / 374 |
| (d) Espionage on record (all individuals of the main analysis) | 128 / 521 | 55 / 394 | 75 / 437 |
| (e) State link on record | 153 / 496 | 60 / 389 | 96 / 416 |
| (f) Records from the US DOJ only | 535 / 114 | 390 / 59 | 420 / 92 |
| (g) First record in 2021 or later | 315 / 334 | 205 / 244 | 235 / 277 |
| (h) The two groups of the pre-specified comparison (overt-only against covert-only; dual-type individuals left out) | 77 / 507 | 59 / 343 | 57 / 394 |

**(c) Custody not stated, and the share of the variation in being at large that three lines explain**

| Dividing line | Gaps left out (as in the first table) | All gaps counted as at large | All gaps counted as in custody | Opposite on the two sides of the line (range of the point estimates) |
|:----------------------------------|------------------:|------------------:|------------------:|------------------:|
| (e) State link on record | 34.9% [13.2%, 54.6%] | 28.5% [17.4%, 39.1%] | 6.9% [0.2%, 20.2%] | 0.0% to 58.8% |
| (f) Records from the US DOJ only | 32.3% [11.3%, 51.8%] | 18.1% [8.3%, 27.8%] | 11.9% [1.6%, 26.2%] | 0.3% to 51.4% |
| (a) Type: overt conduct on record | 2.7% [0.0%, 14.9%] | 0.3% [0.0%, 4.3%] | 2.3% [0.0%, 12.0%] | 2.3% to 14.8% |

The same three lines with the second model's attributes (individuals with a custody statement: 541; with a state link: 116):

| Dividing line | At large | Resides in a treaty country |
|:----------------------------------|------------------:|------------------:|
| (e) State link on record | 34.0% [16.3%, 54.4%] | 22.9% [10.5%, 38.8%] |
| (f) Records from the US DOJ only | 27.5% [12.4%, 42.2%] | 28.1% [11.3%, 43.1%] |
| (a) Type: overt conduct on record | 1.2% [0.0%, 8.3%] | 2.9% [0.0%, 12.9%] |

**(d) The type line (a) under four conditions**

| Condition | Age (mean) | FSU nationality or residence | At large | Solo | Investment markers (at least one) | Own malware | Resides in a treaty country (US extradition treaty) | State link on record | Range over the eight items |
|:-----------------------------------|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| Main analysis (649 individuals, 312 cases, 142 on the line) | 0.1% [0.0%, 2.3%] | 3.6% [0.0%, 13.8%] | 2.7% [0.0%, 14.9%] | 0.2% [0.0%, 1.7%] | 3.5% [0.2%, 9.7%] | 4.6% [0.1%, 13.5%] | 2.7% [0.0%, 10.9%] | 0.0% [0.0%, 3.1%] | 0.0% to 4.6% |
| Excluding the largest case (621 individuals, 311 cases, 117 on the line) | 0.1% [0.0%, 1.9%] | 0.8% [0.0%, 6.1%] | 0.3% [0.0%, 5.9%] | 0.1% [0.0%, 1.1%] | 1.7% [0.0%, 5.9%] | 1.3% [0.0%, 5.2%] | 0.5% [0.0%, 4.4%] | 0.6% [0.0%, 3.6%] | 0.1% to 1.7% |
| US DOJ records only (individuals rebuilt from the US DOJ records) (596 individuals, 304 cases, 101 on the line) | 0.1% [0.0%, 2.3%] | 0.3% [0.0%, 4.1%] | 0.3% [0.0%, 2.9%] | 0.0% [0.0%, 1.0%] | 1.1% [0.0%, 4.5%] | 0.3% [0.0%, 2.7%] | 0.0% [0.0%, 2.6%] | 2.4% [0.3%, 5.2%] | 0.0% to 2.4% |
| Attributes judged by the second model (649 individuals, 312 cases, 142 on the line) | 0.1% [0.0%, 2.3%] | 3.3% [0.0%, 13.5%] | 1.2% [0.0%, 8.3%] | 0.2% [0.0%, 1.6%] | 1.4% [0.0%, 5.6%] | 1.7% [0.0%, 7.7%] | 2.9% [0.0%, 12.9%] | 1.7% [0.0%, 5.1%] | 0.1% to 3.3% |

*Post hoc.* Each row divides the individuals of its universe into two sets (on the line / not) and gives, for each item, the share of the variation of the item that the division explains: the between-group sum of squares divided by the total sum of squares, over the individuals with a known value; the age column is computed on the mean age (the other tables give the median). Percentages. Intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204) redrawing all cases of the individuals in the line's universe together (in (d), of the individuals of the condition); not corrected for multiple comparisons. A lower end of 0.0 comes from the fact that a share cannot be negative. The eight lines were chosen after the results were seen, and other lines can be drawn; they overlap (an individual can be on several lines), so the shares must not be added up and their order is not read. — = the item is the line itself (state link against the state-link line). Row (d) of (a), state-link column: The codebook defines espionage as taking information for a state or a third party, and 111 of the 120 E individuals have a state link on record, so the state-link difference largely follows from the definition. (b) A custody statement is missing for individuals whose custody is none of arrested, extradited, held abroad or at large; a residence status is missing when the residence is not known or its treaty status is not set. (c) The at-large item is a share of the individuals with a custody statement. 'All gaps counted as at large' and 'as in custody' fill the gaps for everyone; 'opposite' fills the gaps on the line as at large and those off the line as in custody, and the reverse, and gives the two results as a range of point estimates (no interval). Dividing the 449 individuals with a custody statement into the four sets formed by the state link (yes / no) and records from the US DOJ only (yes / no) explains 53.6% [30.0%, 72.2%] of the variation in being at large (sets of 33, 356, 26 and 34 individuals); two lines added together in a regression explain 49.8%. With the second model's attributes (the rebuild of Table B14) the three lines are drawn on the same 649 individuals. (d) The largest case is defined in the note to Table 1. 'US DOJ records only' uses the individuals rebuilt from the US DOJ records, as in Table 3. Restricted to the 535 individuals of the main analysis whose records are all US DOJ records (296 cases, 83 on the type line), the type line explains 0.0% to 1.3% across the eight items. 

```{=latex}
\end{landscape}
```

### 4.4 Subgroups within each type

Post hoc, we split each side by subtype, and we chose both splits after seeing the results (Table 4, Figure 2). The 142 individuals with overt conduct fall into R, ransomware on record (96), and X, extortion without encryption only (46). The 507 covert-only individuals fall into E, espionage on record (120), M, stealer or banking-trojan conduct without espionage (74), and O, all others (313). No covert-only individual has both espionage and stealer or banking-trojan conduct, so the three groups do not depend on the order of the split; which subtypes to pool was our choice. Table B15 gives all eleven subtypes. Among covert-only individuals, the FSU share runs from 13.4% for other covert conduct (26 of 194) to 83.9% for banking trojans (26 of 31) across the eight covert subtypes with 30 or more individuals; skimming has 5 individuals, and an individual can carry several subtypes.

**Table 4. Subgroups within each type (post hoc)**

| Item | X: extortion without encryption only | R: ransomware | E: espionage | M: stealer or banking trojan, no espionage | O: the rest of covert-only |
|:-----------------------------------|------------------:|------------------:|------------------:|------------------:|------------------:|
| Individuals (n) | 46 | 96 | 120 | 74 | 313 |
| Cases (n) | 36 | 39 | 26 | 37 | 194 |
| Age, median (years) | 26.5 [23.0, 32.0] | 35.0 [33.0, 37.0] | 37.0 [34.5, 38.0] | 31.0 [28.0, 33.5] | 32.0 [31.0, 33.0] |
| FSU nationality or residence | 6.5% [0.0%, 15.4%] | 69.1% [41.5%, 85.3%] | 29.3% [5.1%, 57.6%] | 54.8% [33.3%, 73.5%] | 19.9% [13.7%, 27.0%] |
| At large | 12.5% [2.5%, 25.8%] | 54.5% [19.4%, 73.7%] | 81.6% [45.5%, 93.5%] | 16.7% [2.1%, 29.8%] | 10.7% [5.4%, 16.5%] |
| Solo | 26.1% [13.2%, 40.5%] | 0.0% [0.0%, 0.0%]† | 1.7% [0.0%, 5.3%] | 4.1% [0.0%, 10.3%] | 17.9% [13.2%, 23.0%] |
| Solo, reference definition (accomplice wording such as 'co-conspirators' is not used) | 37.0% [22.0%, 54.1%] | 7.3% [2.2%, 16.7%] | 1.7% [0.0%, 5.3%] | 17.6% [8.3%, 31.9%] | 28.4% [22.6%, 35.2%] |
| Investment markers (at least one) | 23.9% [10.6%, 40.0%] | 57.3% [41.5%, 66.9%] | 36.7% [19.0%, 58.9%] | 47.3% [32.9%, 63.5%] | 16.3% [10.2%, 22.8%] |
| Investment markers, excluding own malware | 21.7% [8.7%, 37.3%] | 24.0% [12.8%, 41.2%] | 33.3% [16.0%, 56.2%] | 10.8% [3.3%, 20.6%] | 14.4% [8.6%, 20.6%] |
| Own malware | 2.2% [0.0%, 7.3%] | 40.6% [21.0%, 54.4%] | 10.0% [3.0%, 19.7%] | 39.2% [26.2%, 54.8%] | 3.2% [1.3%, 5.4%] |
| Resides in a treaty country (US extradition treaty) | 87.5% [73.3%, 97.8%] | 20.5% [9.7%, 43.8%] | 14.7% [2.9%, 34.8%] | 53.3% [31.6%, 78.3%] | 76.7% [68.8%, 84.0%] |
| State link on record | 10.9% [1.9%, 23.1%] | 28.1% [7.1%, 43.8%] | 92.5% [78.6%, 99.1%] | 6.8% [0.0%, 16.4%] | 1.6% [0.0%, 3.8%] |

Number of individuals for whom the value is known (denominators):

| Denominator | X: extortion without encryption only | R: ransomware | E: espionage | M: stealer or banking trojan, no espionage | O: the rest of covert-only |
|:-----------------------------------|------------------:|--------------:|-------------:|------------------:|------------------:|
| Age, median (years) | 44 | 93 | 74 | 67 | 291 |
| FSU nationality or residence | 46 | 94 | 116 | 73 | 306 |
| At large | 40 | 66 | 49 | 60 | 234 |
| Solo | 46 | 96 | 120 | 74 | 313 |
| Solo, reference definition (accomplice wording such as 'co-conspirators' is not used) | 46 | 96 | 120 | 74 | 313 |
| Investment markers (at least one) | 46 | 96 | 120 | 74 | 313 |
| Investment markers, excluding own malware | 46 | 96 | 120 | 74 | 313 |
| Own malware | 46 | 96 | 120 | 74 | 313 |
| Resides in a treaty country (US extradition treaty) | 40 | 78 | 68 | 60 | 266 |
| State link on record | 46 | 96 | 120 | 74 | 313 |

Reference: the pooled groups (values of Tables 2 and 3; no intervals):

| Item | All with overt conduct (X + R; n = 142) | Overt-only (n = 77) | Covert-only (E + M + O; n = 507) |
|:-----------------------------------|------------------:|------------------:|------------------:|
| Individuals (n) | 142 | 77 | 507 |
| Age, median (years) | 34.0 | 32.5 | 33.0 |
| FSU nationality or residence | 48.6% | 34.7% | 27.3% |
| At large | 38.7% | 13.6% | 21.9% |
| Solo | 8.5% | 11.7% | 12.0% |
| Solo, reference definition (accomplice wording such as 'co-conspirators' is not used) | — | 23.4% | 20.5% |
| Investment markers (at least one) | 46.5% | 32.5% | 25.6% |
| Investment markers, excluding own malware | — | — | 18.3% |
| Own malware | 28.2% | 14.3% | 10.1% |
| Resides in a treaty country (US extradition treaty) | 43.2% | 68.4% | 62.4% |
| State link on record | 22.5% | 9.1% | 23.9% |

*Post hoc* (n = 649 individuals; 312 cases). Individuals with overt conduct (142) are split by overt subtype: X = extortion without encryption only (46), R = ransomware (96, with or without extortion without encryption); the two do not overlap, and both include dual-type individuals (16 and 49). The covert-only individuals (507) are split into three groups that do not overlap: E = espionage conduct on record (120), M = no espionage but stealer or banking trojan conduct on record (74), O = all other covert-only individuals (313). Age is the median over individuals with an age on record: the stated age, or the age computed from the date of birth, at the first in-scope record. FSU is among individuals with a language-sphere label; at large among those with a custody statement; treaty country among those with a known country of residence; other rows use all individuals in the group. Of the 96 R individuals, 83 have a group name on record, which the codebook does not count as solo; the other 13 have a co-defendant or accomplice wording on record (Table B18(e)). The reference definition drops the accomplice-wording rule; it is shown for each of the five groups, and in the reference table for a pooled group only where a value is available. Own malware is one of the four investment markers and is also shown as its own row; building or supplying the malicious tool is itself conduct of the type in the codebook. All 39 R individuals with the own-malware marker also have the develop role (Table B18(d)); so do all 29 M individuals with the marker (E: 10 of 12; O: 8 of 10). So, as with R, this item is part of how M is defined. The codebook defines espionage as taking information for a state or a third party, and 111 of the 120 E individuals have a state link on record, so the state-link difference largely follows from the definition. Of the 120 E individuals, 112 have a group name on record, so solo is not read for E either (Table B18(e)). The investment markers excluding own malware are shown for the five groups. Intervals: percentile intervals of a case-level bootstrap (2,000 resamples, seed 20261204), redrawing all 312 cases together. Not corrected for multiple comparisons. † = the interval collapsed to a single value because one group has 0% (or 100%) in every resample; it carries no information about uncertainty. Table 4a gives the differences between the five groups, Table 3b the share of variation that a single dividing line explains, Table 4c the six-group split by whether covert conduct is also on record.

![Figure 2](fig/fig2_subgroups.png)

**Figure 2.** Post hoc comparison of five subgroups of individuals on six attributes (median age in years; the other five as shares of individuals, %). On the overt side: individuals whose overt conduct is extortion without encryption only (n = 46) and individuals with ransomware conduct on record (n = 96, including dual-type individuals). On the covert-only side: individuals with espionage conduct (n = 120), those without espionage who have stealer or banking-trojan conduct (n = 74) and all other covert-only individuals (n = 313); no covert-only individual has both espionage and stealer or banking-trojan conduct, so the three groups do not depend on the order of the split; which subtypes to pool was chosen after the results were seen. Points are subgroup values and bars are 95% intervals from a case-level bootstrap (2,000 resamples; 312 cases resampled together). Shares are taken over the individuals for whom the value is known; the denominators are in Table 4. In the at-large, treaty-country and FSU panels the labels give the share with numerator/denominator (individuals with a known value); of the 120 covert-only individuals with espionage conduct, 71 have no custody statement, so the at-large share is over 49. The dashed and dotted vertical lines are the values of the two sets of individuals the five subgroups divide: all individuals with overt conduct (the first two subgroups together, n = 142) and all covert-only individuals (the last three together, n = 507). The values of the pre-specified overt-only group (n = 77) are in Table 2 and Figure 1. The lines have no intervals and are shown for orientation only. The state-link panel shows a difference that largely follows from the definition of espionage in the codebook (taking information for a state or a third party; 111 of the 120 have a state link on record). For at large, the difference between ransomware and extortion-without-encryption individuals has an interval that includes 0 when the largest case is excluded and when only US DOJ records are used (Table 4b). No correction was made for the number of comparisons.

#### The five groups

The five groups differ from one another, and the differences do not follow the type line (Table 4a gives all ten pairs). Within a type, R minus X is +62.6 pt in FSU nationality or residence [+33.2, +80.0] and −67.0 pt in treaty residence [−83.0, −40.0], and M minus O is +34.9 pt in FSU [+13.5, +53.5]. The banking-trojan individuals carry this difference: the 29 M individuals with banking-trojan conduct only are +62.8 pt above O [+31.1, +75.5], and for the 43 with stealer conduct only the difference is not shown (+13.4 pt [−4.9, +36.8]; Table B21b). The 29 are in 10 cases, and 2 of those hold 17 of them. Across types, R differs from O in all seven items other than solo offending, and X from M in FSU (−48.3 pt [−68.4, −25.7]). The difference between all 142 individuals and the 507 (Table 3) is a weighted mean of the six across-type pairs, so we do not set it against any one pair.

```{=latex}
\begin{landscape}\footnotesize
```

**Table 4a. Differences between the five groups: all ten pairs (post hoc)**

**(a) Within a type: the four pairs of groups of the same type**

| Item | Within type: R − X | Within type: E − O | Within type: M − O | Within type: E − M |
|:-----------------------------------|------------------:|------------------:|------------------:|------------------:|
| Age, median (years) | +8.5 [+2.5, +12.0]* | +5.0 [+2.0, +7.0]* | -1.0 [-3.0, +2.0] | +6.0 [+2.0, +8.5]* |
| FSU nationality or residence | +62.6 pt [+33.2, +80.0]* | +9.4 pt [-14.6, +36.9] | +34.9 pt [+13.5, +53.5]* | -25.5 pt [-57.6, +9.5] |
| At large | +42.0 pt [+4.6, +63.9]* | +70.9 pt [+34.0, +84.1]* | +6.0 pt [-9.2, +19.8] | +65.0 pt [+28.5, +84.4]* |
| Solo | -26.1 pt [-40.5, -13.3]* | -16.2 pt [-21.8, -10.6]* | -13.8 pt [-20.1, -6.2]* | -2.4 pt [-9.3, +3.0] |
| Investment markers (at least one) | +33.4 pt [+11.7, +49.1]* | +20.4 pt [+1.7, +43.6]* | +31.0 pt [+15.9, +48.7]* | -10.6 pt [-35.3, +15.7] |
| Own malware | +38.5 pt [+18.8, +52.4]* | +6.8 pt [-0.6, +16.8] | +36.0 pt [+23.2, +51.5]* | -29.2 pt [-46.3, -12.9]* |
| Resides in a treaty country (US extradition treaty) | -67.0 pt [-83.0, -40.0]* | -62.0 pt [-75.4, -41.7]* | -23.4 pt [-44.2, -0.2]* | -38.6 pt [-66.2, -10.0]* |
| State link on record | +17.3 pt [-6.7, +35.3] | +90.9 pt [+76.6, +97.8]* | +5.2 pt [-2.4, +14.4] | +85.7 pt [+70.2, +96.5]* |

**(b) Across types: the six pairs of an overt group and a covert-only group**

| Item | Across types: R − E | Across types: R − M | Across types: R − O | Across types: X − E | Across types: X − M | Across types: X − O |
|:-----------------------------------|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| Age, median (years) | -2.0 [-4.0, +1.0] | +4.0 [+0.0, +6.5] | +3.0 [+1.0, +5.0]* | -10.5 [-13.5, -4.5]* | -4.5 [-8.5, +1.0] | -5.5 [-9.0, +0.0] |
| FSU nationality or residence | +39.8 pt [-0.5, +69.9] | +14.4 pt [-14.6, +37.6] | +49.2 pt [+21.3, +66.2]* | -22.8 pt [-52.0, +2.7] | -48.3 pt [-68.4, -25.7]* | -13.4 pt [-22.9, -3.0]* |
| At large | -27.1 pt [-65.0, +12.8] | +37.9 pt [+2.3, +60.8]* | +43.9 pt [+8.7, +64.0]* | -69.1 pt [-84.2, -33.4]* | -4.2 pt [-21.9, +15.5] | +1.8 pt [-10.6, +16.1] |
| Solo | -1.7 pt [-5.4, +0.0] | -4.1 pt [-10.3, +0.0] | -17.9 pt [-23.1, -13.2]* | +24.4 pt [+11.0, +38.9]* | +22.0 pt [+7.7, +36.8]* | +8.2 pt [-5.4, +23.2] |
| Investment markers (at least one) | +20.6 pt [-6.2, +40.6] | +10.0 pt [-13.7, +27.8] | +41.0 pt [+24.4, +52.4]* | -12.8 pt [-38.0, +10.5] | -23.4 pt [-45.1, -2.2]* | +7.6 pt [-7.0, +24.5] |
| Own malware | +30.6 pt [+8.8, +45.6]* | +1.4 pt [-25.8, +21.8] | +37.4 pt [+18.0, +51.0]* | -7.8 pt [-18.0, +0.8] | -37.0 pt [-53.1, -23.4]* | -1.0 pt [-4.9, +4.7] |
| Resides in a treaty country (US extradition treaty) | +5.8 pt [-15.8, +31.5] | -32.8 pt [-55.2, -6.6]* | -56.2 pt [-69.2, -32.8]* | +72.8 pt [+51.0, +89.5]* | +34.2 pt [+6.2, +58.9]* | +10.8 pt [-4.4, +23.7] |
| State link on record | -64.4 pt [-86.7, -45.5]* | +21.4 pt [+6.4, +33.2]* | +26.5 pt [+5.4, +42.2]* | -81.6 pt [-94.1, -66.3]* | +4.1 pt [-8.4, +18.5] | +9.3 pt [-0.1, +21.7] |

*Post hoc* (n = X 46 / R 96 / E 120 / M 74 / O 313 individuals; 312 cases). Differences are in years, percentage points (pt) or index units. Within a type: the two overt subtypes (R − X) and the covert-only groups (E − O, M − O, E − M); across types: an overt subtype against a covert-only group. Age is the median over individuals with an age on record: the stated age, or the age computed from the date of birth, at the first in-scope record. 95% intervals: percentile intervals from a case-level bootstrap redrawing all cases of the condition together (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). Not corrected for multiple comparisons. \* = the 95% interval of the difference excludes 0. The difference between the two types as pooled in Table 3 (142 individuals with overt conduct against 507 covert-only) corresponds, for each share, to a mean of the six differences of (b) weighted by the group sizes (individuals with a known value), so it should not be compared in size with the difference of a single pair in (a). The codebook defines espionage as taking information for a state or a third party, and 111 of the 120 E individuals have a state link on record, so the state-link difference largely follows from the definition. This applies to the state-link row of the pairs that include E. Solo is not read for the pairs that include R or E: all R individuals are coded not solo (83 of the 96 have a group name on record, which the codebook does not count as solo; the other 13 have a co-defendant or accomplice wording on record), and 112 of the 120 E individuals have a group name on record (Table B18(e)); the intervals of the solo differences for these pairs reflect only the other group's spread.

```{=latex}
\end{landscape}
```

Dividing the 142 individuals with overt conduct at random, by case, into a first group of at least 96 and a second of at most 46 (100,000 times; the first group has 96 to 120 individuals because cases are not split) gives a difference as large as R minus X in about 0.1% of splits for FSU, about 0.02% for treaty residence and 7.1% for being at large (Table B19a). Two other rules for forming the groups give between 0.01% and 0.16% for FSU (Table B19e). We chose the M group among many ways of pooling subtypes after seeing the results, so we do not read the corresponding share for M minus O. This is a comparison, not a test, and we chose the splits after the results.

#### Espionage

The codebook defines espionage as taking information for a state or a third party, and 111 of the 120 E individuals have a state link on record, so the state-link difference largely follows from the definition. Being at large, treaty residence and state link are one fact for E, and we count them once. The at-large share of 81.6% is over the 49 E individuals whose custody is stated; for 71 it is not, and 67 of those are at the stage of an indictment (Table B20). All 40 E individuals at large are at that stage, 39 have a state link, and all have a US DOJ record. The E minus O difference in being at large ranges from +0.1 pt [−25.9, +22.2] to +84.5 pt [+75.4, +90.3] when unstated custody is filled in opposite ways. We read it as a property of how announcements are made: foreign defendants with a state link are charged and announced without being in custody. We do not read solo offending for E, because 112 of the 120 have a group name on record.

#### Ransomware and the other groups

R and M are not shown to differ in FSU nationality or residence (+14.4 pt [−14.6, +37.6]) or in own malware (+1.4 pt [−25.8, +21.8]), but a difference of 37 points in FSU is not excluded. In US DOJ records only, their differences in being at large, treaty residence and state link include zero (Table B16); the state-link difference (+21.4 [+6.4, +33.2]) falls to +8.3 [+1.6, +20.0] in the second model's attributes (Table B14). R is divided inside (Table B21): the 37 R individuals who also have stealer or banking-trojan conduct (24 of them in one case) have an FSU share of 97.3% and 93.3% at large, against 50.9% and 22.2% for the other 59. X and O are not shown to differ in age (−5.5 years [−9.0, +0.0]), being at large, own malware or treaty residence; they differ in FSU (−13.4 pt [−22.9, −3.0]). An interval that includes zero does not show that two groups are alike.

The R minus X contrast in origin and residence holds under most conditions (Table 4b): the interval excludes zero in 8 of 9 conditions for FSU and for treaty residence, the exception being first records in 2020 or earlier, where R has 18 individuals. FSU origin and treaty residence are close to one fact, since for 357 of the 370 individuals in the English-speaking or FSU spheres the sphere alone fixes treaty status (Table B18b), so we count them once. The age difference reaches zero in 4 conditions, and being at large excludes zero only in the main analysis and for first records from 2021. The own-malware marker goes with the developer role in all 39 R and all 29 M individuals who carry it (Table B18d and the note to Table 4), so it is partly built into both groups.

**Table 4b. The R − X differences under nine conditions (post hoc)**

| Condition | X (n) | R (n) | R − X: Age, median (years) | R − X: FSU nationality or residence | R − X: At large | R − X: Own malware | R − X: Resides in a treaty country (US extradition treaty) |
|:-----------------------------------|------:|------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| Main analysis | 46 | 96 | +8.5 [+2.5, +12.0]* | +62.6 pt [+33.2, +80.0]* | +42.0 pt [+4.6, +63.9]* | +38.5 pt [+18.8, +52.4]* | -67.0 pt [-83.0, -40.0]* |
| Excluding the largest case | 46 | 71 | +7.5 [+2.0, +11.0]* | +51.4 pt [+27.7, +71.6]* | +27.9 pt [-2.7, +53.0] | +28.8 pt [+14.8, +40.8]* | -59.2 pt [-78.9, -34.1]* |
| Excluding the five cases with the most R individuals | 46 | 46 | +7.5 [+1.0, +11.0]* | +38.9 pt [+19.1, +60.1]* | +1.3 pt [-16.2, +20.3] | +23.9 pt [+10.2, +39.5]* | -40.8 pt [-65.3, -14.6]* |
| US DOJ records only | 46 | 55 | +8.0 [+2.0, +12.0]* | +50.9 pt [+23.8, +73.0]* | +6.9 pt [-14.5, +26.1] | +23.3 pt [+10.3, +36.2]* | -44.6 pt [-68.4, -17.0]* |
| In custody only | 35 | 30 | +7.5 [-2.0, +12.0] | +57.6 pt [+33.3, +81.4]* | +0.0 pt [+0.0, +0.0]† | +17.1 pt [+1.0, +34.3]* | -21.1 pt [-40.9, -5.0]* |
| First record in 2020 or earlier | 22 | 18 | +5.0 [-5.0, +9.5] | +23.2 pt [-2.3, +60.4] | +13.3 pt [-31.2, +60.5] | +22.2 pt [+0.0, +55.6] | -44.3 pt [-78.6, +6.9] |
| First record in 2021 or later | 24 | 78 | +10.5 [+0.0, +15.0] | +70.6 pt [+39.4, +87.4]* | +52.9 pt [+11.1, +71.9]* | +40.7 pt [+17.5, +54.7]* | -82.0 pt [-92.6, -53.8]* |
| Individuals on whom both models agree about the extortion type | 29 | 76 | +6.0 [+0.0, +11.0] | +60.6 pt [+33.3, +79.4]* | +23.4 pt [-9.2, +49.1] | +34.2 pt [+20.0, +45.1]* | -59.0 pt [-79.1, -29.6]* |
| R = individuals either model labels ransomware | 34 | 108 | +7.0 [+0.5, +11.0]* | +60.3 pt [+34.3, +78.4]* | +33.2 pt [-2.1, +56.6] | +37.0 pt [+18.9, +50.4]* | -60.8 pt [-79.0, -31.4]* |

*Post hoc.* R − X (ransomware minus extortion without encryption only) for five items, in each condition. Years or percentage points (pt). In the conditions 'excluding the largest case' and 'excluding the five cases with the most R individuals', the cases are removed as described in Table B17; 'in custody only' keeps individuals who are arrested, extradited or held abroad; the period is the year of the individual's first record; 'both models agree' keeps individuals whose extortion type (X or R) the first and second model give alike (Table B18); 'either model' puts into R every individual that either model labels ransomware. The intervals redraw all cases of the condition together. Table B16 gives the differences within and across types in the second and fourth conditions, Table B17 the differences from covert-only. 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). Not corrected for multiple comparisons. \* = the 95% interval of the difference excludes 0. † = the interval collapsed to a single value because one group has 0% (or 100%) in every resample; it carries no information about uncertainty. 

Read as the hypothesis is worded, which names ransomware, R differs from the 507 covert-only individuals in FSU nationality or residence (+41.9 pt [+14.3, +59.5]), own malware and treaty residence (Table B17). The FSU difference depends on a few cases: without the five cases with the most R individuals it is +20.8 pt [−0.3, +42.3], with cases joined by group name the interval is [−0.1, +61.2], and among first records in 2020 or earlier it is +0.0 pt [−23.6, +35.8]. R is not shown to be older at the time of the record (+2.0 years [+0.0, +4.0]); at the start of the conduct it is older by 4.0 years [+1.0, +6.0]. X is younger than covert-only individuals in the main analysis (−6.5 years [−9.0, −0.5]). The interval excludes zero in the 4 conditions that keep the 46 X individuals unchanged and includes zero in the 5 that change who is in X (Table B17a). The youth is carried by the 15 X individuals with an age who live outside the United States (median 23.0; −10.0 years [−12.0, −3.5] against covert-only individuals there; Table B18a). X is more often solo than covert-only (+14.1 pt [+1.0, +29.1]), with the lower end near zero. Against O the difference is not shown (+8.2 pt [−5.4, +23.2]; Table B18e). Solo is 0% in R because an individual with a group name on record is not counted as solo, and 83 of the 96 have one, so we do not read solo differences that involve R. A condition fixed before coding, which limits the overt type to ransomware, points the same way for FSU (Section 4.7).

#### How individuals come to be named

These contrasts are bound up with how individuals come to be named (Tables B18a and B20). All 46 X individuals have a US DOJ record, and 45 have no other. Of the 36 R individuals at large, 35 have a sanctions or non-US record. A custody statement is on record for 87.0% of X, 68.8% of R, 40.8% of E, 81.1% of M and 74.8% of O. Separating the 535 individuals whose records are from the US DOJ alone from the other 114 gives differences of −73.7 pt in being at large [−84.1, −54.6] and +66.7 pt in treaty residence [+56.1, +75.0], as large as the R minus X differences (+42.0 and −67.0) or larger. A difference between these groups cannot be separated from who is named.

Table 4c splits X and R by whether covert conduct is also on record. The kind of extortion separates age and FSU more than covert conduct does: the 30 X individuals without covert conduct and the 16 with it have FSU shares of 6.7% and 6.2%, and the 47 and 49 in R have 53.3% and 83.7%, with overlapping intervals. Being at large is the exception in R (22.6% and 82.9%).

**Table 4c. Six groups by overt subtype and presence of covert conduct (post hoc)**

| Item | Covert-only | Extortion without encryption only, no covert conduct | Ransomware, no covert conduct | Dual-type (all) | Dual-type: extortion without encryption only on the overt side | Dual-type: ransomware on the overt side |
|:-----------------------------------|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| Individuals (n) | 507 | 30 | 47 | 65 | 16 | 49 |
| Cases (n) | 249 | 24 | 28 | 26 | 13 | 13 |
| Age, median (years) | 33.0 [31.0, 34.0] | 26.0 [23.5, 34.0] | 34.0 [31.0, 36.0] | 34.0 [29.0, 36.0] | 27.0 [22.0, 33.0] | 35.5 [33.0, 37.0] |
| FSU nationality or residence | 27.3% [18.0%, 37.9%] | 6.7% [0.0%, 17.9%] | 53.3% [28.9%, 74.0%] | 64.6% [23.1%, 85.5%] | 6.2% [0.0%, 21.4%] | 83.7% [39.3%, 98.2%] |
| At large | 21.9% [12.0%, 31.6%] | 3.6% [0.0%, 12.1%] | 22.6% [3.7%, 39.5%] | 70.2% [29.2%, 83.8%] | 33.3% [7.7%, 62.5%] | 82.9% [37.5%, 92.9%] |
| Solo | 12.0% [8.9%, 16.1%] | 30.0% [13.3%, 51.6%] | 0.0% [0.0%, 0.0%]† | 4.6% [0.0%, 14.7%] | 18.8% [0.0%, 42.9%] | 0.0% [0.0%, 0.0%]† |
| Investment markers (at least one) | 25.6% [19.3%, 32.2%] | 16.7% [3.1%, 34.6%] | 42.6% [23.1%, 59.1%] | 63.1% [43.1%, 72.7%] | 37.5% [11.8%, 66.7%] | 71.4% [58.1%, 77.8%] |
| Own malware | 10.1% [6.7%, 13.5%] | 0.0% [0.0%, 0.0%]† | 23.4% [9.8%, 36.7%] | 44.6% [14.8%, 60.1%] | 6.2% [0.0%, 21.4%] | 57.1% [25.8%, 69.2%] |
| Resides in a treaty country (US extradition treaty) | 62.4% [52.6%, 72.6%] | 100.0% [100.0%, 100.0%]† | 43.8% [22.9%, 67.5%] | 19.7% [8.3%, 48.5%] | 66.7% [36.4%, 92.9%] | 4.3% [0.0%, 14.3%] |
| State link on record | 23.9% [13.8%, 34.1%] | 0.0% [0.0%, 0.0%]† | 14.9% [2.2%, 32.2%] | 38.5% [14.3%, 53.5%] | 31.2% [6.7%, 60.0%] | 40.8% [8.0%, 60.0%] |

Number of individuals for whom the value is known (denominators):

| Denominator | Covert-only | Extortion without encryption only, no covert conduct | Ransomware, no covert conduct | Dual-type (all) | Dual-type: extortion without encryption only on the overt side | Dual-type: ransomware on the overt side |
|:---------------------------------|------------:|------------------:|------------------:|----------------:|------------------:|------------------:|
| Age | 432 | 29 | 45 | 63 | 15 | 48 |
| FSU (language sphere known) | 495 | 30 | 45 | 65 | 16 | 49 |
| At large (custody known) | 343 | 28 | 31 | 47 | 12 | 35 |
| Treaty country (residence known) | 394 | 25 | 32 | 61 | 15 | 46 |

*Post hoc.* Values within each group; no differences between groups are shown. n = 649 individuals. The extortion-only and ransomware subtypes do not overlap and every overt-conduct individual falls in one of them. Age is the median over individuals with an age on record: the stated age, or the age computed from the date of birth, at the first in-scope record. FSU is among individuals with a language-sphere label; at large among those with a custody statement; treaty country among those with a known country of residence; other rows use all individuals in the group. Intervals: percentile intervals of a case-level bootstrap (2,000 resamples, seed 20261204) redrawn within each group, so the covert-only interval can differ slightly from the one in Table 3. † = the interval collapsed to a single value because one group has 0% (or 100%) in every resample; it carries no information about uncertainty. Groups of 16 to 47 individuals yield wide intervals; do not read them as precise.

### 4.5 Both types on record

Both types are on record for 65 individuals, 45.8% [24.6, 63.5] of the 142 individuals with overt conduct and 11.4% [4.7, 20.1] of the 572 with covert conduct (pre-specified measure; Table 5a, Figure 3). The two shares have the same 65 individuals as numerator. We read them as two values and do not compare their sizes.

**Table 5a. Both types on record: the two overlap shares under alternative conditions**

| Condition | n (overt-only / covert-only / dual-type) | Overlap share on the overt side [95% interval] | Overlap share on the covert side [95% interval] |
|:-----------------------------------|------------------:|------------------:|------------------:|
| Main analysis | 77 / 507 / 65 | 45.8% [24.6%, 63.5%] | 11.4% [4.7%, 20.1%] |
| Excluding the largest case | 76 / 504 / 41 | 35.0% [21.8%, 48.8%] | 7.5% [4.2%, 11.7%] |
| Leaving out one case at a time (312 analyses; range) | 649 (312 cases) | 35.0% to 48.1% | 7.5% to 11.8% |
| US DOJ records only | 69 / 495 / 32 | 31.7% [17.3%, 46.9%] | 6.1% [3.0%, 9.7%] |
| In custody only | 51 / 268 / 14 | 21.5% [10.8%, 33.9%] | 5.0% [2.3%, 7.6%] |
| First record in 2020 or earlier | 25 / 294 / 15 | 37.5% [16.7%, 59.3%] | 4.9% [1.8%, 8.9%] |
| First record in 2021 or later | 52 / 213 / 50 | 49.0% [21.3%, 68.5%] | 19.0% [6.3%, 33.5%] |
| Including individuals described only as a group | 88 / 614 / 70 | 44.3% [24.1%, 62.1%] | 10.2% [4.5%, 18.1%] |
| Type from the second model (post hoc) | 58 / 499 / 92 | 61.3% | 15.6% |
| Dual-type if either model says both (post hoc) | 55 / 483 / 111 | 66.9% | 18.7% |
| Dual-type only if both models say both (post hoc) | 79 / 524 / 46 | 36.8% | 8.1% |
| Covert type limited to five subtypes (card, database sale, stealer, access broker, market admin) (post hoc) | 103 / 207 / 39 | 27.5% [8.7%, 42.7%] | 15.9% [4.4%, 29.2%] |

Overlap share on the overt side = dual-type individuals / individuals with overt conduct (overt-only + dual-type); on the covert side = dual-type / individuals with covert conduct (covert-only + dual-type). The numerator is the same, so the two shares are two values, not a comparison. The main-analysis row is the *pre-specified* measure; the conditions are those of Table B1a (rows 2 and 4 to 8), and the rows marked post hoc were defined after the results were seen. 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). No interval is given for the leave-one-case-out range or for the second-model variants (which re-label individuals, not resample them).

![Figure 3](fig/fig3_overlap.png)

**Figure 3.** Overlap between the two types of conduct (individuals with both on record, i.e. dual-type) under the main analysis and seven alternative conditions. Left: among individuals with overt conduct (overt-only plus dual-type; n = 142 in the main analysis), the share who also have covert conduct; right: among individuals with covert conduct (n = 572), the share who also have overt conduct. The two shares have the same numerator and are not compared with each other. Bars are 95% intervals from a case-level bootstrap (2,000 resamples); hollow marks are point estimates for which no interval was computed (the three rows that change how the two language models' type labels are combined). The grey band on the Main row is the range of the share when each case is left out in turn. The Main row is the pre-specified measure. The next three rows (largest case, US DOJ records, custody) are conditions listed in the first rules. The rows from the second model onward and the row marked † (covert conduct limited to card, database sale, stealer, access broker and market administration; 189 cases) are post hoc.

The shares depend on several choices. Case: one case holds 24 of the 65, and without it the shares are 35.0% [21.8, 48.8] and 7.5% [4.2, 11.7]; leaving out each case in turn gives 35.0% to 48.1% and 7.5% to 11.8%. Source: in US DOJ records only they are 31.7% and 6.1%, and among individuals in custody (14 dual-type) 21.5% and 5.0%. Period: for first records in 2020 or earlier they are 37.5% and 4.9%, and from 2021 49.0% and 19.0%. Type assignment (post hoc; no interval, because individuals are re-labelled, not resampled): with types from the second model they are 61.3% and 15.6%, if either model says both 66.9% and 18.7%, and only if both models say both 36.8% and 8.1%. With the covert type limited to five subtypes (post hoc) they are 27.5% [8.7, 42.7] and 15.9% [4.4, 29.2].

Whether the two types come from one record or from several also matters. Of the 65 individuals, 59 have both types described in the same single record and 6 only in separate records (Table 5b). The overlap therefore describes what a record states, and does not show anyone changing from one kind of conduct to the other. It also depends on which records were read: adding the records of the sample of unread announcements (Section 4.8) would turn 2 of the 17 individuals already in the main comparison into dual-type individuals (Table B11c).

By subtype (post hoc; Table 5b), overlap on the covert side is highest for stealer (36.6% [0.0, 64.3]) and banking trojan (34.0% [0.0, 60.5]), and low for card (5.2% [1.1, 11.0]), espionage (6.2% [2.0, 13.6]) and other covert (7.0% [2.3, 12.7]); none of the 40 market administrators has overt conduct (0.0%†, an interval of no width). The overlap gathers in two malware trades, but it depends on one organisation: without the largest case the stealer share is 15.1% (8 of 53) and the banking-trojan share 15.2% (5 of 33), and without the first two cases of Table B6, which belong to one organisation, the stealer share is 2.2% (1 of 46).

**Table 5b. Overlap by subtype**

| Subtype | n (individuals with that conduct) | of whom with the other type on record | Share [95% interval] | Without the largest case: of whom / n (share) | Without the first two cases of Table B6: of whom / n (share) |
|:-----------------------------------|------------------:|------------------:|------------------:|------------------:|------------------:|
| Covert: access_broker | 36 | 3 | 8.3% [0.0%, 18.5%] |  |  |
| Covert: bank_trojan | 47 | 16 | 34.0% [0.0%, 60.5%] | 5 / 33 (15.2%) | 5 / 33 (15.2%) |
| Covert: card | 77 | 4 | 5.2% [1.1%, 11.0%] |  |  |
| Covert: db_sale | 52 | 6 | 11.5% [1.9%, 29.0%] |  |  |
| Covert: espionage | 128 | 8 | 6.2% [2.0%, 13.6%] |  |  |
| Covert: market_admin | 40 | 0 | 0.0% [0.0%, 0.0%]† |  |  |
| Covert: other_covert | 215 | 15 | 7.0% [2.3%, 12.7%] |  |  |
| Covert: skimming | 5 | 0 | 0.0% [0.0%, 0.0%]†‡ |  |  |
| Covert: stealer | 71 | 26 | 36.6% [0.0%, 64.3%] | 8 / 53 (15.1%) | 1 / 46 (2.2%) |
| Overt: extortion without encryption | 47 | 16 | 34.0% [18.4%, 50.0%] |  |  |
| Overt: ransomware | 96 | 49 | 51.0% [19.0%, 72.4%] |  |  |

*Post hoc* (n = 649 individuals; 312 cases). For each subtype: among individuals with that conduct, the share who also have conduct of the other type on record. Individuals can have several covert subtypes, so covert rows overlap; the two overt rows sum to 143 because one individual has both overt subtypes. 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). † = the interval collapsed to a single value because one group has 0% (or 100%) in every resample; it carries no information about uncertainty. ‡ = the interval is from fewer than 2,000 usable resamples (skimming: 1,964). Of the 65 dual-type individuals, 59 have both types described in the same single record and 6 only in separate records. Most common overt × covert combinations among the 65 (ties at the fourth place are all listed): ransomware x stealer (20); ransomware x bank_trojan (10); ransomware x other_covert (7); extortion without encryption x other_covert (4); ransomware x bank_trojan + stealer (4); extortion without encryption x db_sale (4). The last two columns are given for stealer and bank_trojan only: the share of dual-type individuals after removing the largest case, and after removing the first two cases of Table B6, which belong to the same organisation. The point estimates are 36.6% (stealer) and 34.0% (bank_trojan) with all individuals.

### 4.6 Dual-type individuals

Post hoc, dual-type individuals do not form one group: 49 have ransomware on the overt side and are part of R (49 of 96), and 16 have only extortion without encryption on the overt side and are part of X (16 of 46) (Table 4c). The 49 (13 cases) have an FSU share of 83.7%, 82.9% at large and 4.3% in treaty countries; the 16 have an FSU share of 6.2%.

Against the single-type groups (Table 6), dual-type individuals are at large 70.2% of the time, against 13.6% for overt-only and 21.9% for covert-only (+56.7 pt [+17.5, +75.0] and +48.3 pt [+9.6, +65.6]). They live in treaty countries less often (19.7%, against 68.4% and 62.4%). Of the four investment markers only own malware separates them from covert-only individuals (+34.6 pt [+4.9, +50.1]).

**Table 6. Dual-type individuals versus the other two groups (post hoc)**

| Item | Dual-type | Overt-only | Covert-only | Dual-type − overt-only | Dual-type − covert-only |
|:-----------------------------------|------------------:|------------------:|------------------:|------------------:|------------------:|
| Age, median (years) | 34.0 [29.0, 36.0] | 32.5 [28.0, 34.5] | 33.0 [31.0, 34.0] | +1.5 [-3.5, +6.0] | +1.0 [-4.0, +4.0] |
| FSU nationality or residence | 64.6% [22.4%, 85.3%] | 34.7% [17.4%, 52.5%] | 27.3% [18.0%, 37.6%] | +29.9 pt [-15.1, +56.9] | +37.3 pt [-3.9, +59.1] |
| At large | 70.2% [31.2%, 83.7%] | 13.6% [2.0%, 26.3%] | 21.9% [11.8%, 32.4%] | +56.7 pt [+17.5, +75.0]* | +48.3 pt [+9.6, +65.6]* |
| Solo | 4.6% [0.0%, 14.5%] | 11.7% [4.9%, 20.6%] | 12.0% [8.6%, 15.8%] | -7.1 pt [-16.7, +5.1] | -7.4 pt [-13.3, +3.0] |
| Top-3 nationality share | 80.5% [62.5%, 91.8%] | 58.0% [44.9%, 76.2%] | 59.2% [49.1%, 70.0%] | +22.5 pt [-1.0, +39.6] | +21.3 pt [+1.4, +37.6]* |
| Nationality HHI | 0.428 [0.184, 0.665] | 0.163 [0.105, 0.312] | 0.144 [0.109, 0.222] | +0.265 [-0.019, +0.497] | +0.284 [+0.023, +0.508]* |
| Investment markers (at least one) | 63.1% [43.4%, 73.0%] | 32.5% [17.6%, 46.2%] | 25.6% [19.2%, 32.1%] | +30.6 pt [+5.6, +48.7]* | +37.4 pt [+17.0, +49.1]* |
| Resides in a treaty country (US extradition treaty) | 19.7% [8.3%, 50.0%] | 68.4% [51.1%, 85.3%] | 62.4% [52.8%, 71.9%] | -48.7 pt [-69.1, -17.9]* | -42.8 pt [-57.6, -14.3]* |
| State link on record | 38.5% [13.6%, 54.5%] | 9.1% [1.1%, 19.0%] | 23.9% [13.3%, 34.7%] | +29.4 pt [+5.9, +46.4]* | +14.6 pt [-9.7, +33.8] |
| Individuals named in the same record(s), mean (incl. self) | 6.60 [2.94, 8.15] | 2.78 [1.84, 3.80] | 5.08 [3.79, 6.21] | +3.82 [+0.24, +5.50]* | +1.52 [-1.89, +3.31] |
| Investment marker: own malware | 44.6% [15.4%, 59.5%] | 14.3% [4.8%, 23.8%] | 10.1% [7.1%, 13.5%] | +30.3 pt [-1.2, +48.9] | +34.6 pt [+4.9, +50.1]* |
| Investment marker: bought access, tools or vulnerabilities | 3.1% [0.0%, 11.1%] | 1.3% [0.0%, 4.3%] | 6.7% [3.8%, 9.8%] | +1.8 pt [-2.8, +10.3] | -3.6 pt [-8.4, +4.8] |
| Investment marker: exploited a vulnerability | 18.5% [7.7%, 41.4%] | 18.2% [7.3%, 30.0%] | 11.4% [6.4%, 17.3%] | +0.3 pt [-15.9, +25.0] | +7.0 pt [-5.1, +29.8] |
| Investment marker: researched the target | 3.1% [0.0%, 9.5%] | 5.2% [0.0%, 12.2%] | 0.6% [0.0%, 1.7%] | -2.1 pt [-9.9, +5.9] | +2.5 pt [-1.1, +9.1] |

*Post hoc* (n = 65 dual-type, 77 overt-only, 507 covert-only individuals; 312 cases). Differences are in years, percentage points (pt) or index units. 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). Intervals are not corrected for multiple comparisons. The four investment markers are the components of the 'investment markers (at least one)' row; only own malware separates dual-type individuals from covert-only individuals. \* = the 95% interval of the difference excludes 0. 

These differences depend on the sample (Table 6b). Without the largest case (41 dual-type individuals), at large, treaty residence and investment markers still differ from both groups. In DOJ records only (32), and among individuals with two or more records (35), at large and treaty residence include zero against both groups. Investment markers against covert-only is the one difference whose interval excludes zero in all four conditions.

**Table 6b. Dual-type differences under three conditions (post hoc)**

| Item | Condition | n (dual-type / overt-only / covert-only) | Dual-type − overt-only | Dual-type − covert-only |
|:-----------------------------------|:------------------|------------------:|------------------:|------------------:|
| At large | Main analysis | 65 / 77 / 507 | +56.7 pt [+17.5, +75.0]* | +48.3 pt [+9.6, +65.6]* |
| At large | Excluding the largest case | 41 / 76 / 504 | +43.6 pt [+8.8, +70.7]* | +35.3 pt [+1.3, +59.7]* |
| At large | US DOJ records only | 32 / 69 / 495 | +15.7 pt [-8.9, +45.5] | +5.8 pt [-16.1, +31.6] |
| At large | Individuals with 2 or more records | 35 / 46 / 262 | +39.8 pt [-0.6, +65.7] | +33.2 pt [-3.3, +54.1] |
| Investment markers (at least one) | Main analysis | 65 / 77 / 507 | +30.6 pt [+5.6, +48.7]* | +37.4 pt [+17.0, +49.1]* |
| Investment markers (at least one) | Excluding the largest case | 41 / 76 / 504 | +23.2 pt [+1.2, +44.4]* | +30.3 pt [+10.2, +46.1]* |
| Investment markers (at least one) | US DOJ records only | 32 / 69 / 495 | +16.7 pt [-5.0, +38.4] | +23.7 pt [+4.1, +42.5]* |
| Investment markers (at least one) | Individuals with 2 or more records | 35 / 46 / 262 | +16.5 pt [-6.7, +41.7] | +26.8 pt [+7.9, +43.8]* |
| Resides in a treaty country (US extradition treaty) | Main analysis | 65 / 77 / 507 | -48.7 pt [-69.1, -17.9]* | -42.8 pt [-57.6, -14.3]* |
| Resides in a treaty country (US extradition treaty) | Excluding the largest case | 41 / 76 / 504 | -39.9 pt [-64.0, -9.3]* | -33.2 pt [-53.0, -5.9]* |
| Resides in a treaty country (US extradition treaty) | US DOJ records only | 32 / 69 / 495 | -30.6 pt [-62.3, +3.0] | -18.1 pt [-45.5, +12.9] |
| Resides in a treaty country (US extradition treaty) | Individuals with 2 or more records | 35 / 46 / 262 | -34.1 pt [-60.4, +5.7] | -32.3 pt [-50.8, +3.3] |

*Post hoc.* Differences in percentage points (pt). 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). \* = the 95% interval of the difference excludes 0. At large is among individuals with a custody statement; treaty country among individuals with a known country of residence. The records-per-individual condition keeps only individuals named in two or more records (dual-type 35 of 65), to ask whether a single record drives the difference.

The dual-type result also depends on a few records. Of the 24 dual-type individuals in the largest case, the second model assigned dual-type to 13, and the two models agree on whether a name mention states the individual's own conduct or the group's for 70.1% of 87 entries there, against 94.2% of 1,282 overall (Table B7b, c). Of the 65, 36 appear on 12 pages of non-US agencies and sanctions authorities, and 7 of those pages name 4 to 9 dual-type individuals each (Table B7a). Nationality is missing for 9.2% of dual-type individuals, against 35.1% and 42.2% (Table B4a). The markers at large, outside a treaty country, FSU and state link are facets of one fact, being out of reach of US enforcement: 11 of the 65 have all four and 29 have three (Table B7e).

### 4.7 Robustness conditions and scoring

Scored with the thresholds set before tabulation (pre-specified; the solo definition for U2 was specified before tabulation), the author's six predictions come out as three not supported (U1 to U3), two undetermined (U4, U6) and one supported (U5), and we record these verdicts without counting them as findings: in 14 of the 19 alternative conditions at least one verdict differs from the main analysis (Table 7, Tables B1a and B2).

**Table 7. Scoring of the six author predictions**

| ID | Prediction (short form) | Verdict, overt-only vs covert-only, main analysis | Conditions (of 19) with a different verdict | Post hoc: overt conduct (142) vs covert-only, main | …excluding the largest case | …US DOJ records only |
|:------|:------------------|:------------------|------------------:|:------------------|:------------------|:------------------|
| U1 | Overt-type individuals are older than covert-type individuals | not supported | 6 / 19 | undetermined | not supported | not supported |
| U2 | Covert-type individuals work solo; overt-type individuals in organisations | not supported | 6 / 19 | not supported | not supported | not supported |
| U3 | Overt-type individuals are concentrated in particular countries | not supported | 7 / 19 | undetermined | not supported | not supported |
| U4 | Overt-type individuals invest more (investment markers) | undetermined | 5 / 19 | supported | supported | undetermined |
| U5 | Covert-type individuals avoid risk (read as: at large, outside treaty countries) | supported | 8 / 19 | not supported | not supported | supported |
| U6 | Covert-type individuals stay covert even when able to extort (overlap share on the covert side < 10%) | undetermined | 8 / 19 | n/a (same quantity as the covert-side overlap share) | n/a | n/a |

Column 3 is the scoring of the *pre-specified* comparison (n = 77 / 507 / 65); the solo definition used for U2 is *specified before tabulation*. The 19 conditions are those of Table B1a; at least one verdict differs from the main analysis in 14 of them (per-prediction counts in column 4; full grid in Table B2). Columns 5 to 7 apply the same scoring thresholds to the *post hoc* comparison of all individuals with overt conduct against covert-only individuals (Table 3). Scoring thresholds (3 years of median age, 10 points of solo share, 5 points for U3 and U4) were set when the predictions were recorded. 'Undetermined' means neither the supported nor the not-supported condition was met. U1 to U6 come from the author's one-sentence statement into six predictions; U6 was not stated by the author as a prediction.

U1 to U6 come from the author's one statement of expectations and one account of what prompted the study; U6 was not stated by the author as a prediction. U3 is scored not supported on a top-3 nationality difference of −1.2 pt [−17.3, +19.5], and U5 is scored supported although the at-large interval of −8.3 pt [−24.6, +7.7] includes zero (Table B13). U6 is scored undetermined because the covert-side overlap share (11.4%) is above the 10% threshold for support and below the 20% threshold for non-support; across the conditions of Table B1a that share ranges from 4.9% to 19.0%. Applied to all 142 individuals with overt conduct against covert-only individuals (post hoc), the same thresholds make U4 supported in the main analysis and without the largest case, and U5 not supported in both (Table 7, columns 5 and 6).

The author's hypothesis sentence names ransomware, and the condition that limits the overt type to ransomware is closest to its wording. Scored there, five of the six verdicts differ from the main analysis: U1 and U3 become undetermined, U2 and U6 supported and U5 not supported, while U4 stays undetermined (Table B2). The U2 verdict follows from the solo definition, because R is never solo (Table B9b). The FSU difference in that condition is +26.7 pt [+0.8, +49.9]; it is one of the 7 intervals that exclude zero among the 131 intervals of Table B1b for the seven scored items (19 conditions times 7 items, less 2 cells fixed by construction).

The other 6 are in conditions that change who is in the groups: treaty residence among individuals in custody, at large in the early period (a 0% cell), solo for ransomware only (a 0% cell), at large without individuals whose victims are individuals, and FSU and investment markers with skimming-only individuals added. We do not read them one by one as findings. The post hoc analyses print 1,356 bootstrap intervals, none corrected for multiple comparisons.

### 4.8 Coding reliability

For the 649 individuals of the main comparison, the first and second models give the same type for 81.2% (Cohen's κ 0.567), and agreement is lowest for individuals the first model coded overt-only (61.0%), against 70.8% for dual-type and 85.6% for covert-only (Table 8a; post hoc, because the statistics describe the coding and not a hypothesis). The agreement measures specified before tabulation are in Table B3: 87.9% for scope over 1,891 records (κ 0.756) and 89.8% for the type of 2,299 matched name mentions (κ 0.693); the second model alone named 585 mentions. The second model called 22 of the 77 first-model overt-only individuals dual-type, and for the 507 covert-only individuals it called 24 dual-type and did not report 44.

**Table 8. Coding reliability**

**(a) The 649 individuals of the main analysis: first model (rows) by second model (columns)**

|  | Second: overt-only | Second: covert-only | Second: dual-type | Second: no conduct | Second: not found | Total | Agreement, all | Agreement, found by second model |
|:-------------------------|------------------:|------------------:|------------------:|------------------:|------------------:|------:|---------------:|------------------:|
| First model: overt-only | 47 | 0 | 22 | 2 | 6 | 77 | 61.0% | 66.2% |
| First model: covert-only | 1 | 434 | 24 | 4 | 44 | 507 | 85.6% | 93.7% |
| First model: dual-type | 2 | 17 | 46 | 0 | 0 | 65 | 70.8% | 70.8% |
| **Total** | 50 | 451 | 92 | 6 | 50 | 649 | 81.2% | 88.0% |

**(b) One row per indicator**

| Indicator | Unit and n | Agreement | κ | Note |
|:-----------------------------------|:------------------|------------------:|------------------:|:------------------|
| Scope judgment (is the record in scope?) | 1,891 records | 87.9% | 0.756 | First vs second model, all records. |
| Type of each name mention (overt / covert / dual-type / none) | 2,299 name mentions matched | 89.8% | 0.693 | Type and subtype: agreement 62.9%, κ 0.575. |
| Type of the 649 individuals, first vs second model | 649 individuals | 81.2% (all); 88.0% (found by the second model, n = 599) | 0.567 / 0.693 | By first-model type, all: overt-only 61.0%, covert-only 85.6%, dual-type 70.8%. (κ over the 599 individuals found by the second model is 0.6929; over the matched name mentions of the row above it is 0.6927: nearly equal, but computed on different units.) |
| Type agreement within overt-side batches (US DOJ records) | 410 name mentions | 86.6% | 0.790 |  |
| Type agreement within state-link batches (US DOJ records) | 169 name mentions | 95.9% | -0.009 | κ is unstable when one type dominates. |
| Type agreement within covert-side batches (US DOJ records) | 1,510 name mentions | 94.1% | 0.337 | κ is unstable when one type dominates. |
| Extortion type (X or R) of the 142 individuals with overt conduct, first vs second model | 142 individuals | 73.9% | 0.494 | Among the 117 individuals whom both models read as X or R: 89.7%, κ 0.758. Cross table in Table B18(f). |
| Agreement by position within a batch (five groups by position; US DOJ records only) | type: 369 to 468 name mentions per group; scope: 335 to 357 records per group | type 91.0% to 95.3%; scope 83.6% to 90.1% | type 0.680 to 0.826; scope 0.667 to 0.801 | Range over the five groups. Details in Table B18(h). |
| Re-reading of mixed batches: in-scope judgment | 176 records | 96.6% | n/a | All 176 were 'in scope' by selection, so κ is undefined; 6 records changed. |
| Re-reading of mixed batches: type | 469 name mentions | 99.6% | 0.982 | Same model, second reading. |
| Re-reading of mixed batches: evidence level (individual vs group) | 469 name mentions | 95.7% | 0.848 |  |
| Re-reading: attribute 'researched target' | 469 name mentions | 98.1% | 0.391 | lowest four and highest two κ among the 8 attributes with a κ |
| Re-reading: attribute 'bought' | 469 name mentions | 97.2% | 0.720 |  |
| Re-reading: attribute 'accomplices stated' | 469 name mentions | 98.5% | 0.855 |  |
| Re-reading: attribute 'exploited vulnerability' | 469 name mentions | 98.1% | 0.900 |  |
| Re-reading: attribute 'custody (at large / in custody / not stated)' | 469 name mentions | 98.7% | 0.979 |  |
| Re-reading: attribute 'state link' | 469 name mentions | 99.8% | 0.995 |  |
| Regular-expression extraction vs first model: age | 990 matched name mentions where the first model has a value | 99.8% | n/a | 988 agree; the extraction found 1,978 mentions, of which 937 had no matching individual in the first model's output. |
| Regular-expression extraction vs first model: nationality | 267 matched name mentions where the first model has a value | 84.6% | n/a | 226 agree; the extraction found 744 mentions, of which 463 had no matching individual in the first model's output. |
| Attributes re-judged by the second model: age, nationality, residence (value and presence) | 1605 mentions (re-judged records only; 773 to 1605 compared) | 84.2% to 99.9% | 0.683 to 0.911 (presence) | Lowest κ: residence (presence), κ 0.683. Details in Table B14. |
| Attributes re-judged by the second model: custody and six yes/no attributes | 1605 mentions | 81.9% to 97.5% | 0.277 to 0.842 | Lowest κ: researched the target, κ 0.277. Details in Table B14. |
| Unread announcements: sample of 300, first model | 300 records | n/a | n/a | 14 of 300 in scope (4.7% [2.8%, 7.7%]); estimated 410 [246, 675] in scope among the 8,784 unread. Recall of the read set 70.3% (range 59.0% to 79.8%). |
| Unread announcements: first vs second model | 300 records | 96.0% | 0.617 | In-scope judgment (yes / no / unclear) on the sample of unread announcements. |

*Post hoc* (agreement statistics describe the coding, not a hypothesis). (a) 'Not found' = the second model did not report the same individual; 'no conduct' = it reported the individual with no in-scope conduct. Agreement is the share of the first model's individuals on the diagonal; 'found' excludes individuals the second model did not report. (b) The first two rows are over all records or all matched name mentions, the others restrict as stated; the first two rows (scope agreement and name-mention agreement) are the same measures as in Table B3 (specified before tabulation); the extortion-type and position-in-batch rows are post hoc. Intervals are not shown for agreement statistics, except Wilson 95% intervals for the sample proportions of the unread announcements.

The split between X and R rests on one field of the first model. For the 142 individuals with overt conduct, the two models give the same kind of extortion for 73.9% (κ 0.494), and for 89.7% of the 117 whom both read as X or R (κ 0.758); all 12 disagreements are individuals the first model read as X and the second as R (Table B18f). Agreement by position of a record within its batch ranges from 91.0% to 95.3% for type and from 83.6% to 90.1% for scope (Table B18h).

The first model read batches grouped by word rule; to see whether this shaped its codes, it re-read 176 records in shuffled batches (post hoc; Table B11a). It gave the same type for 469 name mentions in 99.6% (κ 0.982); the 2 differing mentions changed to dual-type. In-scope status agreed for 96.6% of records, and the evidence level (individual or group) for 95.7% (κ 0.848). Attributes agreed for 94.2% to 100%, with the lowest κ for researched target (0.391). This is the same model reading twice: it measures reproducibility, not correctness. A regular-expression extraction from the text agrees with the first model for 99.8% of age values (988 of 990 matched mentions) and 84.6% of nationalities (226 of 267). The second model also judged ten attributes of every named individual again, one record per call, in the 700 records that name an individual of the main comparison (post hoc; Table B14). Over 1,605 name mentions the two models agree on 99.9% of ages, 97.4% of nationalities and 99.4% of countries of residence where both give a value; they agree on whether a residence is given for 84.2% (κ 0.683). Custody in three classes agrees for 86.9% (κ 0.789), and in 165 mentions the first model finds no custody statement where the second reads at large. State link agrees for 94.5% (κ 0.778) and own malware for 87.6% (κ 0.528); the second model marks own malware for 19.5% of mentions and the first for 11.1%. By group, custody agreement is lowest for E (66.5%, κ 0.477) and R (80.7%, κ 0.715), and own-malware agreement is lowest for M (69.6%, κ 0.430). Rebuilding all 649 individuals from the second model's attributes leaves the main contrasts of Section 4.4 in place: R minus X is +62.6 pt in FSU [+33.2, +80.0] and −60.1 pt in treaty residence [−80.7, −25.2], E minus O is +69.9 pt at large [+51.7, +81.1], and M minus O is +35.1 pt in FSU [+13.0, +54.1] and +50.2 pt in own malware [+36.9, +66.8]. Six intervals change between excluding and including zero (Table B14c, g), leaving aside a solo difference that involves R. R minus X in investment markers includes zero under the second model's attributes (+23.3 pt [−1.8, +44.3], against +33.4 pt [+11.7, +49.1]). M minus O in treaty residence includes zero (−16.9 pt [−39.4, +3.3]), and so does X minus covert-only in own malware (−6.3 pt [−17.8, +7.8]). E minus O in investment markers includes zero (+13.0 pt [−5.7, +29.5], against +20.4 pt [+1.7, +43.6]). X minus covert-only in being at large excludes zero (−20.4 pt [−33.2, −5.3], against −9.4 pt [−21.9, +5.3]). R minus M in own malware excludes zero in the other direction (−21.4 pt [−48.3, −0.7], against +1.4 pt [−25.8, +21.8]), so M then has own malware more often than R. The state-link share of R falls from 28.1% to 8.3%, and R minus M in state link is +8.3 pt [+1.6, +20.0] against +21.4 pt [+6.4, +33.2].

We read a random sample of 300 of the 8,784 announcements the word rules had not selected (post hoc; Table B11b). The first model found 14 in scope (4.7% [2.8, 7.7]), which gives an estimated recall of the read set of 70.3% (59.0% to 79.8%); this counts records, not individuals. The 14 records name 30 individuals, of whom 10 are new (all covert-only) and 20 are already in the table; 17 of the 20 are in the main comparison. The second model judged 16 of the 300 in scope and agreed with the first model for 96.0% of the records (κ 0.617). Ten records were in scope for both models and 20 for at least one, which would scale to 293 [160, 529] and 586 [383, 885] of the 8,784; the recall estimate above uses the first model's judgment on both sides.

The rank correlation between countries of individuals and the World Cybercrime Index is 0.263 [0.044, 0.438] for overt-only individuals (50 countries) and 0.366 [0.218, 0.460] for covert-only individuals (69 countries) (post hoc; Table B10).

## 5. Discussion

The pre-specified test did not show the two single-type groups to differ. What it supports on its own is narrow. In the main analysis, an overt-only group older by three years or more and a covert-only group more often solo by ten points or more lay outside the intervals, and in six of the nineteen alternative conditions each of them lay inside. The test also compared overt-only individuals alone, so it says little about the individuals with overt conduct taken as a whole (Section 4.2).

The post hoc analyses suggest that the type of conduct is not a line along which the individuals in these records differ much. The line accounts for 0.0% to 4.6% of the variation in each of eight attributes, and the five subgroups differ on both sides of it. FSU nationality or residence runs from 6.5% to 69.1% on the overt side and from 19.9% to 54.8% among covert-only individuals. We do not set a contrast between two subgroups against the difference between the types, because the second averages over subgroups. The small share is not the same thing for every attribute. For own malware and investment markers, a line drawn at random around as many individuals reaches the share of the type line in fewer than 1 in 100 draws, in keeping with the two intervals of Table 3 that exclude zero; the own-malware difference depends on the largest case. For origin, custody and residence, a random line reaches it in 10% to 18% of draws (Table B19). On the overt side, the contrast in origin between the two kinds of extortion is rarely matched when the same individuals are split at random by case, which is a description and not a test (Section 4.4, Table B19). On the covert side, the contrast in origin between the stealer and banking-trojan group and the covert-only individuals with neither that conduct nor espionage is carried by the banking-trojan individuals, and we had many ways to pool subtypes, so we read it more cautiously.

Two lines account for more than the type does. Among the 449 individuals with a custody statement, a recorded state link accounts for 34.9% of the variation in being at large [13.2, 54.6] and the source of the record for 32.3% [11.3, 51.8]. Among the 512 with a known residence, they account for 29.6% and 27.0% of the variation in treaty residence (Table 3b). The intervals are wide and the two lines overlap, so the shares cannot be added. The at-large shares also fall to 6.9% and 11.9% if every unstated custody status is counted as custody. Both are tied to how we formed the groups and to how individuals come to be named. Among covert-only individuals the espionage group is close to the set of individuals with a state link (111 of 121), and its at-large share of 81.6% comes from the 49 of its 120 individuals whose custody is stated; all 40 at large are indicted defendants. We read that share as a property of indictments announced against state-linked defendants abroad, and not as a trait of people who steal for a state. The own-malware marker is likewise part of what makes the ransomware group and the stealer and banking-trojan group: every individual in either group who carries it has a developer role. For these two groups a difference in FSU origin was not shown (+14.4 points [−14.6, 37.6]). The interval is wide, each group is itself mixed (Table B21), and the two models disagree on which of the two carries own malware more often. Across all 142 individuals with overt conduct, own malware is on record more often than among covert-only individuals in the main analysis (+18.1 points [2.0, 31.6]), a difference that depends on the largest case (Table 3). We chose the subgroups and the lines after seeing the results, and Table B15 gives all eleven subtypes so that a reader can group them differently.

These contrasts also describe how individuals come to be named, and we cannot separate that from who offends. All 46 individuals whose only overt conduct is extortion without encryption have a Department of Justice record, and 45 have no other. Of the 36 ransomware individuals at large, 35 appear in sanctions or in records from outside the United States. The 535 individuals whose records come from the Department of Justice alone differ from the other 114 in being at large by −73.7 points [−84.1, −54.6], a larger gap than the one between the two kinds of extortion (Table B20). Custody is stated for 40.8% of the espionage group and for 68.8% to 87.0% of the other four groups. Among individuals in custody, the ransomware group still differs from covert-only individuals in FSU origin, and no longer in treaty residence or own malware. FSU origin and residence outside treaty countries are close to one fact in these records, so origin and being out of reach cannot be told apart. We therefore read the subgroup contrasts as a description of the individuals whom public records name. Whether offenders who are never named divide in the same way, the records cannot say (Sections 4.4 and 4.6).

The author's hypothesis sentence named ransomware, and the codebook defined the overt type more widely. Read as worded, the hypothesis finds partial support that rests on few cases. Individuals with ransomware on record differ from covert-only individuals in FSU origin and in own malware, in the direction the author expected for the confronting side. The origin difference reaches zero without the five largest ransomware cases, when cases that share a group name are resampled together, and among first records in 2020 or earlier. The group is not shown to be older at the time of the record, although a post hoc estimate of age at the start of the conduct puts it four years older. The expectation that those who steal quietly are young and solo failed for covert-only individuals. In the main analysis the group that fits the age part extorts without encryption. It is younger than covert-only individuals there, but not under the five conditions that change who is in the group, and its youth is carried by 15 individuals who live outside the United States. Its solo share is higher than that of covert-only individuals, with an interval whose lower end is near zero (+14.1 points [1.0, 29.1]), and it is not shown to differ from that of the covert-only individuals with neither espionage nor stealer or banking-trojan conduct (Sections 4.4 and 4.7).

The observation behind the study was an intruder who could have extorted and did not. Among named individuals with covert conduct, 11.4% also have extortion on record, and across the conditions of Table 5a the share runs from 4.9% to 19.0%. It is higher for stealer and banking-trojan conduct, but those two shares rest on two cases of one organisation, and without them the stealer share is 1 in 46. A sample of announcements we had not read turned two individuals already in the data into dual-type individuals, so the shares also depend on which records were read. How often intruders with the access to extort chose not to is incident-level evidence, and it is outside this study (Sections 4.5 and 4.8).

On the method, fixing rules, script and predictions before tabulation kept the pre-specified comparison from being reshaped by its result. It also lets this report say which findings are post hoc, and the main ones are. Language-model coding made 1,891 records tractable overnight, at a measured cost. The two models agreed on type for 81.2% of the individuals in the main comparison and for 61.0% of the overt-only individuals, and on the kind of extortion for 73.9% of the 142 individuals with overt conduct. The first model reproduced 99.6% of its type codes when it read 176 records again in mixed batches, which shows reproducibility and not correctness. A second judgement of the attributes by the second model agreed for 86.9% of custody statuses and 87.6% of own-malware flags. It left the main subgroup contrasts in place, changed whether six intervals include zero, and reversed one comparison: under its attributes the stealer and banking-trojan group has own malware more often than the ransomware group. Own malware is the attribute the two models read least alike (κ 0.528), so we read no ordering of groups on it. A sample of announcements we did not read suggests that we read about seven in ten of the in-scope records in the retrieved set, and half of the in-scope records it found concern individuals already in the data (Section 4.8). The scored predictions did poorly by the fixed thresholds, and changing the conditions changes at least one verdict in most of the checks (Table 7). We keep the scores as a record.

## 6. Limitations

**The sample is individuals who were named.** Sanctions and wanted notices select foreign individuals out of reach, and an individual on a wanted notice is at large when the record appears. The contrasts in origin, residence and being at large therefore partly describe who gets named, and would probably be smaller without it.

**Records state only the conduct that was charged or designated.** A record with no extortion does not show that the individual did not extort, so conduct that the records leave out makes the overlap shares too low. Errors in reading the type and in merging names can push them either way: both models read both types for 46 of the 65 dual-type individuals. For individuals never named, we cannot say which way they would move.

**Announcements were retrieved by title search and chosen by word rules.** That all 43 releases with a matching title in one index were in our set is not recall: of 83 releases in that index, 43 (52%) were in the first-round set and 50 (60%) in the final set. We did not read the 8,784 releases that the word rules left out. In a random sample of 300 of them, 14 records were in scope and name 30 individuals: 10 were new, all with covert conduct only, and 20 were already in our table (Table B11). Adding the sample's records changes 2 of the 17 already in the main comparison to dual-type, so the dual-type count and the count with both types in one record depend on which records were read. The recall of about seven in ten counts records and not individuals, and we give no extrapolated number of individuals. Missed covert announcements raise the overlap share on the covert side, and missed covert acts of individuals with overt conduct lower it on the overt side.

**The groups are small, and both ways of splitting them were chosen after the results.** The split of the overt side into R and X is post hoc. So is the split of the covert-only group into espionage, stealer or banking-trojan, and the rest: which subtypes to pool was chosen after the results, and the pooled groups are themselves mixed. Table B15 gives all eleven subtypes for other groupings. The groups are small, and the 1,356 post hoc intervals are not corrected. Of the 96 individuals in R, 83 have a group name, which the codebook does not count as solo. Of the other 13, 6 have co-defendants on record and 7 are excluded only through statements that imply co-offenders; without such statements, 7.3% of R are solo. We do not count the solo differences of R as findings.

**The kind of extortion rests on one field of the first model.** The two models agree on it for 73.9% of the 142 individuals (κ 0.494) and for 89.7% of the 117 both read as overt (κ 0.758); all 12 disagreements run from X to R. The differences in origin and residence remain when the kind of extortion is taken only where both models agree, and the age difference then reaches zero (Table 4b).

**The contrast depends on a few cases and pages.** Five cases hold 50 of the 96 individuals in R. Without them the FSU difference between R and the covert-only group is +20.8 points [−0.3, +42.3], and the difference from X is what remains. One case, which joins Trickbot and Conti, holds 24 of the dual-type individuals, and a few pages hold their entries from outside the United States.

**Several measures are one fact.** For 357 of the 370 individuals in the English-speaking world or the former Soviet Union, the language sphere alone decides treaty status. The own-malware marker goes with the developer role, which the ransomware subtype and the stealer and banking-trojan group include, so it is built into those groups. The codebook defines espionage as taking information for a state or a third party, and 111 of the 120 covert-only individuals with espionage conduct have a state link, so their state link, custody and residence are one fact. Custody is stated for only 49 of the 120, and filling the missing statuses in opposite ways moves their at-large difference from the covert-only individuals with neither espionage nor stealer or banking-trojan conduct between +0.1 and +84.5 points (Table B20). Age is the age at the first record, and for 43 of the 93 individuals in R with an age it comes from a birth date.

**Missing values are not missing at random.** Nationality is missing for 35.1% of overt-only and 42.2% of covert-only individuals. Filling missing custody status as at large for both groups, or as in custody for both, leaves the sign of the custody difference unchanged (−13.4 and −4.4 points). Filling the two groups in opposite ways gives +19.0 and −36.8, so the sign is not settled.

**Two language models coded the records, and no human was a second coder.** The two models agreed on type for 81.2% of the 649 individuals (κ 0.567), and for 61.0% of overt-only individuals. The first model assigned the attributes. The second model judged the attributes again: custody agreed for 86.9% of mentions (κ 0.789; 66.5% in the espionage group) and own malware for 87.6% (κ 0.528), so the at-large and own-malware shares carry more coding error than age or origin. A pattern match agrees with its ages in 99.8% of cases and nationalities in 84.6%. A re-reading of 176 records in mixed batches reproduced 99.6% of its type codes, which shows reproducibility and not correctness.

**The period is mixed.** Of the 96 individuals in R, 78 first appear in 2021 or later. Among those first recorded in 2020 or earlier (18 in R), the interval for the origin difference between R and X includes zero.

**Cases and name merging can be wrong.** Re-merging cases by group name changes interval widths by a factor of 0.99 to 1.24. For 6 dual-type individuals the types come from separate records, and for 1 only a spelling merge joins them.

**Some things were seen before the rules were fixed, and some were decided after coding.** We saw provisional counts before we fixed the rules (Section 3.6). The first rules and predictions were fixed 3 hours 18 minutes before the single tabulation run, the last amendment one minute before it, and no outside registry holds the times.

**We read announcements and not the indictments.** Details that appear only in an indictment are not in the data, so investment markers and solo offending are probably undercounted. Many individuals have not been convicted.

## 7. Data and code availability

The release is at <https://github.com/otoinobuo/ransomware-vs-covert-intruders>. It contains the following.

- The aggregate outputs of the tabulation and of the post hoc analyses, and the tables and figures of this report.
- The codebook with its 40 dated amendments, which hold the rules and the changes made to them (Appendix A), in the Japanese original and in an English translation made after the analysis.
- The predictions with the scoring thresholds, in an English translation made after the analysis. The Japanese original is not in the release, and the list of commits gives the SHA-256 of the original.
- The instructions given to the two language models, in the versions used for the coding and for the post hoc readings. Those for the first model are in Japanese and come with an English translation.
- The scripts, in two separate directories. The first holds the scripts fixed before tabulation: the builder of the reading batches, the name merging and the tabulation. The second holds the post hoc scripts of Section 3.9, which cover the further tabulations, the re-reading in mixed batches, the sample of unread releases and the second judgement of attributes.
- A table of the records read, with each record's identifier, date, source and URL as a link to the public record, and the two models' judgements of whether the record describes in-scope conduct. The table has no personal names, although a few agency URLs contain one in their address.
- A list of the commits that fixed the rules, the script and the predictions, with the time of each commit and the hash of each file fixed at that commit.

The times of the commits belong to the author's private repository, and we do not publish its history. The list of commits and file hashes lets a reader check that a published file is identical to the file fixed at a given commit; the predictions, published in translation, cannot be checked this way. The list does not let a reader confirm the time of the commit independently, because no outside registry holds the rules.

We do not publish the table of individuals, the models' output for each individual, or the working sheets, because they contain personal names. Anyone who wants to repeat the coding can obtain the records from the listed URLs and apply the instructions.

## References

[bada2021] Bada, M. and Nurse, J. R. 2021. Profiling the Cybercriminal: A Systematic Review of Research. 2021 International Conference on Cyber Situational Awareness, Data Analytics and Assessment (CyberSA), 1-8. https://doi.org/10.1109/cybersa52016.2021.9478246

[bekkers2026] Bekkers, L. and Leukfeldt, R. 2026. From the street to the internet? Exploring hybrid offending among financially motivated cybercriminals. Trends in Organized Crime. https://doi.org/10.1007/s12117-025-09585-1

[brantly2026] Brantly, A. and Mason, R. 2026. The State in Ransomware: Evidence of Concentration and Targeting Patterns among Russian-Affiliated Groups. Applied Cybersecurity & Internet Governance. https://doi.org/10.60097/acig/219041

[brier1950] BRIER, G. W. 1950. Verification of forecasts expressed in terms of probability. Monthly Weather Review, 78(1), 1-3. https://doi.org/10.1175/1520-0493(1950)078<0001:vofeit>2.0.co;2

[bruce2024] Bruce, M., Lusthaus, J., Kashyap, R., Phair, N., and Varese, F. 2024. Mapping the global geography of cybercrime with the World Cybercrime Index. PLOS ONE, 19(4), e0297312. https://doi.org/10.1371/journal.pone.0297312

[cable2024] Cable, J., Gray, I. W., and McCoy, D. 2024. Showing the Receipts: Understanding the Modern Ransomware Ecosystem. 2024 APWG Symposium on Electronic Crime Research (eCrime), 149-161. https://doi.org/10.1109/ecrime66200.2024.00017

[cameron2008] Cameron, A.C., Gelbach, J.B., and Miller, D.L. 2008. Bootstrap-Based Improvements for Inference with Clustered Errors. Review of Economics and Statistics, 90(3), 414-427. https://doi.org/10.1162/rest.90.3.414

[clemmow2026] Clemmow, C., Schumann, S., Rubini, S., Martinsone, A., and Rottweiler, B. 2026. Configurations and Temporal Patterns of Motivational Drivers and Factors Associated with Participation in The Com. CrimRxiv. https://doi.org/10.21428/cb6ab371.7f864f6b

[cohen1960] Cohen, J. 1960. A Coefficient of Agreement for Nominal Scales. Educational and Psychological Measurement, 20(1), 37-46. https://doi.org/10.1177/001316446002000104

[efron1979] Efron, B. 1979. Bootstrap Methods: Another Look at the Jackknife. The Annals of Statistics, 7(1), 1-26. https://doi.org/10.1214/aos/1176344552

[farrington1988] FARRINGTON, D. P., SNYDER, H. N., and FINNEGAN, T. A. 1988. Specialization in juvenile court careers. Criminology, 26(3), 461-488. https://doi.org/10.1111/j.1745-9125.1988.tb00851.x

[gilardi2023] Gilardi, F., Alizadeh, M., and Kubli, M. 2023. ChatGPT outperforms crowd workers for text-annotation tasks. Proceedings of the National Academy of Sciences, 120(30), e2305016120. https://doi.org/10.1073/pnas.2305016120

[gray2022] Gray, I. W., Cable, J., Brown, B., Cuiujuclu, V., and McCoy, D. 2022. Money Over Morals: A Business Analysis of Conti Ransomware. 2022 APWG Symposium on Electronic Crime Research (eCrime), 1-12. https://doi.org/10.1109/ecrime57793.2022.10142119

[gray2025] Gray, I., Manatova, D., Oosthoek, K., and McCoy, D. 2025. From Lamborghinis to Ladas: Empirical Analysis of LockBit’s Business Operations. 2025 APWG Symposium on Electronic Crime Research (eCrime), 1-18. https://doi.org/10.1109/ecrime66972.2025.11327913

[hadzhidimova2019] Hadzhidimova, L. I. and Payne, B. K. 2019. The profile of the international cyber offender in the U.S. International Journal of Cybersecurity Intelligence & Cybercrime, 2(1), 40-55. https://doi.org/10.52306/2578-3289.1012

[harbinson2019] Harbinson, E. and Selzer, N. 2019. The risk and needs of cyber-dependent offenders sentenced in the United States. Journal of Crime and Justice, 42(5), 582-598. https://doi.org/10.1080/0735648x.2019.1692422

[helpnet2026] Help Net Security. 2026. The people behind cyber extortion are often in their forties. Help Net Security. https://www.helpnetsecurity.com/2026/03/10/cyber-extortion-cybercrime-age-profile/ (accessed 2026-12-04)

[holt2016] Holt, T. J., Smirnova, O., and Chua, Y. T. 2016. Exploring and Estimating the Revenues and Profits of Participants in Stolen Data Markets. Deviant Behavior, 37(4), 353-367. https://doi.org/10.1080/01639625.2015.1026766

[hutchings2015] Hutchings, A. and Holt, T. J. 2015. A Crime Script Analysis of the Online Stolen Data Market: Table 1. British Journal of Criminology, 55(3), 596-614. https://doi.org/10.1093/bjc/azu106

[hutchings2019] Hutchings, A. and Collier, B. 2019. Inside out: Characterising Cybercrimes Committed Inside and Outside the Workplace. 2019 IEEE European Symposium on Security and Privacy Workshops (EuroS&PW), 481-490. https://doi.org/10.1109/eurospw.2019.00060

[kshetri2013] Kshetri, N. 2013. Cybercrimes in the Former Soviet Union and Central and Eastern Europe: current status and key drivers. Crime, Law and Social Change, 60(1), 39-65. https://doi.org/10.1007/s10611-013-9431-4

[leukfeldt2017a] Leukfeldt, E. R., Kleemans, E. R., and Stol, W. P. 2017. A typology of cybercriminal networks: from low-tech all-rounders to high-tech specialists. Crime, Law and Social Change, 67(1), 21-37. https://doi.org/10.1007/s10611-016-9662-2

[leukfeldt2022] Leukfeldt, E. R. and Holt, T. J. 2022. Cybercrime on the menu? Examining cafeteria-style offending among financially motivated cybercriminals. Computers in Human Behavior, 126, 106979. https://doi.org/10.1016/j.chb.2021.106979

[lusthaus2023] Lusthaus, J., van Oss, J., and Amann, P. 2023. The Gozi group: A criminal firm in cyberspace? European Journal of Criminology, 20(5), 1701-1718. https://doi.org/10.1177/14773708221077615

[lusthaus2024] Lusthaus, J., Kleemans, E., Leukfeldt, R., Levi, M., and Holt, T. 2024. Cybercriminal networks in the UK and Beyond: Network structure, criminal cooperation and external interactions. Trends in Organized Crime, 27(3), 364-387. https://doi.org/10.1007/s12117-022-09476-9

[maimon2019] Maimon, D. and Louderback, E. R. 2019. Cyber-Dependent Crimes: An Interdisciplinary Review. Annual Review of Criminology, 2(1), 191-216. https://doi.org/10.1146/annurev-criminol-032317-092057

[marjanov2025] Marjanov, T. and Hutchings, A. 2025. SoK: Digging into the Digital Underworld of Stolen Data Markets. 2025 IEEE Symposium on Security and Privacy (SP), 1-18. https://doi.org/10.1109/sp61157.2025.00037

[marjanov2026] Marjanov, T., Tsuchiya, T., Ioannidis, K., Hughes, J., Christin, N., and Hutchings, A. 2026. Stayin’ Alive: How Global Stolen Data Markets Thrive on Telegram. Apollo (University of Cambridge). https://doi.org/10.17863/cam.124824

[martin2023] Martin, J. and Whelan, C. 2023. Ransomware through the lens of state crime: Conceptualizing ransomware groups as cyber proxies, pirates, and privateers. State Crime Journal, 12(1). https://doi.org/10.13169/statecrime.12.1.0004

[martin2025] Martin, J., Whelan, C., and Bright, D. 2025. Ransomware HR: Human Resources Practices and Organizational Support in the Conti Ransomware Group. Deviant Behavior, 46(9), 1088-1103. https://doi.org/10.1080/01639625.2024.2419905

[matthijsse2023] Matthijsse, S. R., van ‘t Hoff-de Goede, M. S., and Leukfeldt, E. R. 2023. Your files have been encrypted: a crime script analysis of ransomware attacks. Trends in Organized Crime. https://doi.org/10.1007/s12117-023-09496-z

[matthijsse2026] Matthijsse, S. R., van ’t Hoff-de Goede, M. S., and Leukfeldt, E. R. 2026. Exploring Victim-Offender Interactions During a Ransomware Attack Using LockBit Chat Negotiations. Deviant Behavior, 1-26. https://doi.org/10.1080/01639625.2026.2709788

[mcintosh2025] McIntosh, T., Susnjak, T., Liu, T., Xu, D., Watters, P., Liu, D., Hao, Y., Ng, A., and Halgamuge, M. 2025. Ransomware Reloaded: Re-examining Its Trend, Research and Mitigation in the Era of Data Exfiltration. ACM Computing Surveys, 57(1), 1-40. https://doi.org/10.1145/3691340

[meurs2024a] Meurs, T., Hoheisel, R., Junger, M., Abhishta, A., and McCoy, D. 2024. What to Do Against Ransomware? Evaluating Law Enforcement Interventions. 2024 APWG Symposium on Electronic Crime Research (eCrime), 76-93. https://doi.org/10.1109/ecrime66200.2024.00012

[meurs2024b] Meurs, T., Cartwright, E., Cartwright, A., Junger, M., and Abhishta, A. 2024. Deception in double extortion ransomware attacks: An analysis of profitability and credibility. Computers & Security, 138, 103670. https://doi.org/10.1016/j.cose.2023.103670

[nershi2025] Nershi, K. 2025. Informal allies: State–cybercriminal alignment in the ransomware ecosystem. Journal of Cybersecurity, 11(1), tyaf037. https://doi.org/10.1093/cybsec/tyaf037

[nurmi2023] Nurmi, J., Niemelä, M., and Brumley, B. B. 2023. Malware Finances and Operations: a Data-Driven Study of the Value Chain for Infections and Compromised Access. Proceedings of the 18th International Conference on Availability, Reliability and Security, 1-12. https://doi.org/10.1145/3600160.3605047

[oosthoek2023] Oosthoek, K., Cable, J., and Smaragdakis, G. 2023. A Tale of Two Markets: Investigating the Ransomware Payments Economy. Communications of the ACM, 66(8), 74-83. https://doi.org/10.1145/3582489

[paternoster2025] Paternoster, C., Nazzari, M., Jofre, M., and Uberti, T. E. 2025. Inside the leak: Exploring the structure of the Conti ransomware group. Global Crime, 26(2), 148-171. https://doi.org/10.1080/17440572.2025.2473350

[payne2019] Payne, B. K., Hawkins, B., and Xin, C. 2019. Using Labeling Theory as a Guide to Examine the Patterns, Characteristics, and Sanctions Given to Cybercrimes. American Journal of Criminal Justice, 44(2), 230-247. https://doi.org/10.1007/s12103-018-9457-3

[register2026] Page, C. 2026. Turns out most cybercriminals are old enough to know better. The Register. https://www.theregister.com/security/2026/03/03/turns-out-most-cybercriminals-are-old-enough-to-know-better/5140923 (accessed 2026-12-04)

[ruellan2024] Ruellan, E., Paquet-Clouston, M., and Garcia, S. 2024. Conti Inc.: understanding the internal discussions of a large ransomware-as-a-service operator with machine learning. Crime Science, 13(1), 16. https://doi.org/10.1186/s40163-024-00212-y

[whelan2024] Whelan, C., Bright, D., and Martin, J. 2024. Reconceptualising organised (cyber)crime: The case of ransomware. Journal of Criminology, 57(1), 45-61. https://doi.org/10.1177/26338076231199793

[whelan2025a] Whelan, C., Bright, D., Martin, J., Jones, C., and Dupont, B. 2025. Analysing the evolution and activities of ransomware criminal groups. https://doi.org/10.52922/crg77963

[ziems2024] Ziems, C., Held, W., Shaikh, O., Chen, J., Zhang, Z., and Yang, D. 2024. Can Large Language Models Transform Computational Social Science? Computational Linguistics, 50(1), 237-291. https://doi.org/10.1162/coli_a_00502

## Appendix A. Amendments to the codebook after the first fixing

The codebook was first fixed at 00:35 on 2026-12-04 (Section 3.6). After that, its text was not rewritten; changes were appended with dates, and we call them amendments. The 40 amendments are listed below in their numbering. "Stage" gives when each was decided. **Pre-specified** means before any in-period record was read under the final instructions (amendments 1 to 32, committed with the instructions at 01:08). **Specified before tabulation, during coding** means while the first model was coding (33 to 37). **Specified before tabulation, after coding** means after all first-model coding and before the single tabulation run (38 to 40, committed by 02:23 and 03:52). "Can affect results" is yes if the amendment could change a count, an estimate or a scored verdict in Section 4, and no otherwise. Where an amendment says it reads the codebook differently, it is marked as a change of reading. C8, C9, C11 and C12 (rows 28, 29 and 39, and Table B12) are the IDs of four of the 13 predictions mentioned in Section 3.3; the release lists all 13 under these IDs.

| No. | Stage | Content | Can affect results |
|--:|----------|----------------------------------------|:-------:|
| 1 | Pre-specified | Intrusion includes phishing and fake sites, logging in with stolen or bought credentials, intrusion into a former workplace after access ended, and outsiders who get an insider to plant malware or hand over access. | yes |
| 2 | Pre-specified | Using access gained as an employee to threaten after leaving is insider conduct; an insider's own-access theft of trade secrets is out of scope even if requested by an outside party. | yes |
| 3 | Pre-specified | Theft of gift-card balances, points or benefits counts as in scope; entering accounts with others' credentials only to move money is out of scope unless the individual stole the credentials. | yes |
| 4 | Pre-specified | Sexual extortion of individuals is out of scope even with intrusion or a payment demand. | yes |
| 5 | Pre-specified | Using stolen credentials only as a means of destruction is out of scope. | yes |
| 6 | Pre-specified | The overt demand is limited to an economic benefit (money, work, goods, services); a non-economic demand alone is coded covert other (change of reading: the text said "money"). | yes |
| 7 | Pre-specified | Any theft without demand is covert, including free publication (change of reading: the text said "sell, or use for self or affiliation"). | yes |
| 8 | Pre-specified | Theft done to extort is not by itself a covert act; a covert act is added only if the data were sold or used apart from the demand, or taken from a victim who received no demand. | yes |
| 9 | Pre-specified | Laundering or cash-out for a named group or case takes that group's type, covert as well as overt; laundering for unspecified criminals is infrastructure and out of scope. | yes |
| 10 | Pre-specified | Antivirus-evasion checking services and proxies are added to infrastructure providers; makers or sellers of the stealing or extorting tools themselves are in scope. | yes |
| 11 | Pre-specified | Skimming is added as a subtype; skimming-only individuals leave the main comparison and appear in a check. | yes |
| 12 | Pre-specified | One subtype per act, the first that applies in the order espionage, bank trojan, stealer, access broker, market administrator, skimming, card, database sale, other; stealer includes keyloggers and remote-access tools. | yes |
| 13 | Pre-specified | An individual is individually attributed if a sentence naming the individual, or one with the charged people as subject, states the conduct with a verb; title or membership alone is group-level only. | yes |
| 14 | Pre-specified | Named individuals in a covered record who are out of scope themselves (infrastructure only, recruited insiders) are listed, given no type and counted only toward the number of co-offenders. | yes |
| 15 | Pre-specified | Custody "arrested" includes surrender, detention, and appearing in court to plead or be sentenced; "deceased" is added and excluded from the at-large denominator. | yes |
| 16 | Pre-specified | An individual for whom only an arrest is written is coded as charged. | no |
| 17 | Pre-specified | Motives can be several, with "other" added; the financially-motivated check keeps individuals with sale or misuse, or ransom, among them. | yes |
| 18 | Pre-specified | Group names and malware names are recorded apart; only group names count against "solo"; wording that implies co-offenders (co-conspirators, conspiracy charge) is recorded. | yes |
| 19 | Pre-specified | A record with unrelated cases is split by case number, and co-offenders are counted within each case. | yes |
| 20 | Pre-specified | Nationality only from "national", "citizen" or a nationality adjective; "of a place" gives residence. | yes |
| 21 | Pre-specified | The "bought" investment marker includes renting and paying fees; affiliate agreements that only share revenue are not included. | yes |
| 22 | Pre-specified | Name merging is not allowed if both birth years are known and differ by more than two years. | yes |
| 23 | Pre-specified | With several nationalities, the sphere is assigned in the order former Soviet Union, English-speaking, other. | yes |
| 24 | Pre-specified | Age is from the first record of in-scope conduct, residence from the first record that states it, custody from the last, stage the most advanced. | yes |
| 25 | Pre-specified | Named individuals per case is measured per case, comparing cases of only overt-only individuals with cases of only covert-only individuals; the per-individual mean is shown too. | yes |
| 26 | Pre-specified | The US State Department treaty list could not be fetched (403); the list in a note to 18 U.S.C. § 3181 (2024) is used; unlisted countries count as no treaty; three Yugoslav successor states are missing; US residence counts as yes (change of reading). | yes |
| 27 | Pre-specified | The list of English-speaking youth collective names is fixed in the merge script. | yes |
| 28 | Pre-specified | "Bimodal" for C8: in 5-year bins, two separate bins each hold at least 10% of individuals, with a lower bin between them. | yes |
| 29 | Pre-specified | The kappa for C9 compares the type-and-subtype labels of individuals found by both models. | yes |
| 30 | Pre-specified | Two checks added after the first fixing, with the instructions: include skimming-only individuals; exclude individuals whose only act is laundering or cash-out. | yes |
| 31 | Pre-specified | The tabulation script does not run until all coding is complete, so no partial results are produced. | no |
| 32 | Pre-specified | The set of DOJ releases to read is 1,728 (overt side 485, state 304, covert 939), in 45 batches. | yes |
| 33 | Specified before tabulation, during coding | Non-US sources are searched anew by one criterion whatever the type; the two records found earlier by targeted overt-only searches are kept out of the main comparison and included in the third added check. | yes |
| 34 | Specified before tabulation, during coding | Sanctions records are Treasury announcements with SDN list entries appended, UK designations by date with stated reasons, and other list entries, coded with the same instructions. | yes |
| 35 | Specified before tabulation, during coding | One DOJ release had an empty body and was coded from its title alone. | no |
| 36 | Specified before tabulation, during coding | German wanted notices include everyone on the cybercrime list; two pairs added from other lists (extortion, computer sabotage) are treated like the targeted records in addendum 33. | yes |
| 37 | Specified before tabulation, during coding | UK NCA record dates come from the sitemap because pages show no date; the action year is taken from the text; there are 97 non-US records (IDs 30001 to 30097, batches n01 to n03). | yes |
| 38 | Specified before tabulation, after coding | Name merging is corrected: limits apply to whole groups, particles do not count toward name-word containment, 11 groups merged after reading record text, 2 left apart; 1,280 individuals result. | yes |
| 39 | Specified before tabulation, after coding | A separate language-model review of the scripts against the rules led to eleven points: (a) attributes taken from all of an individual's in-scope records; (b) NCA dates from the article end where printed (65 of 85); (c) sanction-list records no longer link individuals into one case; (d) solo defined with the implied-co-offender statements, with a reference value without them (scoring of U2 and C11); (e) activity span defined; (f) denominators of C8 and C12 fixed (scoring); (g) reading of three checks fixed (scoring); (h) the second-model failure rate counted by record; (i) the script requires the second model's output; (j) country names matched with the Cybercrime Index; (k) output field types verified. | yes |
| 40 | Specified before tabulation, after coding | The second model's first pass lost 444 records to connection errors; only those were rerun with the same model, instructions and settings, after which all 1,891 had responses, none unreadable and one out-of-vocabulary term. | yes |

## Appendix B. Additional tables

Appendix B holds the tables behind Section 4 that are not in the text: the main comparison under 19 alternative conditions (Tables B1a and B1b), the verdicts on the six predictions under those conditions (Table B2), agreement details (Table B3), missing data (Table B4), individuals by group, period and source (Table B5), the dependence of the dual-type result (Tables B6 and B7), what the covert type contains (Table B8), other checks (Table B9), the rank correlation with the World Cybercrime Index (Table B10), the re-reading and the sample of unread announcements (Table B11), overlap by order of records and state link (Table B12), the scoring thresholds for the six predictions (Table B13), the attribute re-judgment by the second model (Table B14), the attributes of all eleven subtypes and the subgroup differences under further conditions (Tables B15 to B18), random splits of the individuals by case (Table B19), the source of records and the espionage group (Table B20), and the parts of the ransomware group and of the stealer and banking-trojan group (Table B21). Each table states whether its analysis is pre-specified, specified before tabulation or post hoc. Intervals are percentile intervals from a case-level bootstrap with 2,000 resamples (seed 20261204), redrawing whole cases, where a case is a connected component of individuals named in the same record; they are not corrected for multiple comparisons.

```{=latex}
\begin{landscape}\footnotesize
```

**Table B1a. The main comparison and 19 alternative conditions: point estimates**

| Condition | n overt-only | n covert-only | n dual-type | Age diff (yrs) | FSU diff (pt) | At-large diff (pt) | Solo diff (pt) | Top-3 nationality diff (pt) | Investment diff (pt) | Treaty-country diff (pt) | Case-size diff (named per case, mean) | Overlap share, overt side | Overlap share, covert side |
|:-----------------------------------|-------------:|--------------:|------------:|---------------:|--------------:|------------------:|---------------:|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| Main analysis | 77 | 507 | 65 | -0.5 | +7.4 | -8.3 | -0.3 | -1.2 | +6.8 | +6.0 | -0.70* | 45.8% | 11.4% |
| Excluding individuals with a state link | 70 | 386 | 40 | -1.0 | +9.9 | +1.9 | -2.9 | +7.5 | +9.7 | +0.1 | -0.77* | 36.4% | 9.4% |
| Financially motivated individuals only | 74 | 379 | 65 | +0.0 | +6.1 | -7.5 | +4.2 | +12.5 | +11.4 | +2.9 | -1.07* | 46.8% | 14.6% |
| Excluding the largest case | 76 | 504 | 41 | -1.0 | +7.0 | -8.3 | -0.3 | -1.7 | +7.1 | +6.7 | -0.70* | 35.0% | 7.5% |
| In custody only | 51 | 268 | 14 | +1.5 | +11.1 | +0.0† | -3.3 | +7.9 | +2.0 | +11.4* | -1.04* | 21.5% | 5.0% |
| Not in custody only (wanted or no custody record) | 26 | 239 | 51 | -2.0 | +6.6 | +0.0† | -0.3 | -7.8 | +18.1 | -14.5 | -1.27 | 66.2% | 17.6% |
| First record in 2020 or earlier | 25 | 294 | 15 | -3.0 | -15.8 | -20.9* | +1.7 | +4.2 | -13.9 | +16.2 | -1.26* | 37.5% | 4.9% |
| First record in 2021 or later | 52 | 213 | 50 | -1.0 | +19.4 | -2.9 | +0.7 | +0.8 | +17.0 | +2.3 | -0.72 | 49.0% | 19.0% |
| Excluding English-speaking youth collectives (The Com-type) (3 individuals carry this flag) | 76 | 506 | 64 | +0.0 | +6.5 | -8.1 | -0.2 | -0.0 | +7.2 | +6.1 | -0.68 | 45.7% | 11.2% |
| Covert type without banking trojans | 87 | 481 | 55 | +0.0 | +18.3 | -2.4 | -2.3 | +4.2 | +10.5 | -5.2 | -0.72 | 38.7% | 10.3% |
| Covert type without espionage | 79 | 414 | 63 | +0.0 | +7.8 | -2.1 | -2.9 | +6.0 | +10.9 | -2.1 | -0.65* | 44.4% | 13.2% |
| Overt type restricted to ransomware | 47 | 523 | 49 | +2.0 | +26.7* | +0.3 | -12.2* | +11.1 | +16.5 | -18.8 | -0.29 | 51.0% | 8.6% |
| Excluding individuals whose victims are individuals (14 individuals with overt conduct, no covert-only individual) | 64 | 507 | 64 | +0.0 | -0.3 | -13.4* | -1.1 | -5.6 | +4.0 | +8.4 | -0.72 | 50.0% | 11.2% |
| Including individuals described only as a group | 88 | 614 | 70 | -0.5 | +6.6 | -3.9 | +0.3 | +6.2 | +15.2 | -2.7 | -0.65 | 44.3% | 10.2% |
| Supply-based overlap not counted as overlap | 77 | 509 | 63 | -0.5 | +7.1 | -8.5 | -0.3 | -1.5 | +6.5 | +6.3 | -0.69* | 45.0% | 11.0% |
| Individuals whose type the two models agree on | 47 | 434 | 46 | -1.0 | +17.9 | -8.2 | -1.6 | +5.4 | +0.2 | +3.3 | -1.05* | 49.5% | 9.6% |
| Including skimming-only individuals (added with the instructions) | 77 | 936 | 65 | -0.5 | +18.5* | +1.8 | +4.0 | +1.1 | +17.3* | -8.6 | -0.87* | 45.8% | 6.5% |
| Excluding laundering/cash-out-only individuals (added with the instructions) | 70 | 474 | 65 | +0.0 | +7.6 | -8.2 | -0.0 | -2.4 | +8.3 | +9.4 | -0.65 | 48.1% | 12.1% |
| Incl. individuals found only in the four targeted or off-list records (added during coding) | 80 | 507 | 66 | -0.5 | +9.1 | -5.7 | +0.5 | +0.4 | +5.6 | +3.7 | -0.71* | 45.2% | 11.5% |
| US DOJ records only | 69 | 495 | 32 | -1.5 | +6.7 | -9.9 | +0.7 | -4.3 | +7.1 | +12.5 | -0.97* | 31.7% | 6.1% |

The main-analysis row is *pre-specified*. The conditions marked 'added with the instructions' were added to the list of checks together with the coding instructions, before any coding (codebook appendix note 30), and are *pre-specified*; the condition marked 'added during coding' was added while the coding was under way and before any tabulation (appendix note 33), and is *specified before tabulation*. Two checks act on few individuals: the youth-collective flag is carried by 3 individuals, and the victims-are-individuals flag by 14 individuals with overt conduct and by no covert-only individual, so that condition can change the overt side only. Differences are overt-only minus covert-only (age in years, shares in percentage points, case size in named individuals per case, comparing overt-type with covert-type cases). 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). \* = the 95% interval of the difference excludes 0. Overlap-share columns are shares, not differences. The 95% intervals of every cell are in Table B1b. † = degenerate by construction (the subset is defined by custody status, so the at-large difference is fixed at 0).

```{=latex}
\end{landscape}
```

```{=latex}
\begin{landscape}\footnotesize
```

**Table B1b. The main comparison and 19 alternative conditions: 95% intervals**

| Condition | Age diff (yrs) | FSU diff (pt) | At-large diff (pt) | Solo diff (pt) | Top-3 nationality diff (pt) | Investment diff (pt) | Treaty-country diff (pt) | Case-size diff (named per case, mean) | Overlap share, overt side | Overlap share, covert side |
|:-----------------------------------|---------------:|---------------:|------------------:|---------------:|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| Main analysis | [-4.0, +2.0] | [-11.7, +26.1] | [-24.6, +7.7] | [-8.1, +8.9] | [-17.3, +19.5] | [-9.8, +21.7] | [-11.9, +24.3] | [-1.35, -0.01]* | [24.6%, 63.5%] | [4.7%, 20.1%] |
| Excluding individuals with a state link | [-4.0, +3.0] | [-9.6, +28.9] | [-10.6, +13.9] | [-12.0, +7.5] | [-7.7, +27.5] | [-6.3, +23.8] | [-16.5, +17.8] | [-1.38, -0.18]* | [17.2%, 54.4%] | [3.7%, 16.5%] |
| Financially motivated individuals only | [-4.0, +2.0] | [-12.1, +24.2] | [-23.5, +8.1] | [-3.3, +13.8] | [-8.4, +26.2] | [-4.8, +25.6] | [-13.9, +22.5] | [-1.85, -0.32]* | [25.6%, 64.3%] | [6.5%, 25.5%] |
| Excluding the largest case | [-4.0, +2.0] | [-12.0, +26.8] | [-23.9, +7.2] | [-8.4, +9.2] | [-17.6, +19.7] | [-8.5, +21.9] | [-11.9, +24.5] | [-1.30, -0.00]* | [21.8%, 48.8%] | [4.2%, 11.7%] |
| In custody only | [-5.0, +4.5] | [-6.9, +29.8] | [+0.0, +0.0]† | [-14.1, +10.3] | [-6.0, +32.0] | [-14.1, +17.4] | [+0.6, +20.0]* | [-1.83, -0.33]* | [10.8%, 33.9%] | [2.3%, 7.6%] |
| Not in custody only (wanted or no custody record) | [-6.0, +2.0] | [-26.7, +39.0] | [+0.0, +0.0]† | [-6.8, +10.9] | [-24.2, +14.5] | [-8.4, +41.5] | [-36.7, +13.7] | [-3.18, +0.58] | [35.3%, 82.7%] | [5.8%, 32.5%] |
| First record in 2020 or earlier | [-6.5, +2.0] | [-32.8, +4.3] | [-31.8, -11.0]* | [-13.6, +18.8] | [-7.9, +42.6] | [-28.8, +6.8] | [-10.2, +40.0] | [-2.06, -0.56]* | [16.7%, 59.3%] | [1.8%, 8.9%] |
| First record in 2021 or later | [-5.0, +2.5] | [-4.9, +41.9] | [-25.8, +19.0] | [-8.5, +11.1] | [-17.0, +22.7] | [-2.6, +36.9] | [-21.2, +27.8] | [-1.79, +0.35] | [21.3%, 68.5%] | [6.3%, 33.5%] |
| Excluding English-speaking youth collectives (The Com-type) (3 individuals carry this flag) | [-4.0, +2.0] | [-11.7, +24.8] | [-23.6, +7.4] | [-8.3, +9.3] | [-16.5, +20.7] | [-8.2, +21.2] | [-11.5, +23.6] | [-1.33, +0.00] | [23.8%, 63.4%] | [4.7%, 20.2%] |
| Covert type without banking trojans | [-3.0, +3.0] | [-3.4, +37.7] | [-18.7, +14.0] | [-10.3, +6.2] | [-12.1, +24.3] | [-3.7, +23.8] | [-23.9, +16.6] | [-1.40, +0.01] | [21.1%, 52.5%] | [4.4%, 18.1%] |
| Covert type without espionage | [-4.0, +3.0] | [-10.0, +26.0] | [-16.8, +11.2] | [-10.8, +6.0] | [-10.1, +23.6] | [-3.2, +25.5] | [-19.6, +15.4] | [-1.30, -0.00]* | [22.9%, 61.9%] | [5.5%, 23.2%] |
| Overt type restricted to ransomware | [-2.0, +4.0] | [+0.8, +49.9]* | [-21.2, +20.3] | [-16.3, -9.0]* | [-4.2, +31.1] | [-4.0, +33.8] | [-41.4, +6.4] | [-1.18, +0.72] | [18.8%, 72.4%] | [2.1%, 16.8%] |
| Excluding individuals whose victims are individuals (14 individuals with overt conduct, no covert-only individual) | [-4.0, +4.0] | [-15.9, +16.6] | [-26.0, -0.6]* | [-9.0, +8.4] | [-21.1, +17.2] | [-10.0, +19.9] | [-10.5, +26.2] | [-1.37, +0.02] | [26.8%, 66.7%] | [4.6%, 19.7%] |
| Including individuals described only as a group | [-4.0, +2.5] | [-11.8, +27.1] | [-19.5, +11.3] | [-6.5, +9.3] | [-13.9, +25.0] | [-3.7, +32.0] | [-24.4, +21.8] | [-1.30, +0.01] | [24.1%, 62.1%] | [4.5%, 18.1%] |
| Supply-based overlap not counted as overlap | [-4.0, +2.0] | [-11.9, +25.8] | [-24.6, +7.6] | [-8.0, +8.9] | [-17.4, +19.3] | [-10.2, +21.4] | [-11.4, +24.7] | [-1.34, -0.00]* | [23.2%, 63.1%] | [4.5%, 19.8%] |
| Individuals whose type the two models agree on | [-5.0, +2.0] | [-4.8, +39.6] | [-26.2, +10.0] | [-9.6, +8.4] | [-10.0, +29.3] | [-15.2, +15.5] | [-19.7, +26.1] | [-1.72, -0.35]* | [29.5%, 66.3%] | [4.5%, 15.7%] |
| Including skimming-only individuals (added with the instructions) | [-4.5, +2.0] | [+0.9, +35.9]* | [-11.0, +14.2] | [-3.4, +13.1] | [-14.6, +18.8] | [+3.0, +31.4]* | [-25.3, +9.2] | [-1.47, -0.27]* | [25.2%, 63.7%] | [2.7%, 12.0%] |
| Excluding laundering/cash-out-only individuals (added with the instructions) | [-5.0, +2.0] | [-11.7, +27.7] | [-23.8, +7.8] | [-8.4, +9.9] | [-19.0, +19.6] | [-7.9, +23.7] | [-8.6, +27.4] | [-1.30, +0.09] | [26.5%, 65.9%] | [5.1%, 21.5%] |
| Incl. individuals found only in the four targeted or off-list records (added during coding) | [-4.0, +2.0] | [-10.0, +28.1] | [-21.5, +9.6] | [-7.3, +9.6] | [-14.6, +20.1] | [-9.9, +19.5] | [-14.7, +21.8] | [-1.37, -0.07]* | [24.2%, 63.2%] | [5.1%, 20.8%] |
| US DOJ records only | [-5.0, +2.0] | [-14.2, +26.7] | [-25.8, +5.3] | [-8.1, +11.1] | [-20.3, +19.2] | [-8.4, +21.8] | [-5.6, +30.8] | [-1.53, -0.44]* | [17.3%, 46.9%] | [3.0%, 9.7%] |

95% intervals of the quantities in Table B1a, in the same units and order. 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). \* = the 95% interval of the difference excludes 0. Intervals for the two overlap-share columns are of the shares themselves and carry no star. † = the interval collapsed to a single value because one group has 0% (or 100%) in every resample; it carries no information about uncertainty. 

```{=latex}
\end{landscape}
```

```{=latex}
\begin{landscape}\footnotesize
```

**Table B2. Verdicts on U1 to U6 under 20 conditions**

| Condition | n (overt-only / covert-only / dual-type) | U1 | U2 | U3 | U4 | U5 | U6 | Upper end of the age-difference interval (yrs) | Upper end of the solo difference, covert-only − overt-only (pt) |
|:-----------------------------------|------------------:|:--------------|:--------------|:--------------|:--------------|:--------------|:-------------|------------------:|------------------:|
| Main analysis | 77/507/65 | not supported | not supported | not supported | undetermined | supported | undetermined | 2.0 | 8.1% |
| Excluding individuals with a state link | 70/386/40 | undetermined | undetermined | undetermined | undetermined | undetermined | supported | 3.0 ‡ | 12.0% ‡ |
| Financially motivated individuals only | 74/379/65 | not supported | not supported | undetermined | undetermined | supported | undetermined | 2.0 | 3.3% |
| Excluding the largest case | 76/504/41 | not supported | not supported | not supported | undetermined | supported | supported | 2.0 | 8.4% |
| In custody only | 51/268/14 | undetermined | undetermined | undetermined | not supported | undetermined | supported | 4.5 ‡ | 14.1% ‡ |
| Not in custody only (wanted or no custody record) | 26/239/51 | not supported | not supported | not supported | undetermined | undetermined | undetermined | 2.0 | 6.8% |
| First record in 2020 or earlier | 25/294/15 | not supported | undetermined | not supported | not supported | supported | supported | 2.0 | 13.6% ‡ |
| First record in 2021 or later | 52/213/50 | not supported | not supported | not supported | undetermined | supported | undetermined | 2.5 | 8.5% |
| Excluding English-speaking youth collectives (The Com-type) (3 individuals carry this flag) | 76/506/64 | not supported | not supported | not supported | undetermined | supported | undetermined | 2.0 | 8.3% |
| Covert type without banking trojans | 87/481/55 | undetermined | undetermined | not supported | undetermined | undetermined | undetermined | 3.0 ‡ | 10.3% ‡ |
| Covert type without espionage | 79/414/63 | undetermined | undetermined | undetermined | undetermined | undetermined | undetermined | 3.0 ‡ | 10.8% ‡ |
| Overt type restricted to ransomware | 47/523/49 | undetermined | supported | undetermined | undetermined | not supported | supported | 4.0 ‡ | 16.3% ‡ |
| Excluding individuals whose victims are individuals (14 individuals with overt conduct, no covert-only individual) | 64/507/64 | undetermined | not supported | not supported | not supported | supported | undetermined | 4.0 ‡ | 9.0% |
| Including individuals described only as a group | 88/614/70 | not supported | not supported | undetermined | undetermined | undetermined | undetermined | 2.5 | 6.5% |
| Supply-based overlap not counted as overlap | 77/509/63 | not supported | not supported | not supported | undetermined | supported | undetermined | 2.0 | 8.0% |
| Individuals whose type the two models agree on | 47/434/46 | not supported | not supported | undetermined | not supported | supported | supported | 2.0 | 9.6% |
| Including skimming-only individuals (added with the instructions) | 77/936/65 | not supported | not supported | not supported | supported | not supported | supported | 2.0 | 3.4% |
| Excluding laundering/cash-out-only individuals (added with the instructions) | 70/474/65 | not supported | not supported | not supported | undetermined | supported | undetermined | 2.0 | 8.4% |
| Incl. individuals found only in the four targeted or off-list records (added during coding) | 80/507/66 | not supported | not supported | not supported | undetermined | supported | undetermined | 2.0 | 7.3% |
| US DOJ records only | 69/495/32 | not supported | not supported | not supported | undetermined | supported | supported | 2.0 | 8.1% |

Verdicts apply the scoring thresholds and rules of the main analysis to each condition. ‡ = the upper end reaches the scoring threshold (3 years for U1; 10 points for U2), so the condition cannot exclude the hypothesised size. Upper end reaches the threshold in 6 of 20 conditions (age) and 6 of 20 (solo), counting the main analysis. At least one verdict differs from the main analysis in 14 of the 19 other conditions. Conditions marked 'added with the instructions' or 'added during coding' are labelled as in Table B1a. The youth-collective flag is carried by 3 individuals; the victims-are-individuals flag by 14 individuals with overt conduct and no covert-only individual. 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). 

```{=latex}
\end{landscape}
```

**Table B3. Agreement between the two models: details**

| Item | Value |
| :--- | ---: |
| Records judged by both models | 1,891 |
| Records with a second-model output (count) | 1,891 |
| Second-model outputs not in the required format | 0.05% |
| **Scope judgment (in scope?)** |  |
| Agreement | 0.879 |
| Cohen's κ | 0.756 |
| **Name mentions** |  |
| Name mentions matched between the two models | 2,299 |
| Found only by the first model | 140 |
| Found only by the second model | 585 |
| **Type (overt / covert / dual / none)** |  |
| Agreement | 0.898 |
| Cohen's κ | 0.693 |
| **Type and subtype** |  |
| Agreement | 0.629 |
| Cohen's κ | 0.575 |
| **Roles** |  |
| Mean Jaccard index | 0.451 |
| κ, role: access_supply | 0.162 |
| κ, role: develop | 0.638 |
| κ, role: intrude | 0.385 |
| κ, role: launder | 0.359 |
| κ, role: market_admin | 0.566 |
| κ, role: negotiate | 0.362 |
| κ, role: operate | 0.521 |
| κ, role: other | 0.084 |
| κ, role: vendor | 0.567 |

*Scope judgment: first model (rows) by second model (columns), records*

| first \ second | no | yes | Total |
| :--- | ---: | ---: | ---: |
| no | 722 | 129 | 851 |
| unclear | 4 | 7 | 11 |
| yes | 89 | 940 | 1,029 |
| **Total** | 815 | 1,076 | 1,891 |

*Type: first model (rows) by second model (columns), name mentions matched*

| first \ second | both | covert_only | none | overt_only | Total |
| :--- | ---: | ---: | ---: | ---: | ---: |
| both | 67 | 28 | 0 | 9 | 104 |
| covert_only | 29 | 1,773 | 25 | 10 | 1,837 |
| none | 0 | 76 | 22 | 3 | 101 |
| overt_only | 47 | 5 | 2 | 203 | 257 |
| **Total** | 143 | 1,882 | 49 | 225 | 2,299 |

Agreement measures *specified before tabulation*, computed over all 1,891 records and 2,299 matched name mentions (not over the 649 individuals; see Table 8). κ = Cohen's κ. A name mention is one appearance of a name in one record; the same individual can appear in several records.

**Table B4. Missing data and the sensitivity of the custody and nationality-concentration results**

**(a) Share of individuals with the attribute missing**

| Attribute missing | Overt-only | Covert-only | Dual-type |
|:-----------------------------------|-----------:|------------:|----------:|
| Age | 3.9% | 14.8% | 3.1% |
| Language sphere (nationality-based; residence if nationality missing) | 2.6% | 2.4% | 0.0% |
| Nationality | 35.1% | 42.2% | 9.2% |
| Custody status | 23.4% | 32.3% | 27.7% |
| Country of residence (treaty-country status) | 26.0% | 22.3% | 6.2% |
| Activity span | 22.1% | 28.0% | 18.5% |

**(b) At large, with custody not stated set to the two extremes**

| Group | n | Custody not stated (n) | Main analysis (stated only) | Not stated = all at large | Not stated = all in custody |
|:-----------------------------------|------:|------------------:|------------------:|------------------:|------------------:|
| Overt-only | 77 | 18 | 13.6% | 33.8% | 10.4% |
| Covert-only | 507 | 164 | 21.9% | 47.1% | 14.8% |
| Dual-type | 65 | 18 | 70.2% | 78.5% | 50.8% |
| Difference (overt-only − covert-only), pt |  |  | -8.3 | -13.4 | -4.4 |

Filling the missing custody in four ways, in both groups alike and in opposite directions (18 of the 77 overt-only and 164 of the 507 covert-only individuals have no custody statement; none is recorded as deceased):

| Filling of the missing custody | At large, overt-only | At large, covert-only | Difference, overt-only − covert-only [95% interval] |
|:-----------------------------------|------------------:|------------------:|------------------:|
| Missing custody left out (observed difference) | 13.6% | 21.9% | -8.3 pt [-24.6, +7.7] |
| Missing custody set to at large in both groups | 33.8% | 47.1% | -13.4 pt [-28.9, +2.9] |
| Missing custody set to in custody in both groups | 10.4% | 14.8% | -4.4 pt [-16.5, +8.1] |
| Overt-only: missing set to at large; covert-only: missing set to in custody | 33.8% | 14.8% | +19.0 pt [+3.7, +33.9]* |
| Overt-only: missing set to in custody; covert-only: missing set to at large | 10.4% | 47.1% | -36.8 pt [-49.3, -23.0]* |

**(c) Nationality concentration under two country inputs**

| Country input | Group | n with a country | Top-3 share | HHI |
|:-----------------------------------|:------------------|-----------------:|------------:|-------:|
| Nationality only (main analysis) | Overt-only | 50 | 58.0% | 0.163 |
| Nationality only (main analysis) | Covert-only | 293 | 59.2% | 0.144 |
| Nationality only (main analysis) | Dual-type | 59 | 80.5% | 0.428 |
| Nationality only (main analysis) | Difference (overt-only − covert-only) |  | -1.2 pt | +0.019 |
| Nationality, else country of residence | Overt-only | 75 | 66.0% | 0.180 |
| Nationality, else country of residence | Covert-only | 495 | 62.8% | 0.176 |
| Nationality, else country of residence | Dual-type | 65 | 76.2% | 0.358 |
| Nationality, else country of residence | Difference (overt-only − covert-only) |  | +3.2 pt | +0.003 |

**(d) Equal-n re-draw**: 50 covert-only individuals drawn without replacement from the 293 with a nationality, 2,000 times (seed 20261204): top-3 share median 60.0% [48.0%, 71.0%] versus 58.0% observed in overt-only; HHI median 0.156 [0.108, 0.220] versus 0.163.

(a) *Pre-specified* measure. (b) *Post hoc*: the main analysis computes the at-large share among individuals with a custody statement; here every individual is counted and those without a statement are set all at large or all in custody, in both groups alike or in opposite directions (the opposite directions give the widest spread of the difference; intervals redraw all 312 cases). (c) *Post hoc*: top-3 share and the Herfindahl-Hirschman index (HHI) among individuals with a country; point estimates only. (d) *Post hoc*: a percentile range of the re-draw, not a bootstrap of cases.

**Table B5. Individuals by group, period of first record and source of records**

| Group | First record | n individuals | US DOJ records only | Includes a sanctions record | Includes a non-US record |
|:------------|:----------------|--------------:|------------------:|------------------:|------------------:|
| Overt-only | 2020 or earlier | 25 | 22 | 2 | 1 |
| Overt-only | 2021 or later | 52 | 35 | 13 | 5 |
| Overt-only | All | 77 | 57 | 15 | 6 |
| Covert-only | 2020 or earlier | 294 | 259 | 35 | 0 |
| Covert-only | 2021 or later | 213 | 193 | 18 | 2 |
| Covert-only | All | 507 | 452 | 53 | 2 |
| Dual-type | 2020 or earlier | 15 | 11 | 4 | 1 |
| Dual-type | 2021 or later | 50 | 15 | 17 | 29 |
| Dual-type | All | 65 | 26 | 21 | 30 |

*Post hoc.* n = 649 individuals. 'Includes a sanctions record' and 'includes a non-US record' overlap (an individual can have both), so the columns do not sum to n. Of the 50 dual-type individuals whose first record is from 2021 or later, 35 have at least one record that is not a US DOJ record.

**Table B6. The five cases whose removal moves the overlap shares most**

| Rank | Individuals named | of whom dual-type | Group names on record (individuals) | Overlap share on the overt side without it | Overlap share on the covert side without it |
|------:|------------------:|------------------:|:------------------|------------------:|------------------:|
| 1 | 28 | 24 | Trickbot (25), Trickbot Group (19) | 35.0% | 7.5% |
| 2 | 8 | 7 | Trickbot (7), Wizard Spider (7) | 43.0% | 10.3% |
| 3 | 7 | 0 | LockBit (7), Hive (1) | 48.1% | 11.4% |
| 4 | 7 | 5 | Wicked Spider (5), Barium (5) | 43.8% | 10.6% |
| 5 | 3 | 3 | ShinyHunters (3) | 44.6% | 10.9% |

*Post hoc* (n = 649 individuals; 312 cases, each removed in turn). Ranked by the larger absolute change in the two shares (main analysis: 45.8% and 11.4%). Case identifiers are omitted; group names are those in public records.

**Table B7. How much the dual-type result depends on a few cases and pages (post hoc)**

**(a) Non-US records in which dual-type individuals appear (36 of 65 individuals; 12 pages)**

| Agency (host) | Source | Pages with dual-type individuals | Pages naming 4 or more | Range on those pages | Dual-type individuals per page |
|:-----------------------------------|:---------|------------------:|------------------:|------------------:|:------------------|
| Federal Criminal Police Office (BKA), Germany (www.bka.de) | nonus | 4 | 3 | 7 to 9 | 9, 8, 7, 1 |
| UK sanctions notices (www.gov.uk) | sanction | 4 | 3 | 4 to 7 | 7, 6, 4, 1 |
| UK National Crime Agency (NCA) (www.nationalcrimeagency.gov.uk) | nonus | 4 | 1 | 7 to 7 | 7, 1, 1, 1 |
| **All non-US pages** |  | 12 | 7 | 4 to 9 |  |

**(b) Agreement on evidence level (individual vs group) between the two models, per name mention**

| Scope | Matched entries | Agree | Agreement | Unmatched |
| :--- | ---: | ---: | ---: | ---: |
| All 649 individuals' entries | 1,282 | 1,208 | 94.2% | 94 |
| Largest case | 87 | 61 | 70.1% | 0 |

**(c) The largest case: 24 dual-type individuals.** Type assigned by the second model: dual-type 13, covert-only 10, overt-only 1. Records in which their conduct is described (distinct records):

|  | US DOJ | Sanctions | Non-US | Total (distinct) |
| :--- | ---: | ---: | ---: | ---: |
| Records with overt conduct | 5 | 3 | 2 | 10 |
| Records with covert conduct | 6 | 1 | 2 | 9 |

**(d) Number of records and of sources per individual**

| Group | n | 1 record | 2 records | 3+ records | 1 source | 2 sources | 3+ sources |
|:------------|------:|---------:|----------:|-----------:|---------:|----------:|-----------:|
| Overt-only | 77 | 31 | 19 | 27 | 67 | 9 | 1 |
| Covert-only | 507 | 245 | 113 | 149 | 469 | 38 | 0 |
| Dual-type | 65 | 30 | 8 | 27 | 44 | 16 | 5 |

Dual-type share by number of records:

| Records | n | Dual-type | Share [95% interval] |
| :--- | ---: | ---: | ---: |
| 1 | 306 | 30 | 9.8% [2.9%, 18.1%] |
| 2 | 140 | 8 | 5.7% [2.4%, 9.9%] |
| 3+ | 203 | 27 | 13.3% [3.4%, 26.6%] |

**(e) Overlap of four markers among the 65 dual-type individuals** (at large 33, outside a treaty country 49, FSU 42, state link 25):

| Markers present | Individuals |
| :--- | ---: |
| 4 markers | 11 |
| 3 markers | 29 |
| 2 markers | 3 |
| 1 marker | 12 |
| 0 markers | 10 |

*Post hoc.* n = 65 dual-type individuals unless stated. Pages are identified by host and source only. In (a), seven of the 12 non-US pages name four or more dual-type individuals (BKA 3 of 4, UK sanctions 3 of 4, NCA 1 of 4); an individual can appear on several pages, so per-page counts are not summed. (b) the two models' individual-versus-group judgment for the same name mention in the same record; agreement falls to 70.1% in the largest case. (e) Individuals whose country of nationality or residence is unknown are not counted for the corresponding marker. The four markers are facets of one fact (out of reach of US enforcement) and are not independent evidence. 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). 

**Table B8. What 'covert' contains: other covert conduct, and the comparison with the covert type limited to five subtypes (post hoc)**

**(a) Individuals with other covert conduct (main analysis)**

| Item | Individuals | Share of 215 |
| :--- | ---: | ---: |
| Role: intrude | 179 | 83.3% |
| Role: operate | 39 | 18.1% |
| Role: launder | 30 | 14.0% |
| Role: other | 28 | 13.0% |
| Role: vendor | 16 | 7.4% |
| Role: develop | 8 | 3.7% |
| Role: access_supply | 3 | 1.4% |
| Role: negotiate | 1 | 0.5% |
| Motive: sale_or_misuse | 153 | 71.2% |
| Motive: other | 30 | 14.0% |
| Motive: reputation | 27 | 12.6% |
| Motive: ransom | 16 | 7.4% |
| Motive: state_task | 12 | 5.6% |
| State link: yes | 18 | 8.4% |
| State link: no | 197 | 91.6% |

**(b) Overt-only versus covert-only when the covert type is limited to card, database sale, stealer, access broker and market admin**

| Item | Overt-only | Covert-only | Diff (overt-only − covert-only) |
|:-----------------------------------|------------------:|------------------:|------------------:|
| n individuals (overt-only / covert-only / dual-type) |  |  | 103 / 207 / 39 (189 cases) |
| Age, median (years) | 33.0 [30.0, 35.0] | 31.0 [29.0, 33.0] | +2.0 [-2.0, +4.0] |
| FSU nationality or residence | 37.6% [20.0%, 54.8%] | 30.4% [20.7%, 41.4%] | +7.2 pt [-13.0, +26.3] |
| At large | 21.9% [8.6%, 35.7%] | 17.5% [6.2%, 31.1%] | +4.4 pt [-14.5, +22.8] |
| Solo | 10.7% [4.7%, 18.6%] | 9.2% [5.1%, 14.4%] | +1.5 pt [-6.1, +10.1] |
| Top-3 nationality share | 58.1% [45.9%, 73.3%] | 52.0% [44.3%, 66.8%] | +6.1 pt [-12.9, +22.7] |
| Nationality HHI | 0.178 [0.107, 0.337] | 0.118 [0.097, 0.202] | +0.060 [-0.050, +0.201] |
| Investment markers (at least one) | 39.8% [28.8%, 50.0%] | 21.3% [14.0%, 29.6%] | +18.5 pt [+4.9, +31.0]* |
| Resides in a treaty country (US extradition treaty) | 54.9% [38.8%, 74.3%] | 66.5% [54.1%, 78.7%] | -11.6 pt [-32.4, +11.6] |
| State link on record | 20.4% [6.6%, 34.3%] | 9.7% [0.5%, 24.7%] | +10.7 pt [-10.0, +28.8] |
| Individuals named in the same record(s), mean (incl. self) | 3.72 [2.20, 5.02] | 4.97 [3.03, 7.12] | -1.25 [-3.88, +1.04] |

*Post hoc.* (a) 215 of the 572 individuals with covert conduct have other covert conduct (15 of them also overt, 184 with no other covert subtype). Roles and motives can be several per individual, so counts are totals of mentions. (b) Subtypes dropped: bank_trojan, espionage, other_covert, skimming. Individuals whose only covert conduct was in a dropped subtype leave the covert type, and become overt-only if they have overt conduct. 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). \* = the 95% interval of the difference excludes 0. 

**Table B9. Other checks: clusters, zero cells, case size, numbers for the text (post hoc)**

**(a) Cases merged into clusters by group name (312 cases → 281 clusters)**

| Quantity | Point estimate | Interval, resampling cases | Interval, resampling clusters | Width (cases → clusters) |
|:-----------------------------------|---------------:|------------------:|------------------:|------------------:|
| Overlap share on the overt side | 45.8% | [24.6%, 63.5%] | [23.1%, 62.8%] | 38.9 → 39.7 |
| Overlap share on the covert side | 11.4% | [4.7%, 20.1%] | [4.1%, 21.9%] | 15.4 → 17.9 |
| Age difference, overt-only − covert-only (yrs) | -0.5 | [-4.0, +2.0] | [-4.0, +2.5] | 6.0 → 6.5 |
| FSU difference (pt) | +7.4 | [-11.7, +26.1] | [-17.4, +29.3] | 37.9 → 46.8 |
| At-large difference (pt) | -8.3 | [-24.6, +7.7] | [-25.6, +8.0] | 32.4 → 33.7 |
| Investment-marker difference (pt) | +6.8 | [-9.8, +21.7] | [-9.4, +21.7] | 31.5 → 31.1 |

Cluster sizes: 266 clusters of 1 case, 6 clusters of 2 cases, 5 clusters of 3 cases, 3 clusters of 4 cases, 1 cluster of 7 cases.

**(b) Cells where one group has 0% and the interval excludes 0 **

| Condition | Item | Group at 0% | Denominator, group at 0% (individuals / cases) | Denominator, other group | Other group's value | Difference [95% interval] | Leave-one-case-out range | Sign constant |
|:-----------------------------------|:---------|:------------|------------------:|------------------:|------------------:|------------------:|------------------:|--------------:|
| First record in 2020 or earlier | At large | overt-only | 20 / 16 | 215 / 127 | 20.9% | -20.9 pt [-31.8, -11.0] | -21.4 to -16.3 pt (166 cases) | yes |
| Overt type restricted to ransomware | Solo | overt-only | 47 / 28 | 523 / 258 | 12.2% | -12.2 pt [-16.3, -9.0] | -12.8 to -12.1 pt (290 cases) | yes |

**(c) Case size (named individuals per case): cases with overt conduct (A, n = 75) and covert-only cases (B, n = 237)**

| Quantity | Estimate | 95% interval |
| :--- | ---: | ---: |
| Cases with overt conduct (A): mean | 3.01 | [1.92, 4.39] |
| Covert-only cases (B): mean | 2.51 | [2.10, 3.00] |
| Difference A − B: mean | 0.50 | [-0.64, 1.92] |
| A: median | 1.00 | [1.00, 2.00] |
| B: median | 1.00 | [1.00, 1.00] |
| Difference A − B: median | 0.00 | [0.00, 1.00] |

**(d) Numbers quoted in the text**

| Quantity | n |
|:-----------------------------------|------:|
| Individuals described only as a group | 157 |
| …of whom added by the 'include group-only individuals' condition | 123 |
| …of whom not added (skimming only) | 34 |
| Dual-type individuals with a US DOJ record (main analysis) | 40 |
| Dual-type individuals within the US-DOJ-only analysis | 32 |
| …of the 40: types complete within DOJ records alone | 32 |
| …of the 40: need a sanctions or non-US record to have both types | 8 |
| Records truncated at 20,000 characters | 8 |
| Individuals appearing in those records (main analysis) | 6 |
| …of whom dual-type | 1 |

*Post hoc.* (a) Cases are linked into clusters when they share a group name (case-insensitive, whole-word containment, e.g. Trickbot within Trickbot Group); resampling clusters instead of cases widens the intervals slightly (ratios 0.99 to 1.24). Interval: percentile, 2,000 resamples. (b) In both cells one group is at 0%, so its resampled interval collapses; the leave-one-case-out difference keeps its sign in both. (c) Case size takes one value per case. 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). 

**Table B10. Rank correlation between countries of individuals and the World Cybercrime Index (post hoc)**

| Pair | Countries (n) | Spearman rank correlation | 95% interval | Usable resamples | Countries with at least one individual |
|:-----------------------------------|--------------:|------------------:|---------------:|-----------------:|------------------:|
| Overt-only individuals × 'attacks and extortion' score | 50 | 0.263 | [0.044, 0.438] | 2,000 | 21 |
| Covert-only individuals × 'data / identity theft' score | 69 | 0.366 | [0.218, 0.460] | 2,000 | 42 |

*Post hoc.* Countries are the union of countries with at least one individual of the group and countries in the Index. Interval: percentile interval of a case-level bootstrap (312 cases, 2,000 resamples, seed 20261204).

**Table B11. Re-reading of mixed batches and sample of unread announcements: details (post hoc)**

**(a) Re-reading of mixed batches (176 records), by batch group A / B / C**

| Group | Records | In scope after re-reading | Not in scope after re-reading | Name mentions: both / original only / re-reading only | Type: n | Type agreement (κ) | Evidence-level agreement (κ) |
|:------|--------:|------------------:|------------------:|------------------:|--------:|------------------:|------------------:|
| A | 60 | 59 | 1 | 156 / 2 / 0 | 155 | 98.7% (0.976) | 97.4% (0.913) |
| B | 56 | 54 | 2 | 188 / 3 / 1 | 183 | 100.0% (κ undefined) | 95.6% (0.533) |
| C | 60 | 57 | 3 | 134 / 6 / 0 | 131 | 100.0% (1.000) | 93.9% (0.860) |

Type, original (rows) by re-reading (columns), 469 name mentions:

|  | Overt-only | Covert-only | Dual-type |
| :--- | ---: | ---: | ---: |
| overt-only | 48 | 0 | 1 |
| covert-only | 0 | 406 | 1 |
| dual-type | 0 | 0 | 13 |

Attributes, original versus re-reading (469 name mentions):

| Attribute | n | Agreement | κ |
| :--- | ---: | ---: | ---: |
| age (both null counted as agreement) | 469 | 100.0% | n/a |
| age (only mentions where either has a value) | 298 | 100.0% | n/a |
| nationality (same set) | 469 | 94.2% | n/a |
| residence | 469 | 96.2% | n/a |
| custody (6 categories) | 469 | 96.2% | 0.946 |
| custody (at large / in custody / not stated) | 469 | 98.7% | 0.979 |
| accomplices stated | 469 | 98.5% | 0.855 |
| state link | 469 | 99.8% | 0.995 |
| own malware | 469 | 98.7% | 0.930 |
| bought | 469 | 97.2% | 0.720 |
| exploited vulnerability | 469 | 98.1% | 0.900 |
| researched target | 469 | 98.1% | 0.391 |

For reference, original versus the second model on the same 176 records:

| Group | n | Type agreement | κ |
| :--- | ---: | ---: | ---: |
| All | 447 | 94.6% | 0.802 |
| A | 155 | 87.7% | 0.786 |
| B | 167 | 97.0% | 0.000 |
| C | 125 | 100.0% | 1.000 |

**(b) Sample of 300 unread announcements** (first model: 14 in scope, 283 not, 3 unclear). Reasons for 'not in scope':

| Reason | Records |
| :--- | ---: |
| not_cyber | 164 |
| fraud_only | 70 |
| child_exploitation | 12 |
| announcement | 10 |
| sextortion_individual | 7 |
| destruction_only | 7 |
| enabler_only | 5 |
| insider_only | 3 |
| sim_swap_only | 2 |
| funds_theft_only | 1 |
| ddos_only | 1 |
| victim_side_only | 1 |

In-scope records: 14 records with 30 individuals (28 individually attributed, 2 group-level); of the individually attributed, 27 covert-only, 1 dual-type, 0 overt-only; 2 skimming only; 26 would enter the main analysis, in 12 records. Of the 30 individuals, 20 are already in the analysis set.

| Estimate | k / n | Share | Wilson 95% interval | Records among the 8,784 unread | Interval |
|:-----------------------------------|---------:|------:|------------------:|------------------:|-----------:|
| First model: record in scope | 14 / 300 | 4.7% | [2.8%, 7.7%] | 410 | [246, 675] |
| First model: record with an individual of the main analysis | 12 / 300 | 4.0% | [2.3%, 6.9%] | 351 | [202, 603] |
| Both models: in scope | 10 / 300 | 3.3% | [1.8%, 6.0%] | 293 | [160, 529] |
| Either model: in scope | 20 / 300 | 6.7% | [4.4%, 10.1%] | 586 | [383, 885] |

Recall = records read ÷ (records read + estimated unread in scope):

| Basis | Point | Range |
|:-----------------------------------|------:|---------------:|
| First model: record in scope | 70.3% | 59.0% to 79.8% |
| First model: record with an individual of the main analysis | 64.5% | 51.4% to 75.9% |

First (rows) by second model (columns), 300 records:

|  | yes | no | unclear |
| :--- | ---: | ---: | ---: |
| yes | 10 | 4 | 0 |
| no | 5 | 278 | 0 |
| unclear | 1 | 2 | 0 |

Agreement 96.0%, κ 0.617. Records in scope by year of announcement: 2014 (1), 2015 (4), 2016 (2), 2017 (1), 2018 (3), 2019 (1), 2025 (1), 2026 (1).

**(c) The 30 individuals in the in-scope sampled records, against the table of individuals**

| Quantity | n | Detail |
|:-----------------------------------|------:|:------------------|
| Individuals in the in-scope sampled records | 30 | 14 records |
| New individuals (not in the table of individuals) | 10 | all covert-only; in 7 records |
| Individuals already in the table | 20 | in 7 records; 14 of them in one record; no individual matched two rows |
| …of whom in the 649 individuals of the main analysis | 17 | 16 covert-only, 1 overt-only in the table |
| …of whom not in the main analysis | 3 |  |
| Records that name only individuals already in the table | 7 | of the 14 in-scope records |
| Individuals whose type would change if the sampled records were added | 2 | 1 covert-only → dual-type; 1 overt-only → dual-type; both in the main analysis |

*Post hoc.* (a) The same model re-read records that were selected because the first reading found in-scope conduct; the in-scope judgment was therefore 'yes' for all 176 by selection and its κ is undefined. Group B has almost no variation in type, so its κ is undefined or unstable. (b) The sample is 300 of the 8,784 announcements that were not read by the first model's pipeline (title and keyword rules). Intervals for sample shares are Wilson 95% intervals; counts and recall ranges follow from the interval ends. Both models read all 300 sampled records. (c) A sampled-record individual is matched to the table by name or alias (the merging rule of the main analysis); the type change counts individuals to whom the sampled records add a type that the table does not have.

**Table B12. Overlap, order of records and state link**

| Quantity | n / N | Share | 95% interval |
|:-----------------------------------|---------:|------:|----------------:|
| Overlap share on the overt side: individuals with overt conduct who also have covert conduct on record | 65 / 142 | 45.8% | [24.6%, 63.5%] |
| Overlap share on the covert side: individuals with covert conduct who also have overt conduct on record | 65 / 572 | 11.4% | [4.7%, 20.1%] |
| **Order of the two types in the records (dual-type individuals)** |  |  |  |
| covert conduct first, then overt | 10 / 65 | 15.4% |  |
| overt conduct first, then covert | 3 / 65 | 4.6% |  |
| order cannot be determined from the records | 52 / 65 | 80.0% |  |
| Covert conduct first, among individuals with a determinable order | 10 / 13 | 76.9% | [25.0%, 100.0%] |
| **State link on record** |  |  |  |
| Individuals with overt conduct (overt-only + dual-type) with a state link; used to score one of the 13 predictions mentioned in Section 3.3 (C12 in the release) | 32 / 142 | 22.5% | [7.9%, 35.5%] |
| (reference) overt-only individuals with a state link |  | 9.1% | n/a |
| (reference) covert-only individuals with a state link |  | 23.9% | n/a |
| (reference) dual-type individuals with a state link |  | 38.5% | n/a |

Measures are *pre-specified* (n = 649 individuals), except that the denominator of the state-link share used to score that prediction is *specified before tabulation*. 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). The interval for the order of records is based on the resamples in which an order was determinable. n/a: no interval computed. The two overlap shares have the same numerator (65), so they are two values and not a comparison. The state-link share depends on the denominator: 22.5% among all individuals with overt conduct (used for that prediction) versus 9.1% among overt-only individuals.

**Table B13. Scoring thresholds and results for the six author predictions**

| ID | Prediction (author) | Scoring threshold | Result | Verdict |
|:------|:------------------|:------------------|:------------------|:--------------|
| U1 | Covert-type individuals are young; overt-type individuals are older (seasoned). | supported: median-age difference (overt − covert) ≥ 3 yrs and CI excludes 0; not supported: CI upper end < 3 yrs | age diff -0.50 yrs [-4.00, +2.00] | not supported |
| U2 | Covert-type individuals work solo; overt-type individuals work in organisations. | supported: solo share ≥ 10 pt higher in covert-only and CI excludes 0; not supported: CI upper end of (covert − overt) < 10 pt | solo diff (overt − covert) -0.3 pt [-8.1, +8.9] | not supported |
| U3 | Covert-type individuals are scattered worldwide; overt-type individuals are concentrated in particular regions (e.g. North Korea). | supported: top-3 nationality share higher in overt-only and CI excludes 0; not supported: CI spans 0 and point estimate < 5 pt, or covert-only higher | top-3 diff -1.2 pt [-17.3, +19.5] | not supported |
| U4 | Covert-type individuals invest little; overt-type individuals gather vulnerabilities and company information, with costly methods. | supported: investment-marker share higher in overt-only and CI excludes 0; not supported: CI spans 0 and point estimate < 5 pt, or covert-only higher | investment diff +6.8 pt [-9.8, +21.7] | undetermined |
| U5 | Covert-type individuals avoid risk (read as: stay where they are hard to catch). | supported: at-large share and share residing outside US-extradition-treaty countries both higher in covert-only; not supported: both higher in overt-only | at-large diff -8.3 pt [-24.6, +7.7]; outside-treaty share 31.6% (overt-only) vs 37.6% (covert-only) | supported |
| U6 | Covert-type individuals are specialists who stay covert even when able to extort. | supported: overlap share on the covert side < 10%; not supported: ≥ 20% | 11.4% [4.7%, 20.1%] | undetermined |

*Pre-specified* scoring, overt-only versus covert-only, main analysis (n = 77 / 507); 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). U5 cannot be measured directly; it is scored as one possible reading. Scoring thresholds were set when the predictions were recorded.

```{=latex}
\begin{landscape}\footnotesize
```

**Table B14. Attribute re-judgment by the second model (post hoc)**

**(a) Agreement between the two models, per mention**

| Attribute | Comparison | Mentions compared | Agreement | κ | First model: value given / true | Second model: value given / true |
|:-----------------------------------|:------------------|------------------:|----------:|------:|------------------:|------------------:|
| Age | value agrees (both models give a value) | 1,048 | 99.9% | n/a |  |  |
| Age | presence agrees (value given / not given) | 1,605 | 96.1% | 0.911 | 65.3% | 69.2% |
| Nationality | value agrees (both models give a value) | 773 | 97.4% | n/a |  |  |
| Nationality | presence agrees (value given / not given) | 1,605 | 91.7% | 0.834 | 54.1% | 50.5% |
| Residence | value agrees (both models give a value) | 793 | 99.4% | n/a |  |  |
| Residence | presence agrees (value given / not given) | 1,605 | 84.2% | 0.683 | 64.5% | 50.1% |
| Custody | 6 categories | 1,605 | 81.9% | 0.753 |  |  |
| Custody | 3 categories (in custody / at large / other) | 1,605 | 86.9% | 0.789 |  |  |
| Accomplices stated | true / false agrees | 1,605 | 96.8% | 0.842 | 89.9% | 87.5% |
| State link | true / false agrees | 1,605 | 94.5% | 0.778 | 17.1% | 12.0% |
| Own malware | true / false agrees | 1,605 | 87.6% | 0.528 | 11.1% | 19.5% |
| Bought access, tools or vulnerabilities | true / false agrees | 1,605 | 97.0% | 0.669 | 4.2% | 5.3% |
| Exploited a vulnerability | true / false agrees | 1,605 | 92.3% | 0.595 | 9.5% | 11.8% |
| Researched the target | true / false agrees | 1,605 | 97.5% | 0.277 | 0.8% | 2.7% |

**(b) Custody in three categories: first model (rows) by second model (columns), mentions**

| First \ second | In custody (extradited, arrested, held abroad) | At large | Other (not stated, deceased) | Total |
|:-----------------------------------|------------------:|---------:|------------------:|------:|
| In custody (extradited, arrested, held abroad) | 772 | 0 | 15 | 787 |
| At large | 1 | 197 | 0 | 198 |
| Other (not stated, deceased) | 29 | 165 | 426 | 620 |
| **Total** | 802 | 362 | 441 | 1,605 |

**(c) The comparisons redone with the second model's attributes (differences with 95% intervals)**

| Comparison | Item | n (first group / second group) | First model's attributes (same individuals) | Second model's attributes |
|:-----------------------------------|:------------------|------------------:|------------------:|------------------:|
| Overt-only − covert-only (pre-specified comparison) | Age, median (years) | 77 / 507 | -0.5 [-4.0, +2.0] | -0.5 [-4.0, +2.0] |
| Overt-only − covert-only (pre-specified comparison) | FSU nationality or residence | 77 / 507 | +7.4 pt [-11.7, +26.1] | +6.5 pt [-12.8, +25.3] |
| Overt-only − covert-only (pre-specified comparison) | At large | 77 / 507 | -8.3 pt [-24.6, +7.7] | -14.1 pt [-30.6, +2.7] |
| Overt-only − covert-only (pre-specified comparison) | Solo | 77 / 507 | -0.3 pt [-8.1, +8.9] | +0.4 pt [-7.9, +10.1] |
| Overt-only − covert-only (pre-specified comparison) | Investment markers (at least one) | 77 / 507 | +6.8 pt [-9.8, +21.7] | +6.5 pt [-10.7, +22.6] |
| Overt-only − covert-only (pre-specified comparison) | Own malware | 77 / 507 | +4.2 pt [-6.0, +13.8] | +3.2 pt [-8.5, +14.8] |
| Overt-only − covert-only (pre-specified comparison) | Resides in a treaty country (US extradition treaty) | 77 / 507 | +6.0 pt [-11.9, +24.3] | +6.1 pt [-12.6, +24.2] |
| Overt-only − covert-only (pre-specified comparison) | State link on record | 77 / 507 | -14.8 pt [-28.2, -0.7]* | -14.0 pt [-26.5, -0.5]* |
| R − X | Age, median (years) | 96 / 46 | +8.5 [+2.5, +12.0]* | +8.5 [+2.5, +12.0]* |
| R − X | FSU nationality or residence | 96 / 46 | +62.6 pt [+33.2, +80.0]* | +62.6 pt [+33.2, +80.0]* |
| R − X | At large | 96 / 46 | +42.0 pt [+4.6, +63.9]* | +49.2 pt [+17.7, +68.3]* |
| R − X | Solo | 96 / 46 | -26.1 pt [-40.5, -13.3]* | -28.3 pt [-43.2, -15.4]* |
| R − X | Investment markers (at least one) | 96 / 46 | +33.4 pt [+11.7, +49.1]* | +23.3 pt [-1.8, +44.3] ‡ |
| R − X | Own malware | 96 / 46 | +38.5 pt [+18.8, +52.4]* | +29.6 pt [+3.2, +50.4]* |
| R − X | Resides in a treaty country (US extradition treaty) | 96 / 46 | -67.0 pt [-83.0, -40.0]* | -60.1 pt [-80.7, -25.2]* |
| R − X | State link on record | 96 / 46 | +17.3 pt [-6.7, +35.3] | -0.4 pt [-14.6, +14.1] |
| X − covert-only | Age, median (years) | 46 / 507 | -6.5 [-9.0, -0.5]* | -6.5 [-9.0, -0.5]* |
| X − covert-only | FSU nationality or residence | 46 / 507 | -20.8 pt [-32.7, -8.3]* | -21.6 pt [-33.4, -9.3]* |
| X − covert-only | At large | 46 / 507 | -9.4 pt [-21.9, +5.3] | -20.4 pt [-33.2, -5.3]* ‡ |
| X − covert-only | Solo | 46 / 507 | +14.1 pt [+1.0, +29.1]* | +15.6 pt [+2.5, +30.9]* |
| X − covert-only | Investment markers (at least one) | 46 / 507 | -1.7 pt [-16.4, +14.8] | -1.5 pt [-18.0, +16.4] |
| X − covert-only | Own malware | 46 / 507 | -7.9 pt [-12.6, -1.9]* | -6.3 pt [-17.8, +7.8] ‡ |
| X − covert-only | Resides in a treaty country (US extradition treaty) | 46 / 507 | +25.1 pt [+9.8, +38.5]* | +16.8 pt [+2.6, +29.3]* |
| X − covert-only | State link on record | 46 / 507 | -13.0 pt [-24.9, +1.5] | -11.8 pt [-22.8, +1.5] |
| R − covert-only | Age, median (years) | 96 / 507 | +2.0 [+0.0, +4.0] | +2.0 [+0.0, +4.0] |
| R − covert-only | FSU nationality or residence | 96 / 507 | +41.9 pt [+14.3, +59.5]* | +41.0 pt [+13.3, +59.0]* |
| R − covert-only | At large | 96 / 507 | +32.7 pt [-3.2, +54.5] | +28.9 pt [-1.4, +46.6] |
| R − covert-only | Solo | 96 / 507 | -12.0 pt [-15.8, -8.6]* | -12.6 pt [-16.5, -9.1]* |
| R − covert-only | Investment markers (at least one) | 96 / 507 | +31.7 pt [+14.6, +42.9]* | +21.8 pt [+1.8, +36.1]* |
| R − covert-only | Own malware | 96 / 507 | +30.6 pt [+10.5, +44.5]* | +23.3 pt [+0.1, +40.2]* |
| R − covert-only | Resides in a treaty country (US extradition treaty) | 96 / 507 | -41.9 pt [-55.7, -18.6]* | -43.3 pt [-60.8, -11.3]* |
| R − covert-only | State link on record | 96 / 507 | +4.3 pt [-18.8, +22.6] | -12.2 pt [-25.0, +3.0] |

**(d) Values in X, R and covert-only: first model's attributes → second model's attributes**

| Item | X: extortion without encryption only | R: ransomware | Covert-only |
|:-----------------------------------|------------------:|------------------:|------------------:|
| Individuals (n) | 46 | 96 | 507 |
| Cases (n) | 36 | 39 | 249 |
| Age, median (years) | 26.5 [23.0, 32.0] → 26.5 [23.0, 32.0] | 35.0 [33.0, 37.0] → 35.0 [33.0, 37.0] | 33.0 [31.0, 34.0] → 33.0 [31.0, 34.0] |
| FSU nationality or residence | 6.5% [0.0%, 15.4%] → 6.5% [0.0%, 15.4%] | 69.1% [41.5%, 85.3%] → 69.1% [41.5%, 85.3%] | 27.3% [18.0%, 37.6%] → 28.1% [19.0%, 38.4%] |
| At large | 12.5% [2.5%, 25.8%] → 12.5% [2.5%, 25.8%] | 54.5% [19.4%, 73.7%] → 61.7% [33.3%, 77.9%] | 21.9% [11.8%, 32.4%] → 32.9% [22.2%, 43.0%] |
| Solo | 26.1% [13.2%, 40.5%] → 28.3% [15.4%, 43.2%] | 0.0% [0.0%, 0.0%]† → 0.0% [0.0%, 0.0%]† | 12.0% [8.6%, 15.8%] → 12.6% [9.0%, 16.4%] |
| Investment markers (at least one) | 23.9% [10.6%, 40.0%] → 41.3% [25.6%, 58.6%] | 57.3% [41.5%, 66.9%] → 64.6% [44.7%, 77.9%] | 25.6% [19.2%, 32.1%] → 42.8% [36.7%, 48.7%] |
| Own malware | 2.2% [0.0%, 7.3%] → 15.2% [4.7%, 29.0%] | 40.6% [21.0%, 54.4%] → 44.8% [22.2%, 62.1%] | 10.1% [7.1%, 13.5%] → 21.5% [16.7%, 26.7%] |
| Resides in a treaty country (US extradition treaty) | 87.5% [73.3%, 97.8%] → 87.2% [72.7%, 97.7%] | 20.5% [9.7%, 43.8%] → 27.1% [11.0%, 58.3%] | 62.4% [52.8%, 71.9%] → 70.4% [61.5%, 78.8%] |
| State link on record | 10.9% [1.9%, 23.1%] → 8.7% [0.0%, 20.4%] | 28.1% [7.1%, 43.8%] → 8.3% [1.6%, 20.0%] | 23.9% [13.3%, 34.7%] → 20.5% [10.6%, 30.4%] |

**(e) Agreement between the two models by group (X, R, E, M, O), per mention: agreement (κ)**

| Attribute | X: extortion without encryption only | R: ransomware | E: espionage | M: stealer or banking trojan, no espionage | O: the rest of covert-only |
|:-----------------------------------|------------------:|---------------:|---------------:|------------------:|------------------:|
| Mentions compared | 89 | 274 | 215 | 168 | 630 |
| Age (value agrees where both models give one;  κ of presence) | 100.0% (0.946) | 100.0% (0.808) | 100.0% (0.922) | 100.0% (0.941) | 99.8% (0.923) |
| Nationality (set agrees where both models give one;  κ of presence) | 92.1% (0.842) | 96.4% (0.803) | 99.4% (0.301) | 100.0% (0.810) | 96.0% (0.876) |
| Residence (value agrees where both models give one;  κ of presence) | 100.0% (0.947) | 98.9% (0.589) | 100.0% (0.527) | 98.9% (0.764) | 99.3% (0.597) |
| Custody (3 categories) | 97.8% (0.950) | 80.7% (0.715) | 66.5% (0.477) | 92.9% (0.838) | 93.2% (0.864) |
| Accomplices stated | 95.5% (0.886) | 97.1% (0.652) | 99.5% (0.907) | 90.5% (0.480) | 96.5% (0.889) |
| State link | 95.5% (0.690) | 89.8% (0.332) | 80.5% (0.366) | 97.0% (0.000) | 98.7% (0.328) |
| Own malware | 93.3% (0.235) | 85.0% (0.632) | 93.5% (0.527) | 69.6% (0.430) | 87.5% (0.242) |
| Bought access, tools or vulnerabilities | 97.8% (0.863) | 98.9% (0.396) | 92.1% (0.376) | 95.8% (0.646) | 97.0% (0.749) |
| Exploited a vulnerability | 89.9% (0.671) | 97.8% (0.888) | 83.3% (0.437) | 100.0% (1.000) | 88.4% (0.448) |
| Researched the target | 98.9% (0.794) | 97.4% (0.575) | 91.6% (0.078) | 100.0% (—) | 97.8% (0.000) |

**(f) Values in the five groups: first model's attributes → second model's attributes (same individuals)**

| Item | X: extortion without encryption only | R: ransomware | E: espionage | M: stealer or banking trojan, no espionage | O: the rest of covert-only |
|:-----------------------------------|------------------:|--------------:|--------------:|------------------:|------------------:|
| Individuals re-judged / in the group | 46 / 46 | 96 / 96 | 120 / 120 | 74 / 74 | 313 / 313 |
| Age, median (years) | 26.5 → 26.5 | 35.0 → 35.0 | 37.0 → 37.0 | 31.0 → 31.0 | 32.0 → 32.0 |
| FSU nationality or residence | 6.5% → 6.5% | 69.1% → 69.1% | 29.3% → 33.3% | 54.8% → 54.8% | 19.9% → 19.7% |
| At large | 12.5% → 12.5% | 54.5% → 61.7% | 81.6% → 84.8% | 16.7% → 24.2% | 10.7% → 14.9% |
| Own malware | 2.2% → 15.2% | 40.6% → 44.8% | 10.0% → 8.3% | 39.2% → 66.2% | 3.2% → 16.0% |
| Resides in a treaty country (US extradition treaty) | 87.5% → 87.2% | 20.5% → 27.1% | 14.7% → 19.6% | 53.3% → 64.6% | 76.7% → 81.4% |
| State link on record | 10.9% → 8.7% | 28.1% → 8.3% | 92.5% → 84.2% | 6.8% → 0.0% | 1.6% → 1.0% |

Number of individuals for whom the value is known (first model's attributes → second model's attributes):

| Item | X: extortion without encryption only | R: ransomware | E: espionage | M: stealer or banking trojan, no espionage | O: the rest of covert-only |
|:-----------------------------------|------------------:|--------------:|-------------:|------------------:|------------------:|
| Age, median (years) | 44 → 44 | 93 → 93 | 74 → 74 | 67 → 67 | 291 → 291 |
| FSU nationality or residence | 46 → 46 | 94 → 94 | 116 → 102 | 73 → 73 | 306 → 294 |
| At large | 40 → 40 | 66 → 81 | 49 → 99 | 60 → 66 | 234 → 255 |
| Own malware | 46 → 46 | 96 → 96 | 120 → 120 | 74 → 74 | 313 → 313 |
| Resides in a treaty country (US extradition treaty) | 40 → 39 | 78 → 59 | 68 → 46 | 60 → 48 | 266 → 237 |
| State link on record | 46 → 46 | 96 → 96 | 120 → 120 | 74 → 74 | 313 → 313 |

**(g) Six of the ten differences of Table 4a (R − X, E − O, M − O, R − M, X − O, R − E), redone for the eight items: first model's attributes → second model's attributes (same individuals)**

| Item | Within type: R − X | Within type: E − O | Within type: M − O | Across types: R − M | Across types: X − O | Across types: R − E |
|:-----------------------------------|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| Age, median (years) | +8.5 [+2.5, +12.0]* → +8.5 [+2.5, +12.0]* | +5.0 [+2.0, +7.0]* → +5.0 [+2.0, +7.0]* | -1.0 [-3.0, +2.0] → -1.0 [-3.0, +2.0] | +4.0 [+0.0, +6.5] → +4.0 [+0.0, +6.5] | -5.5 [-9.0, +0.0] → -5.5 [-9.0, +0.0] | -2.0 [-4.0, +1.0] → -2.0 [-4.0, +1.0] |
| FSU nationality or residence | +62.6 pt [+33.2, +80.0]* → +62.6 pt [+33.2, +80.0]* | +9.4 pt [-14.6, +36.9] → +13.6 pt [-13.3, +41.5] | +34.9 pt [+13.5, +53.5]* → +35.1 pt [+13.0, +54.1]* | +14.4 pt [-14.6, +37.6] → +14.4 pt [-14.6, +37.6] | -13.4 pt [-22.9, -3.0]* → -13.2 pt [-22.6, -2.9]* | +39.8 pt [-0.5, +69.9] → +35.8 pt [-5.5, +68.9] |
| At large | +42.0 pt [+4.6, +63.9]* → +49.2 pt [+17.7, +68.3]* | +70.9 pt [+34.0, +84.1]* → +69.9 pt [+51.7, +81.1]* | +6.0 pt [-9.2, +19.8] → +9.3 pt [-8.1, +24.0] | +37.9 pt [+2.3, +60.8]* → +37.5 pt [+10.9, +55.6]* | +1.8 pt [-10.6, +16.1] → -2.4 pt [-15.6, +12.1] | -27.1 pt [-65.0, +12.8] → -23.1 pt [-54.1, +0.2] |
| Solo | -26.1 pt [-40.5, -13.3]* → -28.3 pt [-43.2, -15.4]* | -16.2 pt [-21.8, -10.6]* → -16.5 pt [-22.1, -10.9]* | -13.8 pt [-20.1, -6.2]* → -11.5 pt [-18.6, -2.4]* | -4.1 pt [-10.3, +0.0] → -6.8 pt [-15.2, -1.5]* | +8.2 pt [-5.4, +23.2] → +10.1 pt [-3.8, +25.3] | -1.7 pt [-5.4, +0.0] → -1.7 pt [-5.4, +0.0] |
| Investment markers (at least one) | +33.4 pt [+11.7, +49.1]* → +23.3 pt [-1.8, +44.3] | +20.4 pt [+1.7, +43.6]* → +13.0 pt [-5.7, +29.5] | +31.0 pt [+15.9, +48.7]* → +35.8 pt [+22.5, +51.1]* | +10.0 pt [-13.7, +27.8] → -5.7 pt [-28.4, +11.0] | +7.6 pt [-7.0, +24.5] → +6.8 pt [-9.9, +25.6] | +20.6 pt [-6.2, +40.6] → +17.1 pt [-8.1, +39.7] |
| Own malware | +38.5 pt [+18.8, +52.4]* → +29.6 pt [+3.2, +50.4]* | +6.8 pt [-0.6, +16.8] → -7.6 pt [-15.5, +1.1] | +36.0 pt [+23.2, +51.5]* → +50.2 pt [+36.9, +66.8]* | +1.4 pt [-25.8, +21.8] → -21.4 pt [-48.3, -0.7]* | -1.0 pt [-4.9, +4.7] → -0.8 pt [-12.5, +14.0] | +30.6 pt [+8.8, +45.6]* → +36.5 pt [+13.4, +55.1]* |
| Resides in a treaty country (US extradition treaty) | -67.0 pt [-83.0, -40.0]* → -60.1 pt [-80.7, -25.2]* | -62.0 pt [-75.4, -41.7]* → -61.9 pt [-79.4, -36.5]* | -23.4 pt [-44.2, -0.2]* → -16.9 pt [-39.4, +3.3] | -32.8 pt [-55.2, -6.6]* → -37.5 pt [-63.0, -0.6]* | +10.8 pt [-4.4, +23.7] → +5.7 pt [-9.4, +18.6] | +5.8 pt [-15.8, +31.5] → +7.6 pt [-21.4, +44.0] |
| State link on record | +17.3 pt [-6.7, +35.3] → -0.4 pt [-14.6, +14.1] | +90.9 pt [+76.6, +97.8]* → +83.2 pt [+67.7, +92.9]* | +5.2 pt [-2.4, +14.4] → -1.0 pt [-2.2, +0.0] | +21.4 pt [+6.4, +33.2]* → +8.3 pt [+1.6, +20.0]* | +9.3 pt [-0.1, +21.7] → +7.7 pt [-0.9, +19.4] | -64.4 pt [-86.7, -45.5]* → -75.8 pt [-87.7, -57.6]* |

*Post hoc.* (a) Unit: a mention (one name in one record, in scope). Agreement and Cohen's κ compare the first and second model; for age, nationality and residence the value is compared only where both models give one, and 'presence' compares whether a value is given. 1605 mentions were compared (1376 of them belong to individuals of the main analysis). (c) and (d) rebuild the individuals of the main analysis from the second model's attributes and repeat the comparisons of Tables 2 and 4. Replaced by the second model: age, nationality, residence, custody, accomplices stated, state link and the four investment markers. Kept from the first model: type (overt / covert), case, subtype and group name. Age: if the second model gives no age and the first model has a birth year, age is computed from the birth year, as in the first analysis. Only individuals all of whose in-scope mentions were re-judged by the second model can be rebuilt: 649 of 649 individuals (X 46, R 96, covert-only 507; 0 not covered); the first model's column uses the same individuals, so the two columns differ only in the attributes. Intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204) redrawing all cases of the rebuilt individuals together, as in Table 4a (for the pre-specified comparison, the same way as in Table 2); not corrected for multiple comparisons. \* = the 95% interval of the difference excludes 0. ‡ = whether the 95% interval excludes 0 differs between the two attribute sets (3 of 32 cells). † = the interval collapsed to a single value because one group has 0% (or 100%) in every resample; it carries no information about uncertainty. (e) to (g) repeat the five-group split of Table 4 (X, R, E, M, O): (e) is the agreement per mention within each group, (f) and (g) use the individuals whose in-scope mentions were all re-judged by the second model (the first row of (f); all individuals were re-judged, so the first model's values equal those of Tables 4 and 4a); both models' values are for the same individuals. The second model reads one record at a time. In (g) the intervals redraw all cases together as in Table 4a, and \* is given to each interval separately; the R − X intervals are the same as in (c). No marker is given for a change of status between the two attribute sets in (g). The number of cells where whether the interval excludes 0 changes between the two attribute sets is 7: 3 in (c) (marked ‡) and 5 in (g) (6 pairs × 8 items = 48 cells), one of them in both (R − X, investment markers); X − covert-only, at large (in (c); the interval excludes 0 only with the second model's attributes); R − X, investment markers (in (c) and (g); the interval excludes 0 only with the first model's attributes); X − covert-only, own malware (in (c); the interval excludes 0 only with the first model's attributes); E − O, investment markers (in (g); the interval excludes 0 only with the first model's attributes); M − O, residence in a treaty country (in (g); the interval excludes 0 only with the first model's attributes); R − M, solo (in (g); the interval excludes 0 only with the second model's attributes) (solo is not read for the pairs that include R); R − M, own malware (in (g); the interval excludes 0 only with the second model's attributes). (f) The numbers of individuals with a known value are given below its table. 

```{=latex}
\end{landscape}
```

```{=latex}
\begin{landscape}\footnotesize
```

**Table B15. Attributes by subtype (post hoc)**

| Subtype | Set | Individuals (cases) | Age, median (years) | FSU nationality or residence | At large | Solo | Investment markers (at least one) | Own malware | Resides in a treaty country (US extradition treaty) | State link on record |
|:-----------------------------|:------------------|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| ransomware | all individuals with the subtype | 96 (39) | 35.0 [33.0, 37.0] | 69.1% [41.5%, 85.3%] | 54.5% [19.4%, 73.7%] | 0.0% [0.0%, 0.0%]† | 57.3% [41.5%, 66.9%] | 40.6% [21.0%, 54.4%] | 20.5% [9.7%, 43.8%] | 28.1% [7.1%, 43.8%] |
| ransomware | overt-only individuals | 47 (28) | 34.0 [31.0, 36.0] | 53.3% [28.0%, 75.0%] | 22.6% [3.4%, 40.0%] | 0.0% [0.0%, 0.0%]† | 42.6% [22.9%, 59.6%] | 23.4% [9.4%, 37.2%] | 43.8% [23.3%, 66.7%] | 14.9% [1.8%, 31.7%] |
| extortion without encryption | all individuals with the subtype | 47 (37) | 27.0 [23.5, 33.0] | 8.5% [1.8%, 17.8%] | 12.2% [2.4%, 25.0%] | 25.5% [12.8%, 39.5%] | 25.5% [12.1%, 41.2%] | 2.1% [0.0%, 7.1%] | 85.4% [71.4%, 97.0%] | 10.6% [1.9%, 22.9%] |
| extortion without encryption | overt-only individuals | 31 (25) | 26.5 [24.0, 34.0] | 9.7% [0.0%, 23.1%] | 3.4% [0.0%, 11.5%] | 29.0% [13.5%, 48.3%] | 19.4% [4.3%, 37.5%] | 0.0% [0.0%, 0.0%]† | 96.2% [86.4%, 100.0%] | 0.0% [0.0%, 0.0%]† |
| espionage | all individuals with the subtype | 128 (31) | 36.0 [34.0, 37.0] | 28.2% [5.4%, 54.9%] | 81.8% [52.4%, 93.1%] | 1.6% [0.0%, 5.0%] | 39.1% [21.8%, 60.8%] | 11.7% [4.8%, 22.2%] | 14.7% [3.8%, 32.8%] | 93.0% [80.2%, 99.2%] |
| espionage | covert-only individuals | 120 (26) | 37.0 [34.5, 38.0] | 29.3% [5.1%, 57.6%] | 81.6% [45.5%, 93.5%] | 1.7% [0.0%, 5.3%] | 36.7% [19.0%, 58.9%] | 10.0% [3.0%, 19.7%] | 14.7% [2.9%, 34.8%] | 92.5% [78.6%, 99.1%] |
| bank_trojan | all individuals with the subtype | 47 (13) | 34.0 [29.0, 38.0] | 89.4% [61.9%, 97.1%] | 45.7% [7.7%, 58.9%] | 0.0% [0.0%, 0.0%]† | 44.7% [31.8%, 66.7%] | 40.4% [25.0%, 61.9%] | 14.3% [5.1%, 50.0%] | 38.3% [0.0%, 64.3%] |
| bank_trojan | covert-only individuals | 31 (12) | 31.0 [28.0, 35.5] | 83.9% [57.1%, 95.2%] | 29.2% [0.0%, 46.7%] | 0.0% [0.0%, 0.0%]† | 32.3% [15.4%, 64.3%] | 25.8% [10.3%, 57.6%] | 19.2% [5.3%, 54.5%] | 16.1% [0.0%, 40.0%] |
| stealer | all individuals with the subtype | 71 (30) | 33.5 [28.0, 34.0] | 58.6% [26.9%, 80.6%] | 41.9% [2.5%, 67.4%] | 4.2% [0.0%, 11.8%] | 64.8% [46.0%, 76.0%] | 56.3% [37.0%, 68.8%] | 45.2% [20.2%, 83.7%] | 12.7% [0.0%, 26.3%] |
| stealer | covert-only individuals | 45 (27) | 30.5 [27.0, 34.0] | 36.4% [16.9%, 60.5%] | 7.9% [0.0%, 20.5%] | 6.7% [0.0%, 16.7%] | 55.6% [37.5%, 71.2%] | 46.7% [30.3%, 62.5%] | 77.8% [55.0%, 91.9%] | 0.0% [0.0%, 0.0%]† |
| access_broker | all individuals with the subtype | 36 (26) | 35.0 [29.0, 38.0] | 55.6% [32.4%, 75.8%] | 16.0% [3.4%, 33.3%] | 16.7% [5.4%, 32.0%] | 38.9% [20.0%, 59.4%] | 19.4% [5.7%, 34.8%] | 53.8% [29.2%, 75.0%] | 2.8% [0.0%, 10.5%] |
| access_broker | covert-only individuals | 33 (24) | 34.0 [29.0, 37.0] | 51.5% [28.3%, 72.7%] | 13.6% [0.0%, 31.2%] | 18.2% [6.1%, 35.5%] | 33.3% [12.9%, 55.6%] | 15.2% [2.3%, 31.2%] | 58.3% [31.8%, 80.0%] | 3.0% [0.0%, 11.5%] |
| market_admin | all individuals with the subtype | 40 (29) | 30.0 [28.0, 33.0] | 41.0% [21.6%, 62.8%] | 12.5% [2.9%, 25.0%] | 0.0% [0.0%, 0.0%]† | 10.0% [0.0%, 20.0%] | 10.0% [0.0%, 20.0%] | 51.6% [28.1%, 71.4%] | 2.5% [0.0%, 9.1%] |
| market_admin | covert-only individuals | 40 (29) | 30.0 [28.0, 33.0] | 41.0% [21.6%, 62.8%] | 12.5% [2.9%, 25.0%] | 0.0% [0.0%, 0.0%]† | 10.0% [0.0%, 20.0%] | 10.0% [0.0%, 20.0%] | 51.6% [28.1%, 71.4%] | 2.5% [0.0%, 9.1%] |
| skimming | all individuals with the subtype | 5 (4) | 33.0 [29.5, 40.0] | 0.0% [0.0%, 0.0%]† | 0.0% [0.0%, 0.0%]† | 0.0% [0.0%, 0.0%]† | 20.0% [0.0%, 100.0%] | 20.0% [0.0%, 100.0%] | 100.0% [100.0%, 100.0%]† | 0.0% [0.0%, 0.0%]† |
| skimming | covert-only individuals | 5 (4) | 33.0 [29.5, 40.0] | 0.0% [0.0%, 0.0%]† | 0.0% [0.0%, 0.0%]† | 0.0% [0.0%, 0.0%]† | 20.0% [0.0%, 100.0%] | 20.0% [0.0%, 100.0%] | 100.0% [100.0%, 100.0%]† | 0.0% [0.0%, 0.0%]† |
| card | all individuals with the subtype | 77 (48) | 31.0 [29.0, 33.0] | 25.0% [11.5%, 40.3%] | 6.0% [0.0%, 14.0%] | 11.7% [4.9%, 20.7%] | 10.4% [2.8%, 20.0%] | 3.9% [0.0%, 8.5%] | 78.0% [61.0%, 92.0%] | 1.3% [0.0%, 4.6%] |
| card | covert-only individuals | 73 (46) | 31.0 [29.0, 33.0] | 23.6% [9.8%, 38.7%] | 6.2% [0.0%, 14.5%] | 11.0% [4.1%, 19.6%] | 11.0% [3.0%, 20.9%] | 4.1% [0.0%, 9.1%] | 78.9% [62.2%, 92.5%] | 1.4% [0.0%, 4.8%] |
| db_sale | all individuals with the subtype | 52 (25) | 30.0 [26.0, 34.0] | 13.5% [3.7%, 34.1%] | 47.5% [4.5%, 74.2%] | 3.8% [0.0%, 12.1%] | 11.5% [1.6%, 32.0%] | 5.8% [0.0%, 18.9%] | 54.8% [26.8%, 85.7%] | 40.4% [2.3%, 72.0%] |
| db_sale | covert-only individuals | 46 (22) | 33.0 [29.0, 36.0] | 15.2% [4.1%, 40.9%] | 50.0% [5.3%, 76.7%] | 4.3% [0.0%, 14.6%] | 10.9% [0.0%, 32.0%] | 4.3% [0.0%, 17.6%] | 50.0% [20.7%, 82.8%] | 41.3% [0.0%, 73.3%] |
| other_covert | all individuals with the subtype | 215 (128) | 32.0 [30.0, 33.0] | 13.4% [5.7%, 22.7%] | 16.7% [8.3%, 25.5%] | 20.9% [14.8%, 28.2%] | 24.7% [16.4%, 32.9%] | 4.2% [1.4%, 7.5%] | 75.3% [64.9%, 85.2%] | 8.4% [3.8%, 13.9%] |
| other_covert | covert-only individuals | 200 (120) | 32.0 [30.0, 33.0] | 13.4% [5.4%, 22.8%] | 15.6% [7.2%, 24.8%] | 21.5% [14.9%, 28.9%] | 22.0% [13.3%, 30.5%] | 4.0% [1.2%, 7.2%] | 78.1% [67.3%, 88.0%] | 6.5% [2.3%, 11.4%] |

Number of individuals for whom the value is known (denominators):

| Subtype | Set | Age, median (years) | FSU nationality or residence | At large | Solo | Investment markers (at least one) | Own malware | Resides in a treaty country (US extradition treaty) | State link on record |
|:-----------------------------|:------------------|------------------:|------------------:|---------:|------:|------------------:|------------:|------------------:|------------------:|
| ransomware | all individuals with the subtype | 93 | 94 | 66 | 96 | 96 | 96 | 78 | 96 |
| ransomware | overt-only individuals | 45 | 45 | 31 | 47 | 47 | 47 | 32 | 47 |
| extortion without encryption | all individuals with the subtype | 45 | 47 | 41 | 47 | 47 | 47 | 41 | 47 |
| extortion without encryption | overt-only individuals | 30 | 31 | 29 | 31 | 31 | 31 | 26 | 31 |
| espionage | all individuals with the subtype | 81 | 124 | 55 | 128 | 128 | 128 | 75 | 128 |
| espionage | covert-only individuals | 74 | 116 | 49 | 120 | 120 | 120 | 68 | 120 |
| bank_trojan | all individuals with the subtype | 43 | 47 | 35 | 47 | 47 | 47 | 42 | 47 |
| bank_trojan | covert-only individuals | 27 | 31 | 24 | 31 | 31 | 31 | 26 | 31 |
| stealer | all individuals with the subtype | 68 | 70 | 62 | 71 | 71 | 71 | 62 | 71 |
| stealer | covert-only individuals | 42 | 44 | 38 | 45 | 45 | 45 | 36 | 45 |
| access_broker | all individuals with the subtype | 36 | 36 | 25 | 36 | 36 | 36 | 26 | 36 |
| access_broker | covert-only individuals | 33 | 33 | 22 | 33 | 33 | 33 | 24 | 33 |
| market_admin | all individuals with the subtype | 37 | 39 | 32 | 40 | 40 | 40 | 31 | 40 |
| market_admin | covert-only individuals | 37 | 39 | 32 | 40 | 40 | 40 | 31 | 40 |
| skimming | all individuals with the subtype | 5 | 4 | 5 | 5 | 5 | 5 | 4 | 5 |
| skimming | covert-only individuals | 5 | 4 | 5 | 5 | 5 | 5 | 4 | 5 |
| card | all individuals with the subtype | 70 | 76 | 67 | 77 | 77 | 77 | 59 | 77 |
| card | covert-only individuals | 67 | 72 | 65 | 73 | 73 | 73 | 57 | 73 |
| db_sale | all individuals with the subtype | 43 | 52 | 40 | 52 | 52 | 52 | 42 | 52 |
| db_sale | covert-only individuals | 37 | 46 | 36 | 46 | 46 | 46 | 36 | 46 |
| other_covert | all individuals with the subtype | 200 | 209 | 156 | 215 | 215 | 215 | 198 | 215 |
| other_covert | covert-only individuals | 185 | 194 | 147 | 200 | 200 | 200 | 183 | 200 |

*Post hoc* (n = 649 individuals; 312 cases). Eleven subtypes: two overt (ransomware; extortion without encryption) and nine covert, assigned by the order of rules in the codebook (an individual can carry several subtypes, so the rows overlap). For each subtype two sets are shown: all individuals with that conduct (including dual-type individuals) and the individuals with no conduct of the other type (overt-only for the overt subtypes, covert-only for the covert subtypes). The overt-only rows therefore differ in size from X and R of Table 4, which include dual-type individuals. Age is the median over individuals with an age on record: the stated age, or the age computed from the date of birth, at the first in-scope record. 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). Not corrected for multiple comparisons. † = the interval collapsed to a single value because one group has 0% (or 100%) in every resample; it carries no information about uncertainty. Subtypes with few individuals (skimming: 5) yield very wide intervals.

```{=latex}
\end{landscape}
```

```{=latex}
\begin{landscape}\footnotesize
```

**Table B16. Differences within and across types in two conditions (post hoc)**

**Excluding the largest case**: X 46, R 71, E 120, M 71, O 313 individuals; 311 cases.

| Item | R − X | E − O | M − O | R − M | X − O | R − E |
|:-----------------------------------|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| Age, median (years) | +7.5 [+2.0, +11.0]* | +5.0 [+2.5, +7.0]* | -1.0 [-4.0, +2.0] | +3.0 [+0.0, +6.0] | -5.5 [-9.0, +0.0] | -3.0 [-5.0, +0.0] |
| FSU nationality or residence | +51.4 pt [+27.7, +71.6]* | +9.4 pt [-14.6, +36.9] | +32.9 pt [+11.4, +51.6]* | +5.1 pt [-20.7, +32.5] | -13.4 pt [-23.3, -2.8]* | +28.7 pt [-7.5, +60.0] |
| At large | +27.9 pt [-2.7, +53.0] | +70.9 pt [+35.2, +83.7]* | +6.0 pt [-10.0, +20.5] | +23.8 pt [-3.6, +48.5] | +1.8 pt [-10.7, +16.2] | -41.2 pt [-71.2, -1.3]* |
| Solo | -26.1 pt [-41.5, -12.9]* | -16.2 pt [-22.1, -10.4]* | -13.7 pt [-20.3, -5.8]* | -4.2 pt [-10.9, +0.0] | +8.2 pt [-5.8, +24.3] | -1.7 pt [-5.6, +0.0] |
| Investment markers (at least one) | +28.2 pt [+7.5, +46.1]* | +20.4 pt [+1.2, +44.5]* | +33.0 pt [+18.0, +51.1]* | +2.8 pt [-21.2, +20.6] | +7.6 pt [-7.4, +25.0] | +15.4 pt [-12.8, +36.4] |
| Own malware | +28.8 pt [+14.8, +40.8]* | +6.8 pt [-0.2, +16.8] | +37.7 pt [+23.1, +55.1]* | -9.9 pt [-32.7, +8.8] | -1.0 pt [-4.9, +4.6] | +21.0 pt [+5.2, +35.1]* |
| Resides in a treaty country (US extradition treaty) | -59.2 pt [-78.9, -34.1]* | -62.0 pt [-75.7, -42.9]* | -20.6 pt [-42.5, +4.9] | -27.8 pt [-55.3, -2.0]* | +10.8 pt [-4.8, +23.9] | +13.6 pt [-11.4, +37.9] |
| State link on record | +7.4 pt [-10.6, +28.0] | +90.9 pt [+77.8, +97.5]* | +1.2 pt [-3.3, +6.3] | +15.5 pt [+4.1, +31.1]* | +9.3 pt [-0.2, +21.5] | -74.2 pt [-89.8, -52.6]* |

**US DOJ records only**: X 46, R 55, E 117, M 73, O 305 individuals; 304 cases.

| Item | R − X | E − O | M − O | R − M | X − O | R − E |
|:-----------------------------------|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| Age, median (years) | +8.0 [+2.0, +12.0]* | +5.0 [+2.0, +7.0]* | -1.0 [-4.0, +2.0] | +3.5 [-0.5, +7.0] | -5.5 [-8.5, +0.0] | -2.5 [-6.0, +1.0] |
| FSU nationality or residence | +50.9 pt [+23.8, +73.0]* | +11.3 pt [-12.2, +39.3] | +38.2 pt [+17.0, +56.0]* | +0.5 pt [-29.5, +27.4] | -12.3 pt [-21.4, -2.2]* | +27.3 pt [-10.2, +60.6] |
| At large | +6.9 pt [-14.5, +26.1] | +71.3 pt [+34.4, +83.8]* | +7.7 pt [-8.7, +21.6] | +1.4 pt [-20.8, +23.5] | +2.2 pt [-10.6, +16.8] | -62.2 pt [-83.9, -24.2]* |
| Solo | -26.1 pt [-41.9, -13.9]* | -16.7 pt [-22.5, -10.9]* | -14.3 pt [-21.4, -6.7]* | -4.1 pt [-10.2, +0.0] | +7.7 pt [-6.1, +23.4] | -1.7 pt [-5.4, +0.0] |
| Investment markers (at least one) | +27.0 pt [+5.7, +45.0]* | +20.9 pt [+1.5, +45.0]* | +31.2 pt [+16.3, +48.7]* | +3.0 pt [-17.5, +20.8] | +7.2 pt [-8.3, +25.4] | +13.3 pt [-11.4, +35.7] |
| Own malware | +23.3 pt [+10.3, +36.2]* | +7.0 pt [-0.3, +17.5] | +36.4 pt [+23.1, +51.7]* | -14.3 pt [-36.1, +5.1] | -1.1 pt [-5.0, +4.5] | +15.2 pt [-0.3, +30.2] |
| Resides in a treaty country (US extradition treaty) | -44.6 pt [-68.4, -17.0]* | -63.2 pt [-77.5, -43.1]* | -20.9 pt [-42.4, +2.3] | -14.3 pt [-45.2, +18.4] | +9.4 pt [-5.7, +22.6] | +27.9 pt [+1.2, +55.7]* |
| State link on record | -9.1 pt [-21.4, +1.1] | +91.3 pt [+78.4, +98.1]* | -1.0 pt [-2.6, +0.0] | +1.8 pt [+0.0, +6.8] | +9.9 pt [+0.6, +21.7]* | -90.5 pt [-97.9, -76.6]* |

*Post hoc.* Six of the ten differences of Table 4a (R − X, E − O, M − O, R − M, X − O, R − E) after removing the largest case (the case with the most individuals in the main comparison, defined in the note to Table 1), and using US DOJ records only (types and attributes re-assigned from DOJ records alone). Age is the median over individuals with an age on record: the stated age, or the age computed from the date of birth, at the first in-scope record. 95% intervals: percentile intervals from a case-level bootstrap redrawing all cases of the condition together (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). Not corrected for multiple comparisons. \* = the 95% interval of the difference excludes 0. 

```{=latex}
\end{landscape}
```

```{=latex}
\begin{landscape}\footnotesize
```

**Table B17. Differences from covert-only under nine conditions, and dependence on a few cases (post hoc)**

**(a) X − covert-only under the nine conditions of Table 4b**

| Condition | Covert-only (n) | X (n) | X − covert-only: Age, median (years) | X − covert-only: FSU nationality or residence | X − covert-only: At large | X − covert-only: Own malware | X − covert-only: Resides in a treaty country (US extradition treaty) |
|:-----------------------------------|----------------:|------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| Main analysis | 507 | 46 | -6.5 [-9.0, -0.5]* | -20.8 pt [-32.7, -8.3]* | -9.4 pt [-21.9, +5.3] | -7.9 pt [-12.6, -1.9]* | +25.1 pt [+9.8, +38.5]* |
| Excluding the largest case | 504 | 46 | -6.5 [-10.0, -0.5]* | -20.3 pt [-31.9, -7.6]* | -9.4 pt [-22.7, +5.2] | -7.9 pt [-12.9, -1.4]* | +24.6 pt [+9.1, +38.1]* |
| Excluding the five cases with the most R individuals | 487 | 46 | -6.5 [-9.5, -1.5]* | -18.1 pt [-30.4, -5.7]* | -8.8 pt [-21.9, +5.9] | -8.1 pt [-12.9, -1.9]* | +22.6 pt [+6.7, +35.8]* |
| US DOJ records only | 495 | 46 | -5.5 [-9.0, -0.5]* | -20.6 pt [-32.3, -8.9]* | -9.4 pt [-22.1, +5.4] | -8.1 pt [-13.2, -2.0]* | +23.5 pt [+7.4, +36.8]* |
| In custody only | 268 | 35 | -5.0 [-7.5, +4.0] | -14.6 pt [-24.0, -3.8]* | +0.0 pt [+0.0, +0.0]† | -8.7 pt [-15.3, -0.3]* | +16.8 pt [+11.0, +23.0]* |
| First record in 2020 or earlier | 294 | 22 | -3.0 [-7.0, +2.5] | -23.2 pt [-38.2, -7.0]* | -0.9 pt [-18.4, +21.2] | -11.6 pt [-16.3, -7.3]* | +9.0 pt [-17.8, +31.1] |
| First record in 2021 or later | 213 | 24 | -10.5 [-14.0, +1.0] | -18.2 pt [-33.0, -1.3]* | -18.4 pt [-36.0, +1.6] | -3.8 pt [-11.6, +7.7] | +41.2 pt [+27.3, +54.0]* |
| Individuals on whom both models agree about the extortion type | 507 | 29 | -5.0 [-9.5, +1.0] | -23.8 pt [-35.2, -11.6]* | -4.5 pt [-24.6, +18.0] | -10.1 pt [-13.6, -6.9]* | +22.7 pt [+2.6, +40.0]* |
| R = individuals either model labels ransomware | 507 | 34 | -6.0 [-9.0, +1.0] | -24.3 pt [-35.8, -13.0]* | -7.6 pt [-24.9, +12.2] | -10.1 pt [-13.5, -7.1]* | +25.1 pt [+6.9, +40.5]* |

**(b) R − covert-only under the nine conditions**

| Condition | Covert-only (n) | R (n) | R − covert-only: Age, median (years) | R − covert-only: FSU nationality or residence | R − covert-only: At large | R − covert-only: Own malware | R − covert-only: Resides in a treaty country (US extradition treaty) |
|:-----------------------------------|----------------:|------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| Main analysis | 507 | 96 | +2.0 [+0.0, +4.0] | +41.9 pt [+14.3, +59.5]* | +32.7 pt [-3.2, +54.5] | +30.6 pt [+10.5, +44.5]* | -41.9 pt [-55.7, -18.6]* |
| Excluding the largest case | 504 | 71 | +1.0 [-0.5, +3.5] | +31.1 pt [+9.1, +51.9]* | +18.6 pt [-10.6, +41.7] | +20.9 pt [+7.4, +33.4]* | -34.6 pt [-51.2, -12.6]* |
| Excluding the five cases with the most R individuals | 487 | 46 | +1.0 [-3.0, +4.0] | +20.8 pt [-0.3, +42.3] | -7.5 pt [-23.9, +9.9] | +15.8 pt [+2.6, +31.2]* | -18.2 pt [-41.9, +7.5] |
| US DOJ records only | 495 | 55 | +2.5 [-1.5, +5.0] | +30.3 pt [+3.2, +51.6]* | -2.5 pt [-22.8, +15.6] | +15.2 pt [+2.3, +28.5]* | -21.1 pt [-43.3, +5.9] |
| In custody only | 268 | 30 | +2.5 [-2.5, +7.0] | +43.0 pt [+18.0, +66.0]* | +0.0 pt [+0.0, +0.0]† | +8.4 pt [-7.2, +25.3] | -4.2 pt [-25.4, +13.6] |
| First record in 2020 or earlier | 294 | 18 | +2.0 [-4.0, +5.0] | +0.0 pt [-23.6, +35.8] | +12.4 pt [-24.8, +53.5] | +10.7 pt [-12.3, +43.7] | -35.3 pt [-63.4, +6.3] |
| First record in 2021 or later | 213 | 78 | +0.0 [-2.5, +3.0] | +52.4 pt [+25.1, +67.5]* | +34.5 pt [-7.9, +59.0] | +36.9 pt [+15.5, +50.1]* | -40.8 pt [-57.0, -12.6]* |
| Individuals on whom both models agree about the extortion type | 507 | 76 | +1.0 [-1.0, +4.0] | +36.7 pt [+10.2, +56.2]* | +19.0 pt [-9.2, +41.2] | +24.2 pt [+9.0, +35.8]* | -36.2 pt [-52.2, -13.8]* |
| R = individuals either model labels ransomware | 507 | 108 | +1.0 [-1.0, +4.0] | +35.9 pt [+10.3, +53.6]* | +25.6 pt [-5.9, +47.2] | +27.0 pt [+8.5, +40.8]* | -35.7 pt [-50.2, -11.5]* |

**(c) Leaving out one case at a time (312 analyses): range of the difference**

| Difference | Item | Main analysis | Range over all 312 analyses | Range over the 39 analyses that remove a case with R individuals |
|:----------------|:------------------|--------------:|------------------:|------------------:|
| R − covert-only | Age, median (years) | +2.0 | +1.0 to +3.0 | +1.0 to +2.0 |
| R − covert-only | FSU nationality or residence | +41.9 pt | +31.1 pt to +45.7 pt | +31.1 pt to +45.7 pt |
| R − covert-only | Resides in a treaty country (US extradition treaty) | -41.9 pt | -45.1 pt to -34.6 pt | -45.1 pt to -34.6 pt |
| R − X | Age, median (years) | +8.5 | +7.5 to +9.0 | +7.5 to +8.5 |
| R − X | FSU nationality or residence | +62.6 pt | +51.4 pt to +66.5 pt | +51.4 pt to +66.5 pt |
| R − X | Resides in a treaty country (US extradition treaty) | -67.0 pt | -71.6 pt to -59.2 pt | -70.2 pt to -59.2 pt |

**(d) Intervals resampling cases (312) or clusters of cases that share a group name (281)**

| Item | R − X, cases | R − X, clusters | X − covert-only, cases | X − covert-only, clusters | R − covert-only, cases | R − covert-only, clusters |
|:-----------------------------------|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| Age, median (years) | +8.5 [+2.5, +12.0]* | +8.5 [+3.0, +12.0]* | -6.5 [-9.0, -0.5]* | -6.5 [-9.0, -1.0]* | +2.0 [+0.0, +4.0] | +2.0 [-1.0, +4.5] |
| FSU nationality or residence | +62.6 pt [+33.2, +80.0]* | +62.6 pt [+18.8, +82.1]* | -20.8 pt [-32.7, -8.3]* | -20.8 pt [-33.6, -7.8]* | +41.9 pt [+14.3, +59.5]* | +41.9 pt [-0.1, +61.2] |
| At large | +42.0 pt [+4.6, +63.9]* | +42.0 pt [-2.2, +62.4] | -9.4 pt [-21.9, +5.3] | -9.4 pt [-22.4, +6.2] | +32.7 pt [-3.2, +54.5] | +32.7 pt [-9.5, +53.2] |
| Own malware | +38.5 pt [+18.8, +52.4]* | +38.5 pt [+16.3, +51.1]* | -7.9 pt [-12.6, -1.9]* | -7.9 pt [-13.0, -2.1]* | +30.6 pt [+10.5, +44.5]* | +30.6 pt [+8.5, +42.6]* |
| Resides in a treaty country (US extradition treaty) | -67.0 pt [-83.0, -40.0]* | -67.0 pt [-82.5, -36.3]* | +25.1 pt [+9.8, +38.5]* | +25.1 pt [+8.5, +39.3]* | -41.9 pt [-55.7, -18.6]* | -41.9 pt [-55.9, -14.2]* |

**(e) R after removing the individuals who carry the group names of the largest case (point estimates)**

| R group | Removed | Individuals (cases) | Age, median (years) | FSU nationality or residence | At large | Own malware | Resides in a treaty country (US extradition treaty) |
|:-----------------------------------|:------------------|------------------:|------------------:|------------------:|---------:|------------:|------------------:|
| R, all individuals (main) | — | 96 (39) | 35.0 | 69.1% | 54.5% | 40.6% | 20.5% |
| R without individuals carrying the two group names on most individuals | 2 names; 30 individuals removed | 66 (38) | 34.0 | 54.7% | 33.3% | 30.3% | 31.2% |
| R without individuals carrying all group names on 10 or more individuals | 4 names; 32 individuals removed | 64 (36) | 34.0 | 53.2% | 35.0% | 29.7% | 30.4% |
| R without individuals carrying all group names on record in the largest case | 7 names; 37 individuals removed | 59 (32) | 34.0 | 50.0% | 33.3% | 28.8% | 31.8% |

Group names on record in the largest case (individuals): Trickbot (25), Trickbot Group (19), Wizard Spider (15), Conti (11), Ryuk (7), Qakbot (2), Dyre (1).

*Post hoc.* (a), (b) Same conditions as Table 4b. The largest case is the case with the most individuals in the main comparison (defined in the note to Table 1). 'Excluding the five cases with the most R individuals' removes the five cases that contain the most R individuals (50 of the 96); the main-analysis, largest-case and DOJ-only rows redraw all cases of the condition together, like the other rows. Years or percentage points (pt). 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). (c) The range runs over the 312 analyses that each remove one case; the last column keeps the 39 analyses that remove a case containing at least one R individual. Both are ranges of point estimates, not intervals. (d) A cluster joins cases that share a group name (case-insensitive, whole-word containment); resampling clusters instead of cases keeps cases of one organisation together. (e) Individuals are removed when a group name on record for them (in any record) is one of the stated names of the largest case; no intervals are given. Not corrected for multiple comparisons. \* = the 95% interval of the difference excludes 0. † = the interval collapsed to a single value because one group has 0% (or 100%) in every resample; it carries no information about uncertainty. 

```{=latex}
\end{landscape}
```

```{=latex}
\begin{landscape}\footnotesize
```

**Table B18. Supporting tables for Table 4 and its notes (post hoc)**

**(a) How names appear: sources of records and custody**

| Group | Individuals | With a US DOJ record | US DOJ records only | With a sanctions or non-US record | Custody not stated | Custody stated | At large |
|:-----------------------|------------:|------------------:|------------------:|------------------:|------------------:|---------------:|---------:|
| X | 46 | 46 | 45 | 1 | 6 | 40 | 5 |
| R | 96 | 61 | 38 | 58 | 30 | 66 | 36 |
| Covert-only | 507 | 490 | 452 | 55 | 164 | 343 | 75 |
| E (within covert-only) | 120 | 116 | 84 | 36 | 71 | 49 | 40 |
| M (within covert-only) | 74 | 69 | 65 | 9 | 14 | 60 | 10 |
| O (within covert-only) | 313 | 305 | 303 | 10 | 79 | 234 | 25 |

Source of records for the at-large individuals:

| Group | At large | US DOJ records only | US DOJ and a sanctions or non-US record | Sanctions or non-US record, no US DOJ record |
|:-----------------------|---------:|------------------:|------------------:|------------------:|
| X | 5 | 4 | 1 | 0 |
| R | 36 | 1 | 12 | 23 |
| Covert-only | 75 | 58 | 16 | 1 |
| E (within covert-only) | 40 | 26 | 14 | 0 |
| M (within covert-only) | 10 | 10 | 0 | 0 |
| O (within covert-only) | 25 | 22 | 2 | 1 |

Age of X by country of residence (24 of the 46 X individuals reside in the US, 16 outside it; 6 have no residence on record):

| Group | Individuals | With an age | Age, median [95% interval] |
| :--- | ---: | ---: | ---: |
| X, residing in the US | 24 | 24 | 29.5 [25.0, 41.0] |
| Covert-only, residing in the US | 173 | 170 | 31.0 [29.0, 33.0] |
| X, residing outside the US | 16 | 15 | 23.0 [22.0, 29.0] |
| Covert-only, residing outside the US | 221 | 199 | 33.0 [31.0, 34.0] |

| Difference (years) | Interval redrawing all 312 cases | Interval redrawing the cases of X and covert-only only |
|:-----------------------------------|------------------:|------------------:|
| X − covert-only, residing in the US | -1.5 [-7.0, +9.5] | -1.5 [-7.0, +10.0] |
| X − covert-only, residing outside the US | -10.0 [-12.0, -3.5]* | -10.0 [-12.0, -4.0]* |

The nationality is missing for 26 of the 46 X individuals.

Stage of the individual's most advanced record, by group:

| Group | Individuals | Sanction only | Warrant only | Charged | Guilty plea or conviction | Sentenced |
|:------|------------:|--------------:|-------------:|--------:|------------------:|----------:|
| X | 46 | 0 | 0 | 18 | 10 | 18 |
| R | 96 | 11 | 22 | 38 | 6 | 19 |
| E | 120 | 4 | 0 | 109 | 1 | 6 |
| M | 74 | 5 | 0 | 28 | 5 | 36 |
| O | 313 | 6 | 1 | 132 | 26 | 148 |

**(b) Language sphere and treaty country**

| Language sphere | Individuals | Residence in a treaty country | Residence in a country without a treaty |
|:-----------------|------------:|------------------:|------------------:|
| English-speaking | 217 | 216 | 1 |
| FSU | 153 | 12 | 141 |
| Other | 142 | 69 | 73 |

In the English-speaking and FSU groups together (370 individuals) the language sphere alone fixes the treaty status for 357 (English-speaking with a treaty plus FSU without). Within the FSU individuals:

| Group | Individuals (cases) | Treaty status known | Residence in a treaty country [95% interval] |
|:------------|------------------:|------------------:|------------------:|
| X | 3 (3) | 0 | — |
| R | 65 (20) | 53 | 9.4% [3.3%, 29.4%] |
| Covert-only | 135 (55) | 100 | 7.0% [1.9%, 14.8%] |

| Difference | Treaty country |
| :--- | ---: |
| R − X | — |
| X − covert-only | — |
| R − covert-only | +2.4 pt [-6.9, +21.7] |

**(c) Age at the start of the conduct**

| Group | Individuals (cases) | With an age and a start year | Age at the start of the conduct, median [95% interval] | Years from the start of the conduct to the first in-scope record, median [95% interval] |
|:------------|------------------:|------------------:|------------------:|------------------:|
| X | 46 (36) | 32 | 21.5 [20.0, 25.0] | 3.0 [2.0, 4.0] |
| R | 96 (39) | 78 | 31.0 [28.0, 32.0] | 4.0 [3.0, 4.0] |
| Covert-only | 507 (249) | 303 | 27.0 [25.0, 28.0] | 5.0 [4.0, 5.0] |

| Difference | Age at the start of the conduct (years) | Years from the start to the record |
|:----------------|------------------:|------------------:|
| R − X | +9.5 [+5.0, +12.0]* | +1.0 [+0.0, +2.0] |
| X − covert-only | -5.5 [-7.0, -1.5]* | -2.0 [-3.0, -1.0]* |
| R − covert-only | +4.0 [+1.0, +6.0]* | -1.0 [-2.0, +0.0] |

Source of the age:

| Group | Individuals | With an age | Stated age | Computed from the date of birth | With an age and a start year | …of whom computed from the date of birth |
|:------------|------------:|------------:|-----------:|------------------:|------------------:|------------------:|
| X | 46 | 44 | 44 | 0 | 32 | 0 |
| R | 96 | 93 | 50 | 43 | 78 | 37 |
| Covert-only | 507 | 432 | 401 | 31 | 303 | 24 |

**(d) Own malware and the develop role**

| Group | Individuals | With the develop role | With the own-malware marker | …of whom with the develop role | Develop role, no marker | Marker, no develop role |
|:------------|------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| X | 46 | 1 | 1 | 1 | 0 | 0 |
| R | 96 | 43 | 39 | 39 | 4 | 0 |
| Covert-only | 507 | 52 | 51 | 47 | 5 | 4 |

**(e) Solo and group names**

| Group | Individuals | With a group name on record | Without a group name |
|:-----------------------|------------:|------------------:|------------------:|
| X | 46 | 14 | 32 |
| R | 96 | 83 | 13 |
| Covert-only | 507 | 259 | 248 |
| E (within covert-only) | 120 | 112 | 8 |

Solo, X against O (interval redrawing all 312 cases):

| Group | Individuals (cases) | Solo [95% interval] | Solo, reference definition [95% interval] |
|:------|------------------:|------------------:|------------------:|
| X | 46 (36) | 26.1% [13.2%, 40.5%] | 37.0% [22.0%, 54.1%] |
| O | 313 (194) | 17.9% [13.2%, 23.0%] | 28.4% [22.6%, 35.2%] |
| X − O |  | +8.2 pt [-5.4, +23.2] | +8.5 pt [-7.8, +26.2] |

Of the 13 R individuals without a group name, 6 are not solo under the reference definition (a co-defendant is named in the same record, or an unnamed co-defendant is mentioned), and 7 are solo under it (7.3% of R).

**(f) Extortion type (X or R): first model (rows) by second model (columns), individuals with overt conduct**

|  | Second: R | Second: X | Second: other overt | Second: no overt conduct | Second: not found | Total |
|:-----------------------------------|----------:|----------:|------------------:|------------------:|------------------:|------:|
| First model: R (ransomware) | 76 | 0 | 0 | 19 | 1 | 96 |
| First model: X (extortion without encryption only) | 12 | 29 | 0 | 0 | 5 | 46 |

Agreement 73.9% over the 142 individuals (κ 0.494); 89.7% over the 117 individuals whom both models read as X or R (κ 0.758).

**(g) Individuals carrying the flags of two checks**

| Group | Individuals | Youth-collective flag | Victims-are-individuals flag | With an age (reference) | Under 25 (reference) |
|:------------|------------:|------------------:|------------------:|------------------:|------------------:|
| X | 46 | 1 | 4 | 44 | 17 |
| R | 96 | 1 | 10 | 93 | 6 |
| Covert-only | 507 | 1 | 0 | 432 | 54 |
| Overt-only | 77 | 1 | 13 | 74 | 15 |
| Dual-type | 65 | 1 | 1 | 63 | 8 |

**(h) Agreement between the two models by position within a batch (five groups by position; US DOJ records only)**

| Position (fifth) | Name mentions | Type agreement | κ | Records | Scope agreement | κ |
|:-----------------|--------------:|---------------:|------:|--------:|----------------:|------:|
| 1 | 468 | 94.0% | 0.785 | 357 | 87.4% | 0.738 |
| 2 | 369 | 92.4% | 0.720 | 344 | 89.8% | 0.795 |
| 3 | 438 | 91.1% | 0.680 | 348 | 83.6% | 0.667 |
| 4 | 412 | 91.0% | 0.680 | 344 | 89.0% | 0.774 |
| 5 | 402 | 95.3% | 0.826 | 335 | 90.1% | 0.801 |

*Post hoc.* (a) 'US DOJ records only' = every record of the individual is a US DOJ record. E, M and O are the three parts of covert-only and add up to its row. Of the 16 X individuals who reside outside the US (a residence is on record), 15 have an age on record and their median age is 23.0 years. The stage is the most advanced stage across the individual's records (sanction only, warrant only, charged, guilty plea or conviction, sentenced). (b) The language sphere is the first of FSU, English-speaking, other that applies to the nationality; treaty status follows the country of residence. FSU individuals: intervals redraw all cases of the FSU individuals together; no value for X (no known status). (c) Age at the start = age on record minus (year of the record the age was taken from minus the earliest start year of the individual's described conduct); only individuals with both an age and a start year are included. (d) The own-malware marker and the develop role are close but not identical. (e) The codebook does not count an individual with a group name on record as solo; 112 of the 120 E individuals have a group name on record, so solo is not read for E. The X − O difference in solo is shown for both definitions; its intervals redraw all cases together. (f) The first model's X or R label of an individual is the overt subtype of the main analysis; 'other overt' = another overt subtype; 'no overt conduct' = the second model reported the individual with no overt conduct; 'not found' = the second model did not report the individual. (g) 'Under 25' is shown for reference: 77 individuals are under 25, against 3 individuals who carry the youth-collective flag. Flags used by the checks 'excluding English-speaking youth collectives' and 'excluding individuals whose victims are individuals': the second flag is carried only by individuals with overt conduct, so that check can change the overt side only. (h) Quintiles of the position of the record within its batch of records read together. Age is the median over individuals with an age on record: the stated age, or the age computed from the date of birth, at the first in-scope record. 95% intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204; a case is a connected component of individuals named in the same record). 

```{=latex}
\end{landscape}
```

```{=latex}
\begin{landscape}\footnotesize
```

**Table B19. Random splits by case compared with the observed splits (post hoc)**

**(a) The 142 individuals with overt conduct, split into groups of 96 and 46 (observed split: R − X)**

| Item | Observed difference of the split | Share of random splits with an absolute difference at least as large as the observed one |
|:-----------------------------------|------------------:|------------------:|
| Age, median (years) | +8.5 | 0.059% |
| FSU nationality or residence (pt) | +62.6 | 0.093% |
| At large (pt) | +42.0 | 7.1% |
| Solo (pt) | -26.1 | 0.025% |
| Investment markers (at least one) (pt) | +33.4 | 0.995% |
| Own malware (pt) | +38.5 | 0.678% |
| Resides in a treaty country (US extradition treaty) (pt) | -67.0 | 0.016% |
| State link on record (pt) | +17.3 | 38.4% |

**(b) The 433 covert-only individuals other than M, split into groups of 120 and 313 (observed split: E − O)**

| Item | Observed difference of the split | Share of random splits with an absolute difference at least as large as the observed one |
|:-----------------------------------|------------------:|------------------:|
| Age, median (years) | +5.0 | 0.053% |
| FSU nationality or residence (pt) | +9.4 | 48.0% |
| At large (pt) | +70.9 | 0.000% |
| Solo (pt) | -16.2 | 0.040% |
| Investment markers (at least one) (pt) | +20.4 | 0.881% |
| Own malware (pt) | +6.8 | 2.2% |
| Resides in a treaty country (US extradition treaty) (pt) | -62.0 | 0.000% |
| State link on record (pt) | +90.9 | 0.000% |

**(c) The 387 covert-only individuals other than E, split into groups of 74 and 313 (observed split: M − O)**

| Item | Observed difference of the split | Share of random splits with an absolute difference at least as large as the observed one |
|:-----------------------------------|------------------:|------------------:|
| Age, median (years) | -1.0 | 74.2% |
| FSU nationality or residence (pt) | +34.9 | 0.159% |
| At large (pt) | +6.0 | 43.1% |
| Solo (pt) | -13.8 | 1.3% |
| Investment markers (at least one) (pt) | +31.0 | 0.012% |
| Own malware (pt) | +36.0 | 0.000% |
| Resides in a treaty country (US extradition treaty) (pt) | -23.4 | 4.4% |
| State link on record (pt) | +5.2 | 7.4% |

**(d) The 649 individuals, split into groups of 142 and 507 (observed split: the type line, overt conduct against covert-only)**

| Item | Difference between the two types, absolute | Median of the absolute differences of the random splits | Share of random splits with a difference at least as large as the between-type one | Share of variation explained by the type line (Table 3b) | Share explained by a random line, median | Share explained by a random line, 97.5th percentile | Share of random lines that explain at least as much as the type line |
|:-----------------------------------|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| Age, median (years) | 1.0 | 1.0 | 56.0% | 0.1% | 0.2% | 1.7% | 68.4% |
| FSU nationality or residence (pt) | 21.3 | 9.4 | 9.9% | 3.6% | 0.7% | 6.3% | 10.0% |
| At large (pt) | 16.8 | 9.1 | 18.9% | 2.7% | 0.7% | 6.7% | 17.7% |
| Solo (pt) | 3.6 | 2.7 | 38.9% | 0.2% | 0.1% | 1.3% | 39.1% |
| Investment markers (at least one) (pt) | 20.8 | 5.3 | 0.51% | 3.5% | 0.2% | 2.3% | 0.56% |
| Own malware (pt) | 18.1 | 4.4 | 0.27% | 4.6% | 0.3% | 2.8% | 0.28% |
| Resides in a treaty country (US extradition treaty) (pt) | 19.2 | 8.9 | 13.1% | 2.7% | 0.6% | 5.5% | 12.6% |
| State link on record (pt) | 1.3 | 8.2 | 92.7% | 0.0% | 0.7% | 5.8% | 92.7% |

**(e) Other rules for building the random splits (share of random splits with an absolute difference at least as large as the observed one)**

| Comparison and item | Rule of (a) to (c) | Rule (i): cases added to the second group first | Rule (ii): each case assigned independently |
|:-----------------------------------|------------------:|------------------:|------------------:|
| R − X: FSU nationality or residence | 0.093% | 0.160% | 0.008% |
| R − X: At large | 7.1% | 8.9% | 1.5% |
| R − X: Own malware | 0.678% | 0.866% | 0.051% |
| R − X: Resides in a treaty country | 0.016% | 0.003% | 0.000% |
| M − O: FSU nationality or residence | 0.159% | 0.153% | 0.101% |

*Post hoc.* No intervals: each share is the number of random splits meeting the condition divided by the number of draws. In (a) to (c) and (e) there are 100,000 draws, in (d) 40,000 draws; seed 7. In each draw the cases of the universe are put in random order and added to the first group until it reaches the size of the observed group; the other individuals form the second group (a draw splits cases, never the individuals of one case), so the number of individuals in the first group varies: 96 to 120 in (a), 120 to 142 in (b), 74 to 87 in (c) and 142 to 169 in (d). The same random split is used for all items (it is not redrawn for each item). Differences are first group minus second group (R − X, E − O, M − O), in years or percentage points (pt). In (d), the share of variation explained is the between-group sum of squares divided by the total sum of squares over the individuals with a known value, as in Table 3b; the between-type difference is the absolute difference between the 142 individuals with overt conduct and the 507 covert-only individuals (Table 3). In (e), rule (i) adds the cases to the second group first (the first group takes what is left), and rule (ii) assigns each case to the first group independently and keeps only the draws in which the first group has the observed size plus or minus 3 individuals (674,203 draws for R − X and 510,745 for M − O were needed to keep 100,000; the first group then has 93 to 99 and 71 to 77 individuals). A small share rests on few draws, so read it by its order of magnitude, not by its digits. This is not a test: the splits were chosen after the results were seen, and the shares are not corrected for multiple comparisons. The split into M and O was chosen after the results were seen, from among many ways of pooling the subtypes; the shares in (c) do not include that choice, so they are not read as evidence. For (b): The codebook defines espionage as taking information for a state or a third party, and 111 of the 120 E individuals have a state link on record, so the state-link difference largely follows from the definition. The at-large and treaty-country rows of (b) also depend on the definition of E and on how charges are recorded (most E individuals are at the charged stage, and 71 of the 120 have no custody statement; Table B20).

```{=latex}
\end{landscape}
```

```{=latex}
\begin{landscape}\footnotesize
```

**Table B20. Source of records and the espionage group (post hoc)**

**(a) Individuals whose records are all from the US DOJ (535) and the other 114 (sanctions or non-US records)**

| Item | US DOJ records only | Other | Individuals with a known value (US DOJ only / other) | US DOJ only − other |
|:-----------------------------------|------------------:|------------------:|------------------:|------------------:|
| Individuals (cases) | 535 (296) | 114 (27) |  |  |
| Age, median (years) | 32.0 [31.0, 33.0] | 34.5 [32.0, 37.0] | 467 / 102 | -2.5 [-5.0, +0.0] |
| FSU nationality or residence | 23.9% [18.1%, 30.7%] | 69.0% [36.0%, 90.0%] | 522 / 113 | -45.1 pt [-65.3, -14.5]* |
| At large | 16.2% [9.5%, 23.2%] | 89.8% [69.4%, 98.0%] | 390 / 59 | -73.7 pt [-84.1, -54.6]* |
| Solo | 13.6% [10.3%, 17.1%] | 0.0% [0.0%, 0.0%]† | 535 / 114 | +13.6 pt [+10.3, +17.1]* |
| Investment markers (at least one) | 28.2% [22.6%, 34.1%] | 39.5% [22.6%, 56.1%] | 535 / 114 | -11.2 pt [-27.6, +4.9] |
| Own malware | 11.0% [7.9%, 14.5%] | 28.1% [11.4%, 44.3%] | 535 / 114 | -17.0 pt [-32.9, -0.6]* |
| Resides in a treaty country (US extradition treaty) | 70.0% [62.3%, 77.0%] | 3.3% [0.0%, 11.9%] | 420 / 92 | +66.7 pt [+56.1, +75.0]* |
| State link on record | 15.5% [9.3%, 22.6%] | 61.4% [37.7%, 78.7%] | 535 / 114 | -45.9 pt [-62.4, -25.0]* |

**(b) The 507 covert-only individuals by state link, custody and residence**

| Group | Individuals | At large | In custody (arrested, extradited or held abroad) | Custody not stated | Residence in a country without a treaty | Residence in a treaty country | Residence not known |
|:----------------------------|------------:|---------:|------------------:|------------------:|------------------:|------------------:|------------------:|
| With a state link on record | 121 | 40 | 4 | 77 | 66 | 1 | 54 |
| Without a state link | 386 | 35 | 264 | 87 | 82 | 245 | 59 |

| Item | With a state link | Without a state link | Individuals with a known value | With − without |
|:-----------------------------|------------------:|------------------:|------------------:|------------------:|
| At large | 90.9% [66.7%, 98.5%] | 11.7% [6.6%, 17.2%] | 44 / 299 | +79.2 pt [+53.8, +88.8]* |
| Resides in a treaty country | 1.5% [0.0%, 5.3%] | 74.9% [65.8%, 83.3%] | 67 / 327 | -73.4 pt [-82.1, -64.1]* |
| FSU nationality or residence | 33.3% [9.0%, 63.5%] | 25.4% [17.4%, 33.4%] | 117 / 378 | +7.9 pt [-16.1, +38.0] |

Without a state link, 35 of the 299 individuals with a custody statement are at large (11.7%). Of the 120 E individuals, 111 have a state link; of the other 9, 6 have a custody statement (1 at large) and 9 of 9 with a known residence live in a treaty country.

**(c) E − O in being at large: other ways of filling the gaps, and leaving out cases or periods**

| Condition | E individuals | E − O at large [95% interval] |
|:-----------------------------------|--------------:|------------------:|
| Observed (individuals without a custody statement left out) | 120 | +70.9 pt [+34.0, +84.1]* |
| Custody not stated counted as at large, in both groups | 120 | +59.3 pt [+47.0, +68.4]* |
| Custody not stated counted as in custody, in both groups | 120 | +25.3 pt [+0.1, +47.3]* |
| Custody not stated counted as at large in E and as in custody in O | 120 | +84.5 pt [+75.4, +90.3]* |
| Custody not stated counted as in custody in E and as at large in O | 120 | +0.1 pt [-25.9, +22.2] |
| Leaving out one case at a time (26 analyses; range of the point estimates, no interval) | — | +62.0 pt to +72.6 pt |
| Excluding the five cases with the most E individuals (66 E individuals; 20 of the 54 remaining E have a custody statement) | 54 | +45.4 pt [+14.7, +66.2]* |
| First record in 2020 or earlier | 65 | +65.1 pt [+24.1, +82.9]* |
| First record in 2021 or later | 55 | +79.5 pt [+19.3, +94.3]* |

**(d) The 40 E individuals at large and the 71 E individuals without a custody statement**

| Group | Individuals | At the charged stage | With a state link | US DOJ records only | US DOJ and another record |
|:----------------------------|------------:|------------------:|------------------:|------------------:|------------------:|
| E at large | 40 | 40 | 39 | 26 | 14 |
| E with no custody statement | 71 | 67 | 68 | — | — |
| All E | 120 | 109 | 111 | 84 | 32 |

Two cases hold 28 of the 40 E individuals at large (16 and 12); 9 E individuals are in custody.

**(e) The 153 individuals with a state link on record, by group**

| Group | Individuals with a state link | With a custody statement | At large |
|:----------------------|------------------:|------------------:|---------:|
| X | 5 | 5 | 4 |
| R | 27 | 11 | 11 |
| E | 111 | 43 | 39 |
| M | 5 | 0 | 0 |
| O | 5 | 1 | 1 |
| All with a state link | 153 | 60 | 55 |

*Post hoc.* Intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204). In (a) and in the first five rows of (c), all 312 cases of the 649 individuals are redrawn together; in (b) the cases of the 507 covert-only individuals (249 cases) are redrawn together; redrawing all 312 cases instead gives At large: +79.2 pt [+52.3, +88.2]\*; Resides in a treaty country: -73.4 pt [-81.7, -63.8]\*; FSU nationality or residence: +7.9 pt [-16.3, +35.2]. In the last three rows of (c), all cases of the individuals that remain are redrawn. Not corrected for multiple comparisons. \* = the 95% interval of the difference excludes 0. † = the interval collapsed to a single value because one group has 0% (or 100%) in every resample; it carries no information about uncertainty. (a) 'US DOJ records only' = every record of the individual is a US DOJ record. (c) Custody not stated = the individual's custody is none of arrested, extradited, held abroad or at large; the pairs are written (E, O). At large is a share of the individuals with a custody statement, except in the four rows that fill the gaps (all individuals). The codebook defines espionage as taking information for a state or a third party, and 111 of the 120 E individuals have a state link on record, so the state-link difference largely follows from the definition. (e) The 60 individuals with a state link and a custody statement (39.2% of the 153) belong to 15 cases, and the four cases with the most of them hold 41. Being at large, residence in a treaty country and the state link are largely one fact for E (a foreign defendant with a state link is charged and announced without being in custody), and we count them once. Age is the median over individuals with an age on record: the stated age, or the age computed from the date of birth, at the first in-scope record. 

```{=latex}
\end{landscape}
```

```{=latex}
\begin{landscape}\footnotesize
```

**Table B21. Inside R and M (post hoc)**

**(a) R split by stealer or banking trojan conduct on the individual's own record, and M**

| Item | R, with stealer or banking trojan conduct on record | R, without it | M |
|:-----------------------------------|------------------:|------------------:|------------------:|
| Individuals (cases) | 37 (5) | 59 (36) | 74 (37) |
| Age, median (years) | 36.0 [30.0, 37.0] | 34.0 [32.0, 36.0] | 31.0 [28.0, 33.5] |
| FSU nationality or residence | 97.3% [50.0%, 100.0%] | 50.9% [29.5%, 70.8%] | 54.8% [33.3%, 73.5%] |
| At large | 93.3% [89.5%, 100.0%] | 22.2% [5.0%, 37.8%] | 16.7% [2.1%, 29.8%] |
| Solo | 0.0% [0.0%, 0.0%]† | 0.0% [0.0%, 0.0%]† | 4.1% [0.0%, 10.3%] |
| Investment markers (at least one) | 75.7% [72.7%, 100.0%] | 45.8% [29.2%, 60.3%] | 47.3% [32.9%, 63.5%] |
| Own malware | 70.3% [60.9%, 100.0%] | 22.0% [10.1%, 34.8%] | 39.2% [26.2%, 54.8%] |
| Resides in a treaty country (US extradition treaty) | 2.7% [0.0%, 4.1%] | 36.6% [19.0%, 59.0%] | 53.3% [31.6%, 78.3%] |
| State link on record | 48.6% [0.0%, 100.0%] | 15.3% [3.8%, 30.4%] | 6.8% [0.0%, 16.4%] |

Number of individuals for whom the value is known (denominators):

| Denominator | R, with stealer or banking trojan conduct on record | R, without it | M |
|:-----------------------------------|------------------:|--------------:|------:|
| Age, median (years) | 37 | 56 | 67 |
| FSU nationality or residence | 37 | 57 | 73 |
| At large | 30 | 36 | 60 |
| Solo | 37 | 59 | 74 |
| Investment markers (at least one) | 37 | 59 | 74 |
| Own malware | 37 | 59 | 74 |
| Resides in a treaty country (US extradition treaty) | 37 | 41 | 60 |
| State link on record | 37 | 59 | 74 |

Differences:

| Item | R with − M | R without − M | R with − R without |
|:-----------------------------------|------------------:|------------------:|------------------:|
| Age, median (years) | +5.0 [-1.0, +8.0] | +3.0 [+0.0, +6.0] | +2.0 [-4.0, +4.0] |
| FSU nationality or residence | +42.5 pt [+5.3, +62.5]* | -3.9 pt [-30.4, +25.1] | +46.4 pt [+3.9, +67.3]* |
| At large | +76.7 pt [+63.4, +94.2]* | +5.6 pt [-15.4, +25.9] | +71.1 pt [+55.9, +91.6]* |
| Solo | -4.1 pt [-10.3, +0.0] | -4.1 pt [-10.3, +0.0] | +0.0 pt [+0.0, +0.0]† |
| Investment markers (at least one) | +28.4 pt [+12.5, +47.6]* | -1.5 pt [-22.9, +17.1] | +29.9 pt [+15.8, +52.8]* |
| Own malware | +31.1 pt [+11.7, +55.4]* | -17.2 pt [-36.1, +0.0] | +48.2 pt [+33.6, +73.8]* |
| Resides in a treaty country (US extradition treaty) | -50.6 pt [-77.5, -29.5]* | -16.7 pt [-45.9, +12.5] | -33.9 pt [-57.1, -16.7]* |
| State link on record | +41.9 pt [+0.0, +97.1] | +8.5 pt [-3.0, +23.9] | +33.4 pt [-11.4, +85.7] |

**(b) M split into banking trojan only and stealer only**

| Item | M, banking trojan only | M, stealer only |
|:-----------------------------------|------------------:|------------------:|
| Individuals (cases) | 29 (10) | 43 (26) |
| Age, median (years) | 32.0 [28.0, 36.0] | 31.0 [27.0, 34.0] |
| FSU nationality or residence | 82.8% [50.0%, 95.0%] | 33.3% [15.3%, 57.9%] |
| At large | 31.8% [0.0%, 50.0%] | 8.3% [0.0%, 21.1%] |
| Solo | 0.0% [0.0%, 0.0%]† | 7.0% [0.0%, 17.4%] |
| Investment markers (at least one) | 34.5% [16.7%, 75.0%] | 58.1% [40.0%, 74.1%] |
| Own malware | 27.6% [10.8%, 66.7%] | 48.8% [31.7%, 65.9%] |
| Resides in a treaty country (US extradition treaty) | 16.7% [4.0%, 52.9%] | 79.4% [56.2%, 93.5%] |
| State link on record | 17.2% [0.0%, 46.2%] | 0.0% [0.0%, 0.0%]† |

Number of individuals for whom the value is known (denominators):

| Denominator | M, banking trojan only | M, stealer only |
| :--- | ---: | ---: |
| Age, median (years) | 25 | 40 |
| FSU nationality or residence | 29 | 42 |
| At large | 22 | 36 |
| Solo | 29 | 43 |
| Investment markers (at least one) | 29 | 43 |
| Own malware | 29 | 43 |
| Resides in a treaty country (US extradition treaty) | 24 | 34 |
| State link on record | 29 | 43 |

Differences:

| Item | M banking trojan only − M stealer only | R − M banking trojan only | R − M stealer only |
|:-----------------------------------|------------------:|------------------:|------------------:|
| Age, median (years) | +1.0 [-4.0, +7.0] | +3.0 [-2.0, +6.5] | +4.0 [+0.0, +8.0] |
| FSU nationality or residence | +49.4 pt [+10.0, +71.1]* | -13.6 pt [-38.9, +14.5] | +35.8 pt [-1.0, +60.8] |
| At large | +23.5 pt [-12.8, +44.4] | +22.7 pt [-15.1, +63.5] | +46.2 pt [+9.3, +67.7]* |
| Solo | -7.0 pt [-17.4, +0.0] | +0.0 pt [+0.0, +0.0]† | -7.0 pt [-17.4, +0.0] |
| Investment markers (at least one) | -23.7 pt [-48.2, +22.0] | +22.8 pt [-24.4, +43.6] | -0.8 pt [-23.0, +18.8] |
| Own malware | -21.3 pt [-44.8, +21.5] | +13.0 pt [-39.2, +36.5] | -8.2 pt [-33.8, +12.9] |
| Resides in a treaty country (US extradition treaty) | -62.7 pt [-82.1, -19.3]* | +3.8 pt [-28.0, +25.6] | -58.9 pt [-76.9, -26.7]* |
| State link on record | +17.2 pt [+0.0, +46.2] | +10.9 pt [-14.1, +25.0] | +28.1 pt [+7.1, +43.8]* |

Differences from O:

| Item | M banking trojan only − O | M stealer only − O |
|:-----------------------------------|------------------:|------------------:|
| Age, median (years) | +0.0 [-3.5, +4.5] | -1.0 [-4.5, +3.0] |
| FSU nationality or residence | +62.8 pt [+31.1, +75.5]* | +13.4 pt [-4.9, +36.8] |
| At large | +21.1 pt [-12.7, +39.0] | -2.4 pt [-13.6, +12.1] |
| Solo | -17.9 pt [-23.1, -13.2]* | -10.9 pt [-19.3, +0.6] |
| Investment markers (at least one) | +18.2 pt [-0.1, +59.4] | +41.8 pt [+22.7, +59.6]* |
| Own malware | +24.4 pt [+7.5, +64.2]* | +45.6 pt [+28.5, +63.0]* |
| Resides in a treaty country (US extradition treaty) | -60.0 pt [-74.0, -24.2]* | +2.7 pt [-20.8, +18.0] |
| State link on record | +15.6 pt [-2.3, +44.0] | -1.6 pt [-3.8, +0.0] |

**(c) R − M under three conditions**

| Item | In custody only | First record in 2020 or earlier | First record in 2021 or later |
|:-----------------------------------|------------------:|------------------:|------------------:|
| Individuals (R / M) | 30 / 50 | 18 / 51 | 78 / 23 |
| Age, median (years) | +2.5 [-3.0, +8.0] | +3.0 [-3.5, +7.0] | +0.0 [-4.5, +5.0] |
| FSU nationality or residence | +17.3 pt [-14.5, +47.4] | -25.2 pt [-53.3, +12.3] | +19.9 pt [-11.2, +44.5] |
| At large | +0.0 pt [+0.0, +0.0]† | +16.3 pt [-20.5, +55.4] | +42.5 pt [-6.4, +72.9] |
| Solo | -4.0 pt [-10.5, +0.0] | -3.9 pt [-12.1, +0.0] | -4.3 pt [-15.0, +0.0] |
| Investment markers (at least one) | -12.7 pt [-38.4, +13.9] | -8.5 pt [-46.2, +19.1] | +25.5 pt [-9.8, +52.2] |
| Own malware | -24.0 pt [-46.3, -1.3]* | -20.9 pt [-55.3, +16.7] | +14.4 pt [-23.6, +43.1] |
| Resides in a treaty country (US extradition treaty) | +7.2 pt [-18.6, +32.8] | -28.7 pt [-65.5, +13.7] | -23.1 pt [-53.3, +11.7] |
| State link on record | +0.0 pt [+0.0, +0.0]† | +11.1 pt [+0.0, +36.4] | +10.3 pt [-10.4, +27.8] |

**(d) Access brokers in O**

| Group | Individuals | FSU nationality or residence (point estimate) |
| :--- | ---: | ---: |
| O: individuals with access_broker conduct | 26 | 53.8% |
| O as a whole | 313 | 19.9% |

*Post hoc.* Intervals: percentile intervals from a case-level bootstrap (2,000 resamples, seed 20261204). In (a) and (b) all 312 cases of the 649 individuals are redrawn together; in (c) all cases of the individuals that remain in the condition are redrawn together. Not corrected for multiple comparisons. \* = the 95% interval of the difference excludes 0. † = the interval collapsed to a single value because one group has 0% (or 100%) in every resample; it carries no information about uncertainty. (a) The 37 R individuals with stealer or banking trojan conduct on their own record belong to 5 cases, and 24 of them to one case (13 remain without it); the other 59 R individuals have no such conduct. R and M are the groups of Table 4. (b) Of the 74 M individuals, 29 have banking trojan conduct only, 43 have stealer conduct only and 2 have both; the 2 are in M but in neither column of (b). The 29 individuals with banking trojan conduct only belong to 10 cases, and the two cases with the most of them hold 17. The intervals of the differences from O redraw all 312 cases together. (c) The difference R − M of Table 4a, redone for individuals in custody only (arrested, extradited or held abroad) and for the two periods of first record. (d) Point estimates only; no interval. Of the covert-only individuals without espionage conduct, 32 have access_broker conduct (6 of them in M); their FSU share is 53.1%. Age is the median over individuals with an age on record: the stated age, or the age computed from the date of birth, at the first in-scope record. 

```{=latex}
\end{landscape}
```
