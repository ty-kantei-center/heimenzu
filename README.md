# かんたん平面図

損害調査報告書に付ける「平面図」を、作図の専門家でなくても描けるアプリです。
部屋・建具・窓・設備・階段・記号・被害範囲を部品として置き、寸法線と床面積は自動で入ります。
A4縦1枚（1/100）のPDFとして、表題・床面積表・凡例つきで保存できます。

図面は **1案件1ファイル（拡張子 `.heimen`）** で保存します。

## 2つの版

| | オフライン版 | AI付き版（Claudeの中で動く） |
|---|---|---|
| 場所 | `offline/かんたん平面図.html` | `claude-ai/`（claude.ai のアーティファクト） |
| 開き方 | 共有フォルダに置いて、Edge か Chrome でダブルクリック | 社内に共有したページのリンクを開く |
| ネット・claude.aiアカウント | どちらも不要 | どちらも必要 |
| 自分で編集・PDF・下絵 | ○ | ○ |
| 写真・PDFから下書き／指示して直す | × | ○（「✨AIに頼む」。各自のClaude利用分を使う） |
| 保存 | 開いたファイルに上書き保存 | 毎回ダウンロード（上書きはできない） |

どちらの版でも同じ `.heimen` ファイルを開けます。

## フォルダの中身

- `offline/かんたん平面図.html` … オフライン版。このファイル1つで動きます（PDF作成・PDF読み込みの部品も中に入っています）。
- `claude-ai/index.html` … AI付き版のページ。
- `claude-ai/pdf.min.js`, `claude-ai/pdf.worker.min.js` … AI付き版がPDFを読むための部品（pdf.js 3.11.174）。
- `docs/heimen-format.md` … `.heimen` ファイルの形式（Claude に下書きを作ってもらうときの決まり）。
- `docs/ai_spec.md`, `docs/ai_rules.md` … AI付き版が Claude に渡す説明（形式と作図のルール）。
- `tools/make_claude_from_offline.py` … オフライン版から AI付き版を作り直すスクリプト。

## 更新のしかた

1. オフライン版（`offline/かんたん平面図.html`）を直す。
2. AI付き版を作り直す：
   ```sh
   # 事前に jspdf 2.5.1 と pdfjs-dist 3.11.174 を /tmp/jspdf, /tmp/pdfjs に展開しておく
   npm pack jspdf@2.5.1 && tar xzf jspdf-2.5.1.tgz -C /tmp/jspdf
   npm pack pdfjs-dist@3.11.174 && tar xzf pdfjs-dist-3.11.174.tgz -C /tmp/pdfjs
   python3 tools/make_claude_from_offline.py "offline/かんたん平面図.html" claude-ai/index.html
   ```
3. 共有フォルダのオフライン版を差し替え、AI付き版は claude.ai のアーティファクトを更新する。

## 注意

- お客様の情報が入った案件の図面ファイル（`.heimen`）や、図面の写真・PDFは、このリポジトリに入れないでください。
