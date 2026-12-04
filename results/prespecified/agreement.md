# R1 2 つのモデルの一致（自動生成。agreement.py）

- 両方のモデルが判定した記録: 1891 件
- 2 つ目のモデルの出力が決められた形でなかった記録の割合: 0.001
- 発表が対象か: 一致 0.879、κ 0.756
- 両方が拾った人: 2299（1 次だけ 140、2 つ目だけ 585）
- 型: 一致 0.898、κ 0.693
- 型と下位区分: 一致 0.629、κ 0.575
- 役割: Jaccard の平均 0.451。役割ごとの κ: access_supply 0.162、develop 0.638、intrude 0.385、launder 0.359、market_admin 0.566、negotiate 0.362、operate 0.521、other 0.084、vendor 0.567

対象か（1 次|2 つ目）: {"no|no": 722, "yes|yes": 940, "no|yes": 129, "unclear|no": 4, "yes|no": 89, "unclear|yes": 7}

型（1 次|2 つ目）: {"covert_only|covert_only": 1773, "both|both": 67, "overt_only|overt_only": 203, "covert_only|none": 25, "covert_only|both": 29, "overt_only|both": 47, "both|overt_only": 9, "none|overt_only": 3, "both|covert_only": 28, "overt_only|covert_only": 5, "none|covert_only": 76, "none|none": 22, "covert_only|overt_only": 10, "overt_only|none": 2}
