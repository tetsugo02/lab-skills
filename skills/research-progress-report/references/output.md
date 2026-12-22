# 出力

Markdown を正本にする．両方に出すときも，内容は Markdown と Notion で同じにする．

## Markdown

```
progress-YYYYMMDD-{会議名}/
├── report.md
├── notes.md                # 控え．読み手には渡さない
└── figures/
    ├── fig1_overview.png   # 報告用
    ├── fig1_overview.pdf   # 論文用
    └── make_figures.py
```

- 置き場所の指定がなければ，作業中のフォルダに作る．
- 画像は相対パスで置き，直後の段落に caption を書く（`assets/template.md` の形）．
- 動画は，代表画面の PNG から mp4 へ link する．直後の段落に同じ形で caption を書く．
  `[![動画1](figures/video1_examples.png)](figures/video1_examples.mp4)`

## Notion

**書き込む前に確認する．** 書き込む先のページと，新規か追記かを伝え，了承を取る．先生と共有しているページかもしれないためである．

1. **書き込む先を決める．** 設定ファイルか依頼にある進捗報告のデータベース（またはページ）に，同じ日付・同じ会議のページがあるかを見る．
   - 空のページがある：そこに書く．
   - 人が書いた内容がある：消さず，置き換えない．どこに足すかを聞く．
   - ない：新しく作る．題と日付の付け方は，設定か過去のページに合わせる．
2. **記法を確かめる．** `notion://docs/notion-flavored-markdown-spec` を取得する．
3. **画像と動画を上げる．** 1 つずつ `notion-create-file-upload` で URL を取り，返された `upload_headers` を付けて，`file` に画像を入れた POST を 1 回送る．返ってきた参照は短時間で切れるので，すぐページに置く．
   Notion のツールに画像を上げる手段がなければ，ほかの Notion 公開用の skill か API が使えるかを見る．どちらもなければ，画像の位置に「画像：ファイル名」と書き，手で入れてもらう必要があると伝える．
4. **変換する．**

| Markdown | Notion |
|---|---|
| `<!-- 省略度 -->` | 書かない |
| `# 題` | ページの題（本文に入れない） |
| 画像と，次の段落の caption | `<image source="…">図1　…</image>` に 1 つにまとめる |
| 動画と，次の段落の caption | mp4 を上げ，`<video source="…">動画1　…</video>` にする．PNG は使わない |
| `- [ ]` の TODOS | そのまま（チェックボックスになる） |
| 表 | パイプ表のまま |
| `## 付録` | `<toggle heading="h2">` に入れて閉じる |
| Notion の記録へのリンク | `<mention url="…">題</mention>` |

   本文に色や絵文字を足さない．図と同じで，意味のない装飾は読み手の負担になる．目次も，本文が短いので付けない．
5. **読み戻す．** 図がすべて表示されるか，caption が図に付いているか，表が崩れていないかを確かめ，URL を返す．
