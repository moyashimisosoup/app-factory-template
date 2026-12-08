---
name: 新アプリ申請
about: 採用済みのアプリを登録する（まだリポジトリは作成しない）
title: '[APP] '
labels: ''
---
本人が投稿してください。factory-approved は準備ラベルで、作成には本人のprepare/create操作が必要です。認証情報・個人情報は記載しない。公開アプリの場合、名前と説明も公開されます。
<!-- APP_FACTORY_REQUEST_V1 -->
~~~json
{
  "schema_version": 1,
  "repo_name": "replace-this-slug",
  "app_name": "アプリ名",
  "description": "短い説明",
  "visibility": "private",
  "decision": "adopted"
}
~~~
