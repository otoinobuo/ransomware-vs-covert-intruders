# Fixed commits

Six commits of the author's private repository fixed the rules, the predictions, the instructions and the scripts. For each commit this file gives the full hash, the commit time, and, for every released file that the commit changed, the SHA-256 of the file as committed and of the file in this release that corresponds to that commit. Where a later commit changed the file again, the version of the earlier commit is in a `history/` folder next to the final version, named `<name>.<short hash>.<extension>`. `yes` means the two are byte-identical.

The repository itself and its history are not published, so the commit times cannot be confirmed from outside; the list only lets a reader check that a released file equals the file fixed at that commit.

**Final versions.** Each released final file equals its version at the last commit that changed it among these six. By commit, 420cef8: `code/prespecified/build_chunks.py`, `code/prespecified/second_model.py`, `inputs/extradition/README.md`, `inputs/extradition/extradition_treaties.csv`, `inputs/wci/README.md`, `inputs/wci/wci_build.py`, `inputs/wci/wci_scores.csv`, `prereg/coding_prompt_v1.md`, `prereg/second_model_prompt_v1.txt`; 8e1f24e: `code/prespecified/agreement.py`, `code/prespecified/analysis.py`, `code/prespecified/merge.py`; 21c8148: `prereg/codebook_20261204.md`; c31c621: `results/prespecified/agreement.json`, `results/prespecified/agreement.md`, `results/prespecified/results.json`, `results/prespecified/results.md`; d76af32: `code/posthoc/extra/attr/attr_prompt_v1.txt`, `code/posthoc/extra/make_extra_chunks.py`, `code/posthoc/extra/shuffle/README.md`, `code/posthoc/extra/unread/README.md`.

Rows: 27 yes, 0 no.

## 20491ed (rules and predictions)

- Commit: `20491ed0ab3d3fc3b7e24701248291c8b61498d3`
- Time: 2026-12-04T00:35:44+09:00

| File in this release | SHA-256 as committed | SHA-256 of the release file | Identical |
|---|---|---|---|
| `prereg/history/codebook_20261204.20491ed.md` | `e7bdff2e1e0d7762dcd88b1a18db7eefcb93c021d22ed7baa8b6b579dcfde3cd` | `e7bdff2e1e0d7762dcd88b1a18db7eefcb93c021d22ed7baa8b6b579dcfde3cd` | yes |

`prereg/predictions_20261204.md` (Japanese original) was fixed at this commit with SHA-256 `b29421c386929d7ed26bdb3f1bdf8dd8cd8ba32f8377fb9e60212842871c8852`. It is not in the release; `prereg/predictions_20261204_en.md` is its English translation, so this file cannot be compared here.

1 other file(s) changed in this commit are not part of the release (private working tables, reading batches, model output, internal notes).

## 420cef8 (instructions v1 and tabulation scripts)

- Commit: `420cef8e8ec24705129cd470a9716fbea7e75f94`
- Time: 2026-12-04T01:08:22+09:00

| File in this release | SHA-256 as committed | SHA-256 of the release file | Identical |
|---|---|---|---|
| `code/prespecified/build_chunks.py` | `851aa609f2ea0153ef6c64a2bc168dd1c3f18e30c2fff321605309f87f58eb72` | `851aa609f2ea0153ef6c64a2bc168dd1c3f18e30c2fff321605309f87f58eb72` | yes |
| `code/prespecified/history/agreement.420cef8.py` | `883981505409d9698d937447ebd5d2265b26fc5eeceef55f436ee938a332425d` | `883981505409d9698d937447ebd5d2265b26fc5eeceef55f436ee938a332425d` | yes |
| `code/prespecified/history/analysis.420cef8.py` | `3b9721b71b1f9ea965089405449f537bef6328d74743ecf36438130933235eb5` | `3b9721b71b1f9ea965089405449f537bef6328d74743ecf36438130933235eb5` | yes |
| `code/prespecified/history/merge.420cef8.py` | `54522e3b19ca7197f84bd69ac719e2017fbebf7176a7e14ac0d8c0a8562f5935` | `54522e3b19ca7197f84bd69ac719e2017fbebf7176a7e14ac0d8c0a8562f5935` | yes |
| `code/prespecified/second_model.py` | `cae6b7fe40c7cdafe56bceb5ec1ac73d1e587bd90571e1a7f7dc6d0ca3efb52a` | `cae6b7fe40c7cdafe56bceb5ec1ac73d1e587bd90571e1a7f7dc6d0ca3efb52a` | yes |
| `inputs/extradition/README.md` | `f78085b80a10590e97fb7d85f618ea31a7b470f17880c0efa0ec18eab7117edd` | `f78085b80a10590e97fb7d85f618ea31a7b470f17880c0efa0ec18eab7117edd` | yes |
| `inputs/extradition/extradition_treaties.csv` | `4606f07200ed389544d7a2b56eb95a8c8c03ea8000bc27ff808150ed55e644a2` | `4606f07200ed389544d7a2b56eb95a8c8c03ea8000bc27ff808150ed55e644a2` | yes |
| `inputs/wci/README.md` | `12cba115ebe71c470556634eb77854ca848d7fb5d2dc0f5cbb158289fa757fea` | `12cba115ebe71c470556634eb77854ca848d7fb5d2dc0f5cbb158289fa757fea` | yes |
| `inputs/wci/wci_build.py` | `1fe5f00806d944a0513ba38e1d9a4a3df0cbf4c646a32231a7e9ee7353352175` | `1fe5f00806d944a0513ba38e1d9a4a3df0cbf4c646a32231a7e9ee7353352175` | yes |
| `inputs/wci/wci_scores.csv` | `fa71ffa81a7d7b3cffad7938a4438c1184e434d6678ec5cb91d826de1b525905` | `fa71ffa81a7d7b3cffad7938a4438c1184e434d6678ec5cb91d826de1b525905` | yes |
| `prereg/coding_prompt_v1.md` | `160c05e05f7683ae7da982c49324127217cf6a2e9b126750b0c5a7990c2fe397` | `160c05e05f7683ae7da982c49324127217cf6a2e9b126750b0c5a7990c2fe397` | yes |
| `prereg/history/codebook_20261204.420cef8.md` | `8c8c97c1ad98b21b3b387322394c512561fa6a6b40482be195c4b1b4406df894` | `8c8c97c1ad98b21b3b387322394c512561fa6a6b40482be195c4b1b4406df894` | yes |
| `prereg/second_model_prompt_v1.txt` | `59ff4d3711e667c176289fa1af8065324bbd51b8a9bbcdc6ab0ecb72b9297a56` | `59ff4d3711e667c176289fa1af8065324bbd51b8a9bbcdc6ab0ecb72b9297a56` | yes |

71 other file(s) changed in this commit are not part of the release (private working tables, reading batches, model output, internal notes).

## 8e1f24e (fixes after script review)

- Commit: `8e1f24eb0029474decfcdb8fc78d62588f74eff8`
- Time: 2026-12-04T02:23:09+09:00

| File in this release | SHA-256 as committed | SHA-256 of the release file | Identical |
|---|---|---|---|
| `code/prespecified/agreement.py` | `c9f166bad909247f127af06b3a82c7e64f1efdefc5ca7d1f94acb092905023f1` | `c9f166bad909247f127af06b3a82c7e64f1efdefc5ca7d1f94acb092905023f1` | yes |
| `code/prespecified/analysis.py` | `64cb9592f1f0e59a6accd939b4ebfe8928e8a8a1f69817100c3dbdb58746d854` | `64cb9592f1f0e59a6accd939b4ebfe8928e8a8a1f69817100c3dbdb58746d854` | yes |
| `code/prespecified/merge.py` | `b7c3ff1e2939ef7c00ee28f51e6829495e6ad436027436b00f3a22b26f0d1025` | `b7c3ff1e2939ef7c00ee28f51e6829495e6ad436027436b00f3a22b26f0d1025` | yes |
| `prereg/history/codebook_20261204.8e1f24e.md` | `3f49acf23e2579e771b94bd3d62eda3f50e0f7f0300a6fe00a85266e9f287b86` | `3f49acf23e2579e771b94bd3d62eda3f50e0f7f0300a6fe00a85266e9f287b86` | yes |

3 other file(s) changed in this commit are not part of the release (private working tables, reading batches, model output, internal notes).

## 21c8148 (just before tabulation)

- Commit: `21c814853d7e23a4054a086d51d78cacf2a8f4a8`
- Time: 2026-12-04T03:52:47+09:00

| File in this release | SHA-256 as committed | SHA-256 of the release file | Identical |
|---|---|---|---|
| `prereg/codebook_20261204.md` | `5f638244378fdaacbeab624a7611ffa1e3ade6ff9804ef175255008ae757ae69` | `5f638244378fdaacbeab624a7611ffa1e3ade6ff9804ef175255008ae757ae69` | yes |

149 other file(s) changed in this commit are not part of the release (private working tables, reading batches, model output, internal notes).

## c31c621 (result of the single tabulation run)

- Commit: `c31c621642920bcc4567a01f9641c1e527ce3865`
- Time: 2026-12-04T03:55:55+09:00

| File in this release | SHA-256 as committed | SHA-256 of the release file | Identical |
|---|---|---|---|
| `results/prespecified/agreement.json` | `4d3db0426f2c98781faaa43c86f3c40f55cd6931611be0cb2d45f9111344ec59` | `4d3db0426f2c98781faaa43c86f3c40f55cd6931611be0cb2d45f9111344ec59` | yes |
| `results/prespecified/agreement.md` | `7ccb098036790670cc84649142ded32c695ea917417a3582139dace87478489b` | `7ccb098036790670cc84649142ded32c695ea917417a3582139dace87478489b` | yes |
| `results/prespecified/results.json` | `6ad323ac1c17f2cff45e09557e3374aff9f7e393cfc97c1cbd8a561084450b47` | `6ad323ac1c17f2cff45e09557e3374aff9f7e393cfc97c1cbd8a561084450b47` | yes |
| `results/prespecified/results.md` | `159752acc2e2a74645ab258f138dec97eec8ff946cd7f123b61968f26bb02e4d` | `159752acc2e2a74645ab258f138dec97eec8ff946cd7f123b61968f26bb02e4d` | yes |

7 other file(s) changed in this commit are not part of the release (private working tables, reading batches, model output, internal notes).

## d76af32 (post hoc re-reading batches and attribute instructions)

- Commit: `d76af32dbf8c10fedb6d4563dfbe8580ae75c227`
- Time: 2026-12-04T05:56:21+09:00

| File in this release | SHA-256 as committed | SHA-256 of the release file | Identical |
|---|---|---|---|
| `code/posthoc/extra/attr/attr_prompt_v1.txt` | `0facacc5610b446712089450c9109a2276f4a251818accf84f13e53fd2abdaff` | `0facacc5610b446712089450c9109a2276f4a251818accf84f13e53fd2abdaff` | yes |
| `code/posthoc/extra/make_extra_chunks.py` | `a865e91ef79c6ea37dde82864a58c89d3a8a3f0fc1ea24fc3872883d16e2e9e0` | `a865e91ef79c6ea37dde82864a58c89d3a8a3f0fc1ea24fc3872883d16e2e9e0` | yes |
| `code/posthoc/extra/shuffle/README.md` | `5436269dddd7fcc58ceb503bc7d9ad070f4138d64b592a0b493343cf8129ca57` | `5436269dddd7fcc58ceb503bc7d9ad070f4138d64b592a0b493343cf8129ca57` | yes |
| `code/posthoc/extra/unread/README.md` | `dc2a6bc8ee29b2a9f844e9307d54d3e459e45c193c523a0c64cb273e699a61b7` | `dc2a6bc8ee29b2a9f844e9307d54d3e459e45c193c523a0c64cb273e699a61b7` | yes |

17 other file(s) changed in this commit are not part of the release (private working tables, reading batches, model output, internal notes).
