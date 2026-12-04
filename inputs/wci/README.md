# WCI 再計算 (Bruce et al. 2024, PLOS ONE 19(4):e0297312)
入力は OSF の wci_data.csv（92 人）。`python3 wci_build.py [--s1]` で wci_scores.csv を再生成（--s1 は S1 Indices を取得して照合、pypdf が要る）。97 か国。
類型名（論文表記）: technical = Technical products/services、attacks_extortion = Attacks and extortion、data_identity_theft = Data/identity theft、scams = Scams、cashing_out = Cashing out/money laundering。
式: 類型スコア = 指名ごとの (I+P+TS)/3 の平均（式1）。WCItype = 類型スコア × (指名数/92) × 10（式2）。
WCIoverall = 全指名をまとめた (I+P+TS)/3 の平均 × (全類型の指名数合計/460) × 10。
表記の正規化: "Korea, North"/"Korea North" は North Korea、"Iran " は Iran、国名が空で評価だけある 1 件は除外。国名なしの "--" は無指名。
表 1（15 か国）: 類型別 73 値（Belarus の 2 つの「-」は除く）・I/P/TS 45 値・overall 15 値、計 133 値すべて小数第 2 位まで一致（15 か国中 15 か国）。Romania の I は 7.125 で、論文は 7.12（偶数丸め）。
読み違いの修正: 式 3 を文字どおり「5 類型の式1スコアの平均」（未指名の類型は 0）とすると overall が 15 か国中 0 か国で合わない（Russia 57.43、論文 58.39）。上の「全指名まとめて平均」に直すと全部合う。
S1 Indices（https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0297312.s001 、取得できた）: Table S1〜S6 の計 358 行（97+44+45+54+52+66 か国）のうち 357 行の WCI Score が一致し、6 表とも上位 10 か国の顔ぶれと順位が一致。
合わない点 1: S1 の Table S4 は Cuba の WCI を 9.00 と印字（指名 1 件・全評価 9 なので正しくは 0.98。S1 側の誤植とみられる）。
合わない点 2: S1 Table S1 の Russia の TS は 8.71 だが、論文の表 1 と本再計算は 8.73（S1 内の不一致。WCI Score は同じ）。S4 Russia の TS 欄にも "87" という崩れがある。
合わない点 3: 本文の「類型ごとの指名国数」（41/43/51/49/63）は S1 と本再計算の国数（44/45/54/52/66）と違う。国名の表記ゆれは S1 の "USA"/"UK"/"UAE"/"Sierra Leona" を照合時に読み替えた。
