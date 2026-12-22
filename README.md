# lab-skills

研究室の日常の文書を作る [Agent Skills](https://agentskills.io) です．Claude Code，Codex，Cursor，Gemini CLI など，`SKILL.md` を読める agent で使えます．

*Agent Skills for research labs: progress reports and meeting minutes that a busy supervisor can read once and understand. The output is in Japanese, with paper-ready figures labelled in English.*

| skill | できること |
|---|---|
| [`research-progress-report`](skills/research-progress-report/SKILL.md) | 実験の記録から，前提を忘れた先生にも伝わる進捗報告を作る．図と動画のスタイルも統一する |
| [`lab-minutes`](skills/lab-minutes/SKILL.md) | 文字起こしやメモから，決定・TODOS・未決を分けた議事録を作る |

![図の例](examples/progress-report/figures/fig2_success.png)

例（架空の研究）：[進捗報告](examples/progress-report/report.md)，[文字起こし](examples/minutes/transcript.txt) → [議事録](examples/minutes/minutes.md)

## 導入

```bash
npx skills add tetsugo02/lab-skills
```

入れる agent は，表示される一覧から選べます．指定することもできます．

```bash
npx skills add tetsugo02/lab-skills -g -a claude-code -a codex -a cursor
```

片方だけ入れる場合：

```bash
npx skills add tetsugo02/lab-skills --skill lab-minutes
```

更新：

```bash
npx skills update
```

## 使い方

agent に普段の言葉で頼みます．

- 「今週の進捗報告を作って」
- 「この文字起こしを議事録にして」
- 「省略度 3 にして」「背景だけ 2 にして」「もっと短く」

### 省略度

読み手がもう知っていることを，どれだけ省くかを 1〜5 で選べます．大きいほど短く，既定は 4 です．作ったあとでも変えられます．

| 省略度 | 想定する読み手 |
|---|---|
| 1 | この研究を初めて読む人 |
| 2 | 分野は近いが，この研究は知らない人 |
| 3 | 研究は知っているが，前回の内容を忘れた人 |
| **4** | 目的とやり方のあらましが要るが，前回の決定は共有済みの人 |
| 5 | 毎週議論している人 |

### 決まっているスタイル

- 句読点は「，．」．専門用語は英語の原文（decoder，prior，token）．見出しは体言止め．
- 図は Arial 9 pt，論文の段の幅，意味ごとに固定した配色．PNG と PDF を書き出す．
- 前の MTG で合意したこと，図を見れば分かること，当たり前のことは書かない．

変えたい場合は，fork して [`references/style.md`](skills/research-progress-report/references/style.md) と [`scripts/figstyle.py`](skills/research-progress-report/scripts/figstyle.py) を直してください．

## 設定（任意）

Notion の保存先などは，`~/.config/lab-skills/config.yaml` か，プロジェクトの `.lab-skills.yaml` に書けます．skill を更新しても消えません．項目は [`config.md`](skills/research-progress-report/references/config.md) にあります．

## 必要なもの

| 使う機能 | 必要なもの |
|---|---|
| 本文の作成 | なし |
| 表記と構成の点検 | Python 3.9 以上 |
| 図 | Python 3.9 以上，matplotlib（`uv` があれば自動で入る） |
| 動画 | 上に加えて ffmpeg |
| Notion への出力 | [Notion MCP](https://mcp.notion.com/mcp)．書き込む前に必ず確認する |

## 開発

```bash
python3 -m unittest discover tests
```

`references/style.md`，`references/config.md`，`scripts/check_style.py` は 2 つの skill で同じ内容です．skill は 1 つずつ導入されるので，それぞれに同じファイルを置いています．直すときは両方を直してください（テストが確かめます）．

## License

[MIT](LICENSE)
