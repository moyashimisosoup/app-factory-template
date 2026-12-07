# 接続なしの手動モード

1. 本人がAGENTS.mdと必要な仕様（機密を除く）をAIへ提供する。
2. AIが採用済みの申請文を作り、本人がPrivate Factoryへ投稿。重複を本人が確認する。
3. 本人が対象Repo作成を別承認。権限分離が確認できない場合はFACTORY_ENABLEDを設定せず、GitHubのNew repositoryから本人が手動でPrivate Repoを作成する。確認できる場合のみREADMEのprepare/create手順を使用する。
4. AIはコード/差分/テスト手順を生成し、本人が個別Repoに反映。CIと実在/可視性を本人が照合して非公開台帳へ記録。
5. [引継ぎ雛形](../HANDOFF_TEMPLATE.md)を利用。AIへ秘密やPATの値を渡さない。
