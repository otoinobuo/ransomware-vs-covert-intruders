# records_public.csv: list of public records read (1,891 rows)

One row per public record. Built by `r2/make_public_records.py`; counts are asserted there.

- `record_id`: internal record number. `source`: `doj` (US Department of Justice press releases), `sanction` (sanction announcements), `non_us` (non-US agency pages), `non_us_targeted` (non-US pages added by targeted search).
- `record_kind` (sanctions only): `treasury_release` (US Treasury press release), `uk_designation_date` (UK designation date), `list_entry_only` (sanctions-list entry only).
- `date`: publication or listing date as recorded. `url`: page of the public authority that issued the record.
- `in_scope_primary` / `in_scope_second` (`yes`/`no`/`unclear`): whether the record describes in-scope conduct, as judged by the primary and the second language model. These are model judgments, not human or legal determinations; the second model never returned `unclear`.
- `n_persons_in_scope_primary`: number of persons the primary model marked as having in-scope conduct in the record (named or group-level entries).
- `case_ids`: event identifiers (semicolon-separated) of in-scope persons linked to the record, so that records of one case can be grouped.
- Titles, names, aliases, nationalities, ages and actor types are deliberately omitted: the release contains aggregates and links to public sources only, not a list of individuals. A few URLs contain a name in their slug because the authority published them that way.
