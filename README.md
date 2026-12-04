# Release bundle: rules, scripts and aggregate outputs

**Do Ransomware and Extortion Actors Differ from Quiet Intruders? A Comparison of Individuals Named in Public Cybercrime Enforcement Records, 2014–2026**

Nobuo Otoi (ba-cybersecurity.com, Tokyo, Japan)

Repository: https://github.com/otoinobuo/ransomware-vs-covert-intruders

Summary and citation: https://ba-cybersecurity.com/research/ransomware-vs-covert-intruders/

This folder accompanies the preprint above. It holds the coding rules and predictions, the instructions given to two language models, the scripts that were run, the aggregate outputs of those scripts, the figures, and a list of the records read, with a link to each public record. It contains no list of individuals and no personal names (a few agency URLs contain a name in their address, because the authority published them that way). A list of the fixed commits and a hash of every file let a reader check that a released file is the file that was fixed.

## What is where

| Path | Contents |
|---|---|
| `report/` | The preprint (`report_en.md`, `report_en.pdf`), a Japanese summary (`summary_ja.md`), the figures as used in the text, the build and check scripts for the report. |
| `tables/` | `records_public.csv`: one row per public record read (identifier, date, source, URL, the two models' in-scope judgements, case identifiers) and `README_records.md` describing the columns. |
| `prereg/` | The codebook (`codebook_20261204.md`: rules, with dated amendments) and the instructions given to the primary model (`coding_prompt_v1.md`), each as the Japanese original and in English translation (`*_en.md`); the instructions given to the second model (`second_model_prompt_v1.txt`, in English); and the predictions with their scoring thresholds, in English translation (`predictions_20261204_en.md`). `prereg/history/` holds the earlier versions of the codebook as fixed at three commits. |
| `code/prespecified/` | The scripts of the main analysis: `build_chunks.py` (reading batches), `merge.py` (name merging), `analysis.py` (tabulation and scoring of predictions), `second_model.py` (second judgement), `agreement.py` (agreement of the two models), `qc.py` (format checks). `code/prespecified/history/` holds the earlier versions of three scripts as fixed at the first commit. |
| `code/posthoc/` | The post hoc scripts: further tabulations (`posthoc.py`, `posthoc2/p1.py` to `p8.py`), table and figure builders, the builder of the table of records, the report assembler, and under `extra/` the scripts and instructions of the re-reading in mixed batches, the sample of unread releases and the second judgement of attributes. |
| `results/prespecified/` | The outputs of the single tabulation run (`results.*`) and of the agreement computation (`agreement.*`). |
| `results/posthoc/` | The outputs of the post hoc analyses (`posthoc.*`, `posthoc2/p1` to `p8`, `tables2.md`). |
| `inputs/` | The two data sets that the tabulation reads besides the coding output: `extradition/extradition_treaties.csv` (countries with a U.S. extradition treaty in force) and `wci/wci_scores.csv` with its builder `wci_build.py` (World Cybercrime Index scores). Each folder has a README (Japanese original) with the details. |
| `figures/` | Figures 1 to 3 (PNG and PDF) and their captions. |
| `COMMITS.md` | Six fixed commits: hash, time, and the SHA-256 of each released file as committed and as released. |
| `MANIFEST.md` | Every file in this folder with its size in bytes and SHA-256. |

## Three stages

Every result in the report is marked by the stage at which its rule was fixed.

1. **Pre-specified.** The codebook and the predictions (commit `20491ed`) and the instructions v1 and the first tabulation scripts (commit `420cef8`) were fixed before the instructions were applied to the records. Files: `prereg/`, and the scripts as first committed (`code/prespecified/history/` for those that were later corrected).
2. **Specified before tabulation.** After coding had begun and before the single tabulation run, the scripts were corrected where review found a departure from the rules (commit `8e1f24e`), and the codebook gained amendments (up to number 40, commit `21c8148`). The released scripts in `code/prespecified/` and the released codebook are the versions in force when the tabulation was run once (commit `c31c621`); `COMMITS.md` shows which commit fixed which file, and compares every committed version with a file in this folder. The released codebook carries all dated amendments; its states at the earlier commits are in `prereg/history/`, and the earlier states of the scripts are in `code/prespecified/history/`.
3. **Post hoc.** Everything under `code/posthoc/` and `results/posthoc/` was chosen after results had been seen (commit `d76af32` fixed the re-reading batches and the attribute instructions before those readings were run). The report says so wherever it uses these results.

The codebook, the instructions to the primary model and the notes inside the scripts are Japanese originals, released unchanged so that their hashes match the fixed versions. The English translations of the codebook and of those instructions (`*_en.md`) were made after the analysis as reading aids; the originals are the fixed texts. The predictions are released in English translation only. Their Japanese original, fixed at commit `20491ed`, is not in this folder, and `COMMITS.md` gives its SHA-256.

The commit times belong to the author's private repository, whose history is not published, and no outside registry holds them. `COMMITS.md` therefore shows that a released file equals the file fixed at a commit; it cannot show when the commit was made.

## Provenance of the inputs

- `inputs/extradition/extradition_treaties.csv` lists countries with a bilateral extradition treaty in force with the United States. It was built from the note "Extradition agreements" to 18 U.S.C. § 3181 in the 2024 edition of the U.S. Code (Title 18) published by the U.S. Government Publishing Office (govinfo), retrieved 2026-12-04. The State Department's Treaties in Force page returned HTTP 403 and was not used, so the list rests on the Code note alone, which reflects the 2024 edition; later entries into force or terminations were not checked. A country marked "no" is marked so only because the note does not list it. The successor states of Yugoslavia are marked unclear. The two saved HTML pages (the Code page and the 403 response) are not included here.
- `inputs/wci/wci_scores.csv` was recomputed with `inputs/wci/wci_build.py` from the published data of Bruce et al. 2024 (PLOS ONE 19(4):e0297312; CC BY 4.0), whose input is the 92-person file `wci_data.csv` from the paper's OSF project (not copied here). The recomputation reproduces the paper's Table 1 to two decimals; the folder's README lists three small discrepancies with the paper's supplementary tables.

## How to repeat the work

The scripts are released in the author's working layout (`prereg/`, `r1/`, `r2/` side by side). The pre-specified scripts are as they were run. In the post hoc scripts, comments and labels were tidied after the runs and two scripts gained a fixed hash seed (step 5); the scripts were then run again, and no number in their outputs changed. Paths inside them point to that layout and to files that are not released, so they will not run unchanged from this folder.

1. Take the records from `tables/records_public.csv`. Each row has the URL of the public page of the authority that issued the record. Retrieve those pages again. Pages may have changed or disappeared since the retrieval for the report.
2. Cut the text into reading batches with the logic of `code/prespecified/build_chunks.py`.
3. Give the instructions in `prereg/coding_prompt_v1.md` to a language model for each batch, and the instructions in `prereg/second_model_prompt_v1.txt` to a second model. Language-model output is not deterministic, so the counts may differ from those in the report.
4. Merge names with `code/prespecified/merge.py`, then run `analysis.py` and `agreement.py`, and compare with `results/prespecified/`.
5. The post hoc scripts in `code/posthoc/` build on the output of step 4. `posthoc2/p2.py` and `p3.py` restart themselves once with a fixed Python hash seed, because the order of ties and the ends of a few bootstrap intervals in them depend on the iteration order of sets.

The tabulation scripts read the table of individuals and the per-individual model output. Those are not released (see below). To run the scripts as they stand, a reader has to redo the coding in step 3 and build those tables first. We cannot supply a shortcut.

## What is not released, and why

- The table of individuals, the per-individual model output, the name-merging tables and the groups they produced, because they contain personal names.
- The texts of the records and the reading batches built from them, because they contain personal names and are copies of the authorities' pages, which are linked in `tables/records_public.csv`.
- The working sheets, internal notes and drafts' source lists, because they are not part of the evidence and some name individuals.
- The history of the private repository.

If a released file is found to contain a personal name, please tell the author so that it can be removed.

## Licence

- Scripts (everything under `code/`, the build and check scripts under `report/`, and `inputs/wci/wci_build.py`): MIT (`LICENSE`).
- Everything else (the report, the tables, the rules and predictions, the results, the figures and the input tables): CC BY 4.0 (`LICENSE-docs`). `inputs/wci/wci_scores.csv` is derived from the CC BY 4.0 data of Bruce et al. 2024; credit them as well when reusing it.
