# 米国と二国間の犯罪人引渡条約が発効している国の一覧（取得日 2026-12-04）
- 出どころ1（Treaties in Force、国務省）: https://www.state.gov/treaties-in-force/ は HTTP 403（"Technical Difficulties"）で取れなかった。回避せず、TIF は未使用。何年版かも不明。応答の HTML は state_gov_treaties-in-force_403_response.html に保存。
- 出どころ2（18 U.S.C. § 3181 の注 "EXTRADITION AGREEMENTS"）: GPO govinfo の 2024 年版 US Code (Title 18) を取得。
  https://www.govinfo.gov/content/pkg/USCODE-2024-title18/html/USCODE-2024-title18-partII-chap209-sec3181.htm （原本 usc3181_govinfo_USCODE-2024.html）。2025 年版は同じ形の URL で未公開（404 ページ）。uscode.house.gov は URL が 404 で取れなかった。
- 読み取り: 注の表をスクリプトで機械的に分解（国名、署名日、発効日、出典）。複数行の国（コンゴ、チェコ、スロバキア、英国、ツバル）は原文を見て手で補正。citation は署名年・発効年・出典のみ。
- 全行 source=usc3181。tif_name 列は TIF を読めていないため、USC の注に書かれた国名を入れた（no の行は空）。
- yes は 116 行 = 国 113 + Hong Kong + European Union + "Yugoslavia"（1901 年条約、承継は "under review" と注記）。EU・香港は国ではないので note に明記。
- no の 16 か国（Russia, China, Ukraine, Belarus, Kazakhstan, Moldova, Iran, North Korea, Vietnam, Armenia, Azerbaijan, Georgia, Kyrgyzstan, Tajikistan, Turkmenistan, Uzbekistan）は「USC の注に載っていない」ことだけが根拠。TIF との突き合わせはできていない。旧ソ連の国に承継の記述は USC 注には無い。
- 旧ユーゴ（Bosnia and Herzegovina, North Macedonia, Montenegro）は注に個別の記載がなく、"Yugoslavia" 行の脚注で「承継国の扱いは検討中」とあるだけなので in_force=unclear（yes/no の規定外）とした。
- 二つの出どころの食い違い: 比較できていない（TIF が取れなかったため）。
- 確かめられなかった点: TIF の版と各国の記載。USC の注は 2024 年版時点の一覧で、その後の発効・失効は未確認。Cuba・Iraq などは注に載っているとおり yes とし、実際に機能しているかは見ていない。
- 通信は User-Agent "research-script"、間隔 1 秒以上。Cornell LII を 1 回取得して確認したが、根拠にはせず保存もしていない。
