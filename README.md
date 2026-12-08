# デザイン画像 × 共通モジュール集規約100%遵守 HTML自動生成ツール（RAG搭載版）

デザインカンプ画像（PNG / JPG）をアップロードするだけで、既存の共通モジュール定義書（`modules.md`）のコーディング規約を **100%遵守したHTMLコード** を自動生成・プレビュー・品質検証するWebアプリケーションです。

## 開発背景・解決したい課題
大規模Webサイト運用において、生成AIにデザイン画像を渡して直接HTMLを書かせると「独自CSSや未定義クラスの勝手な生成」が発生し、現場の厳格なレギュレーションを破壊してしまう課題がありました。
本ツールでは **「マルチモーダルLLMによる構造抽出」＋「RAGによる正規モジュール検索」＋「プログラムによる機械的バリデーション」** を分離した4段階パイプラインを設計することで、規約遵守率100%のHTML自動生成を実現しています。

## システムアーキテクチャ（4段階パイプライン）
1. **PHASE 00｜知識ベース化（`rag_engine_v2.py`）**
   * `modules.md` を `## MOD-` 見出し単位で構造化チャンク分割（HTMLタグ分断を防止）。
   * Google公式埋め込みモデル（`gemini-embedding-001`）と `NumPy` によるコサイン類似度検索インデックスを構築。
2. **PHASE 01｜視覚解析・レイアウト抽出（`app.py`）**
   * マルチモーダルLLM（Gemini API / JSONモード / `temperature=0.0`）により、各セクションの「レイアウト特徴文」と「テキスト・改行位置（`<br>`）・料金・注釈」を構造化抽出。
3. **PHASE 02｜Top-K検索 ＆ HTML組み立て**
   * レイアウト特徴文から適合モジュール上位3件（Top-3）を動的検索し、正規テンプレートのみにデータを流し込んでHTMLを組み立て。
4. **PHASE 03｜決定論的バリデーション ＆ 耐障害制御**
   * Python正規表現で「未定義クラス・インライン `style` 属性の混入」を全件機械検査。
   * API一時混雑（503）・レート制限（429）時の自動リトライおよびマルチモデルフォールバック制御を実装。

## 技術スタック
* **言語・UI**：Python 3.x / Streamlit
* **生成AI・RAG**：Google GenAI SDK（Gemini API / `gemini-embedding-001`）/ NumPy（コサイン類似度検索）
* **画像処理・テスト**：Pillow / Matplotlib（検証用模擬デザインカンプ自動生成）

## ディレクトリ構成
```text
ai-html-generator/
├── app.py                  # Webアプリ本体（Streamlit・4段階パイプライン・品質検証）
├── rag_engine_v2.py        # RAGベクトル検索エンジン（見出し分割・コサイン類似度検索）
├── modules.md              # 共通モジュール定義書（コーディング規約・HTMLテンプレート）
├── style.css               # プレビュー用共通スタイルシート
├── make_dummy.py           # テスト用デザインカンプ自動生成スクリプト
├── dummy_design_comp.png   # 検証用サンプルデザイン画像
├── requirements.txt        # 依存ライブラリ一覧
└── README.md               # 本ドキュメント
```

## ローカル環境での起動方法
```bash
# 1. リポジトリのクローン
git clone https://github.com/k-iwamoto-dev/ai-html-generator.git
cd ai-html-generator

# 2. 依存ライブラリのインストール
pip install -r requirements.txt

# 3. （任意）テスト用デザイン画像の生成
python make_dummy.py

# 4. Webアプリの起動
python -m streamlit run app.py
```
※起動後、画面左サイドバーに **Gemini API Key** を入力し、`dummy_design_comp.png` をアップロードして動作をお試しいただけます。
