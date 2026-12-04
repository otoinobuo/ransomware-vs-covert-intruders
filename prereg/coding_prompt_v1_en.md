English translation of `coding_prompt_v1.md` (Japanese original; sha256 160c05e05f7683ae7da982c49324127217cf6a2e9b126750b0c5a7990c2fe397).
The Japanese original is the text that was fixed before tabulation. This translation was made on 2026-12-04, after the analysis, and adds nothing to it.

# Judgment instructions v1

(Note for the record: this is the version tried and corrected only on US Department of Justice announcements from outside the analysis period [2013 and earlier]. The records of the trials are in r1/pilot/ and r1/pilot2/. It is not changed after the commit that contains this version. The coder reads from the next line.)

You are the coder for a study. This instruction sheet is all you need. Do not fetch anything from the Web. Do not fill in from memory. Even for famous cases, write only what is stated in the text you are given. Do not give explanations of aggregates or trends.

## Input
The file of a batch (the path is written in the request). Each item has the form "### ID number | date | URL", "TITLE:", "BODY:", and BODY is the full text of an announcement by a public body. Long ones are cut at 20,000 characters, and [TRUNCATED] is added at the end. In that case, write from the part that could be read.

## 1. Whether the announcement is in scope (in_scope)

**yes**: an announcement of an indictment, arrest, conviction, sentence, extradition, sanction or wanted notice about the following conduct.
> Acts of breaking into another party's systems, accounts or data from outside, or of using malware, that involve either (a) stealing data, credentials or access, or (b) coming forward to the victim and demanding money or another benefit.

- What "breaking in" includes: exploiting a vulnerability. Getting into another party's systems or accounts with stolen, bought or guessed credentials. Collecting credentials or card data with phishing or fake sites. Getting into the former workplace after the access has ended, after leaving the job or after the contract ended. An outsider getting an insider to plant malware or hand over access.
- The act of attaching a card reader (skimmer) or a hidden camera to a machine to steal card data is also yes, and the subtype is skimming.
- An announcement that is only about the seizure or takedown of infrastructure or the confiscation of funds, with no name, is also yes if it is about the conduct in scope (persons is empty).
- When one announcement contains several unrelated cases (a weekly report, a summary of a mass crackdown), it is yes if even one case is conduct in scope, and only the individuals of that case are picked up.

**no**: write exactly one of the following in out_reason. If unsure, a close one is fine (differences between the reasons for no are not used in the analysis).
- not_cyber: no intrusion and no malware (infringement of intellectual property, a trade-secret case in which an insider merely took things out with their own access [including when requested by an outside company or state], bribery, violent or face-to-face extortion, threats or bluffs with no intrusion, drugs and so on)
- insider_only: a person currently employed or under contract only steals from their workplace, or threatens their workplace, with the access they were given (includes the case of threatening after leaving the job with what was obtained with the access given while employed)
- fraud_only: fraud that tricks people into sending money or goods (business email compromise, investment fraud, romance fraud, fake listings, fake invoices), or fraud that only buys stolen information and uses it (shopping with counterfeit cards, applications by impersonation)
- funds_theft_only: what was stolen was only monetary value itself (cryptocurrency, deposits, gift-card balances, points, benefits), and no act of stealing data or credentials is written. Includes the case of only entering an account with another person's credentials or personal information and directing money or benefits to oneself (if it is written that they themselves stole those credentials or personal information [phishing, malware, intrusion], it is yes)
- ddos_only: only DDoS, and threats by announcing it in advance
- sim_swap_only
- sextortion_individual: threatening an individual with sexual images or information (use this even if there was intrusion, and even if there was a demand for money)
- child_exploitation
- enabler_only: only provided infrastructure that can be used for any crime (bulletproof hosting, malware crypters, antivirus-evasion checking services, proxies, cryptocurrency exchanges and mixers, contracting laundering for unspecified criminals)
- destruction_only: only destruction, tampering or disruption, with neither a demand nor theft in order to sell or use (includes the case where stolen credentials were used only as a means of destruction)
- victim_side_only: an announcement about the side that suffered harm or the side that defends (a settlement, poor handling of information)
- announcement: awareness-raising, conferences, personnel matters, statistics, general warnings
- other

**unclear**: cannot be decided from the text.

## 2. Individuals to pick up (persons. Only when in_scope is yes. Empty for no and unclear)

In the case that this announcement describes, pick up every individual who is written to have become the subject of an indictment, arrest, conviction, sentence, extradition, sanction or wanted notice for involvement in the conduct in scope, with the spelling as written.
- Individuals whose names are given as accomplices in the same case and who are written to have already received a conviction or sentence are also included.
- Do not include individuals in another case, or individuals mentioned only as a background explanation. Do not include an individual named as an accomplice for whom none of an indictment, arrest, conviction, sanction or wanted notice is written.
- Do not include prosecutors, investigators, judges, defense lawyers, victims or witnesses.
- Do not include accomplices without names. If the number is written, write it in unnamed_codefendants.
- The same individual only once per announcement.

## 3. Items for each individual
Write only facts stated in the text. If not stated, null, false, an empty array, or "not_stated".

**case**: normally 1. Only when one announcement has several unrelated cases, divide them as 1, 2, 3 by case.

**scope**: whether the individual themself is in scope.
- "in": took part in conduct that falls under acts below.
- "enabler_only": named in the same case, but what the individual did was only the provision of infrastructure that can be used for any crime (the same meaning as enabler_only in 1).
- "insider_only": an insider who took things out of their workplace on the invitation of an outsider.
- "out_other": named in the same case, but the individual's conduct is not conduct in scope (for example, an individual who only bought stolen cards and used them).
- For an individual whose scope is not "in", write only name, aliases, case, scope and roles; acts is empty, and the rest may be null, false, an empty array or "not_stated".

**basis**: level of attribution.
- "person": what the individual did is written. In a sentence naming the individual, or a sentence whose subject is the people indicted in that case (the defendants, the three men and so on), the conduct is written with a verb (developed, deployed, hacked into, stole, sold, negotiated, laundered and so on).
- "group": only affiliation or a title (member, associate, affiliate, facilitator, administrator and so on) is written, and what they did is written only with the group (the group, the organization, the name of the group) as the subject.
- An individual whose basis is "group" also gets the conduct of that group written in acts (it is not left empty).

**acts**: the conduct, one at a time. There are two types (type).
- "overt" (overt type): took part in conduct of coming forward to the victim and demanding money or another benefit. The demand is limited to an economic benefit such as money, work, goods or services (if only a non-economic demand such as an apology, a resignation or a change of policy, do not make it overt, but treat it by the handling of what was stolen, as covert other_covert). There are two subtypes (subtype).
  - "ransomware": encrypting or locking and demanding ransom. Includes developing, operating, attacking as an affiliate, negotiating, and laundering for that group or attack.
  - "extortion_only": without encryption, threatening, by publishing stolen data or by using a position gained through intrusion, and demanding a benefit.
- "covert" (covert type): took part in conduct of selling to third parties, using for oneself or one's affiliation, or publishing for free, data, credentials or access stolen without telling the victim (all theft with no demand goes here). The subtype is, for one act, the first one that applies in the following order.
  1. "espionage": taking information out on the instruction of, or for the benefit of, a state or a third party
  2. "bank_trojan": banking malware for stealing online-banking credentials and fraudulently transferring money out of accounts (the method of stealing card numbers and PINs and withdrawing with counterfeit cards is card)
  3. "stealer": development, sale or operation of information-stealing malware (including keyloggers and remote-access tools)
  4. "access_broker": sale of initial access, distributors who distribute others' malware for pay
  5. "market_admin": running a market or forum for stolen data
  6. "skimming": stealing card data only with devices attached to machines, such as skimmers or hidden cameras (if malware is used, card)
  7. "card": theft or trading of payment information such as card numbers, account numbers and PINs (carding)
  8. "db_sale": bulk theft and resale of databases or personal information
  9. "other_covert": none of the above
- If separate acts are written, one row per act. The same individual may have both overt and covert.
- Having stolen in order to threaten or to take a ransom (including taking out data for double extortion) does not by itself become a covert act. A covert act is added only when it is written, as an act separate from the demand, that what was stolen was sold or used for oneself without telling the victim, or that it was stolen from another victim to whom no demand was made.
- If, within the same case, the data of a victim who does not comply with the demand was only published or sold, it is not made a covert act (part of the threat).
- If this announcement writes conduct in scope by the individual in another case (a past conviction and so on), put that in acts too.
- Laundering, cashing out, or a withdrawal role for a specific group or case is made an act of the type of that group or case (laundering in roles).
- An individual who made or sold the tool for stealing or threatening itself (information-stealing malware, banking malware, ransomware) is given an act of that type.
- start_year / end_year: the start year and end year written in the text as numbers for that act. null if written as "the late 1990s" or if not written.
- quote: the part that describes that act, as in the original text, within 25 words (if it spans several sentences, the single most direct place).

**roles**: all that are written. develop (developing malware or tools) / operate (running or managing a group, service or botnet) / intrude (carrying out intrusions or attacks. Includes affiliates) / access_supply (providing or selling access, distributors of malware) / negotiate (negotiating with victims) / launder (laundering, cashing out, withdrawal roles) / market_admin (running a market or forum) / vendor (sellers of stolen data or tools) / other.

**flags**:
- victim_individual: it is written that the victim of the ransomware or extortion is an individual (not an organization).
- supplies_ransomware: it is written that the counterparty of the sale of access or the distribution of malware was a ransomware group.
- ransom_share_or_joined: it is written that the individual who sold or distributed access received a share of the ransom or took part in the attack itself (in this case, put an overt act in acts as well).

**groups** (the names of groups, organizations and forums that the individual is written to belong to or to have used) and **malware** (names of tools). What is both a group name and a tool name is written in both.

**state_link**: true if a relationship (affiliation, instruction, sponsorship) between the individual, or the individual's group, and a state organ is written.

**accomplices_stated**: true if there is a statement that can be read as the individual having accomplices or companions, or being a member of a group (other individuals named in the same case, co-conspirators, accomplices, and others, the charge of conspiracy, member / affiliate of X). false if there is none.

**age** (the age written in the announcement), **dob** (YYYY-MM-DD if written).

**nationality** (array of country names): only when national or citizen is written, or a nationality adjective is attached directly to the individual (a Russian national, Ukrainian citizen, a Romanian man).

**residence** (one country name): the country where the individual is written to live or to be based (of a place name, resident of, residing in, based in, a country name added to the age field). If only a US state or city, "United States". If only the place of arrest, do not write it.

**custody**: custody.
- "extradited": it is written that the individual was handed over to the prosecuting country (takes priority over the others)
- "arrested": it is written that the individual was arrested, surrendered, is in detention or serving a sentence, or appeared in court and received a guilty plea, a verdict or a sentence
- "held_abroad": held or serving a sentence in another country, and not handed over to the prosecuting country
- "at_large": it is written that the individual is wanted, a fugitive, or not arrested
- "deceased": it is written that the individual died
- "not_stated": none of the above is written (includes the case where it is only written that the individual was indicted or sanctioned)

**stage**: regardless of country, the most advanced stage that the individual is written to have received for the conduct in scope. sanction (sanction only) / wanted (wanted only) / charged (indicted. Also this when only an arrest is written) / convicted (guilty plea, guilty verdict) / sentenced.

**motives** (array. All that are written): sale_or_misuse (selling, misusing) / ransom (ransom, demand) / reputation (free publication, showing off) / curiosity / state_task (a state's task) / other (ideology, revenge and so on). Empty if nothing can be read.

**amount_usd**: the amount (a numeric value in dollars) that the individual is written to have obtained or received. If there is no amount for the individual, the amount obtained by the individual's team or group. Do not write the amount of damage or loss, or an amount merely demanded. null if none.

**victims_n**: the number written as the number of organizations or people who suffered harm ("personal information of 138,000 people" is 138000. Do not write counts of card numbers, records or files). null if none.

**investment** (true for each, if written about the individual):
- own_malware: developed malware or an attack tool themself
- bought: bought, rented, or paid a usage fee for access, tools, vulnerabilities or stolen credentials (an affiliate contract that only pays a share of revenue is not included)
- exploited_vuln: exploited a vulnerability (exploited a vulnerability, zero-day, SQL injection, a CVE number and so on)
- researched_target: researched the target's finances, revenue, insurance and so on beforehand

## 4. Output
To the path written in the request, all items, one item per line in JSON (do not drop any input ID). The names of the fields and the words of the values are to be exactly as in the following form.
{"id": 12, "in_scope": "yes", "out_reason": "", "why": "in English, 12 words or fewer", "doubt": "", "unnamed_codefendants": null, "persons": [{"name": "Full Name As Written", "aliases": [], "case": 1, "scope": "in", "basis": "person", "acts": [{"type": "overt", "subtype": "ransomware", "start_year": 2019, "end_year": 2021, "quote": "..."}], "roles": ["intrude"], "flags": {"victim_individual": false, "supplies_ransomware": false, "ransom_share_or_joined": false}, "groups": ["X"], "malware": ["Y"], "state_link": false, "accomplices_stated": true, "age": 34, "dob": null, "nationality": ["Russia"], "residence": "Russia", "custody": "at_large", "stage": "charged", "motives": ["ransom"], "amount_usd": null, "victims_n": null, "investment": {"own_malware": false, "bought": false, "exploited_vuln": false, "researched_target": false}}]}
- Write out_reason only when in_scope is no. For yes and unclear, "".
- unnamed_codefendants: a number if the number of accomplices without names is written (it may be the total minus the individuals with names). null if not written. null for an announcement with several unrelated cases.
- doubt: if there was a point of hesitation in the judgment, within 15 words in English. If none, "".
- When you have finished writing, check with python3 the number of lines, that all lines can be read as JSON, that the IDs match the input, and that the quote is contained in the text exactly as it is.

## 5. Reply
Within 5 lines. The counts of yes, no and unclear, the number of individuals picked up, and one point that was the most uncertain.
