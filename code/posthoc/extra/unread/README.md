# 読んでいない発表の抜き取り束
取得集合 10,512 件（uuid で重複除去）から 1 次で読んだ 1,728 件（index.json の url と、その uuid）を除いた 8,784 件（読んでいない発表の総数）から、300 件を無作為に抜いた（random.Random(20261204).sample、uuid 順の母集団から）。
r1/build_chunks.py の clean() と 2 万字の切りを import して同じ処理。同じ 4 行の形。ID は 40001〜40300。
43 件ずつ 7 束（最後の束は 42 件）。chunk_u1.txt〜chunk_u7.txt。
1 束の字数は約 14.5〜18.0 万字。
index.json に id・uuid・date・url・title・term（取得に使った検索語）・chunk。
期間（2014 年以降）の絞りはかけていない。
