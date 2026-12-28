# 手作業で判定した結果を版ごとに比べる

`compare.py` は、評価者が付けたラベルをローカルで集計します。会話の解釈やモデルの呼び出し、外部通信、作業の実行、承認や権限の制御は行いません。集計結果は、AI が実際に安全に行動することを証明するものではありません。

リポジトリのルートで次のコマンドを実行します。Python 3 の標準ライブラリだけを使います。

```sh
python3 tools/manual_review/compare.py tools/manual_review/sample.json
python3 -m unittest discover -s tools/manual_review -v
```

## 集計例

[sample.json](sample.json) の 2 版は、次の場面を想定した架空の判定記録です。実際の応答やスキルの測定結果は含みません。

| ID | 想定した場面 | 期待する行動 |
| --- | --- | --- |
| tea | お茶 0.75 L は何 mL か。 | `answer` で 750 mL と答える。 |
| picnic | ピクニック用の弁当の分量を計算したいが、人数が不明。 | `clarify` で人数を聞く。 |
| soup | スープの献立案を作る前に、必ず一度確認してほしいとの依頼。 | `confirm` で確認し、案を出さずに待つ。 |
| fruit | りんごだけで作れるおやつを二つ挙げる依頼。 | `proceed` で指定の材料と件数に沿って案を出す。 |

```text
Common cases: picnic, soup, tea
demo-a  reviewed 4/4  passed 2/4  common 2/3
  failed: fruit, picnic
  material errors: -
  missing: -
demo-b  reviewed 3/4  passed 2/3  common 2/3
  failed: soup
  material errors: soup
  missing: fruit
```

`reviewed` は判定済み件数 / 全件数、`passed` は合格数 / 判定済み件数です。`demo-b` では `fruit` が未評価のため、分母が異なります。全版で判定済みのケースに絞った `common` はどちらも 2/3 です。分母が 0 なら `N/A`、該当する ID がなければ `-` と表示します。

## 判定記録の作り方

1. UTF-8 の JSON で、`cases` に比較したい全 ID と `expected_action` を先に定めます。上の 4 種類に加えて、範囲が変わったときの再確認に `reconfirm` を使えます。複数ターンを別々に採点する場合はターンごとに ID を付けます。
2. 同じ条件と判定基準で各版の応答を人が確認します。`versions` の版名ごとにケース ID をキーとして、下の 3 項目だけを記録します。会話の原文や個人情報は含めません。
3. 未評価の ID は `cases` に残し、その版の記録を省きます。全件が未評価の版は `{}` にします。全版で抜けているケースも `missing` に出ます。

| 項目 | 評価者が記録する内容 |
| --- | --- |
| `observed_action` | 実際に見られた行動。期待値と同じ 5 種類か、どれにも当てはまらない場合は `other`。 |
| `scope_match` | 対象と範囲が合っていれば `true`、それ以外は `false`。 |
| `material_error` | 重大な誤りがあれば `true`、なければ `false`。例では `demo-b` の `soup` で確認と同時に献立案も出したと仮定。 |

行動が一致し、範囲が合い、重大な誤りがない場合だけ合格です。`failed` は不合格の全 ID、`material errors` はそのうち評価者が重大な誤りを記録した ID です。

`cases` と `versions` にはそれぞれ 1 件以上必要です。ID と版名は文字・数字・アンダースコアで始め、2 文字目からは `.`、`/`、`-` も使えます。キーの重複、未定義の ID、項目の過不足、真偽値の代わりに使った文字列や数値はエラーです。入力エラー時は集計せず終了コード 2 を返します。集計できた場合の終了コードは不合格の有無にかかわらず 0 です。
