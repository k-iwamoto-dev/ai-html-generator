import io
import json
import re
import time
import streamlit as st
from PIL import Image
from google import genai
from google.genai import types
from rag_engine_v2 import build_module_vectorstore, retrieve_candidate_modules

# ページ基本設定
st.set_page_config(page_title="規約準拠 HTML自動生成ツール（RAG搭載版）", layout="wide")
st.title("🎨 デザイン画像 → 共通モジュールHTML 自動生成＆品質検証ツール（RAG搭載版）")
st.caption("デザインカンプを解析し、NumPyベクトル検索で抽出した共通モジュール規約を100%遵守したHTMLを自動構築します。")

# サイドバー：APIキーと定義書の読み込み
with st.sidebar:
    st.header("⚙️ 設定・レギュレーション")
    api_key = st.text_input("Gemini API Key（無料枠対応）", type="password", placeholder="AIzaSy...")
    
    st.subheader("読み込み中の共通モジュール定義")
    try:
        with open("modules.md", "r", encoding="utf-8") as f:
            modules_spec = f.read()
        st.success("modules.md を正常に読み込みました")
        with st.expander("定義書の中身を確認する"):
            st.markdown(modules_spec)
    except FileNotFoundError:
        st.error("同じフォルダに modules.md を配置してください。")
        st.stop()

# 許可されたクラス名のリストを定義書から自動抽出（自動品質チェック用）
allowed_classes = set(re.findall(r'class="([^"]+)"', modules_spec))

def verify_html_compliance(html_code, allowed_class_set):
    """生成されたHTMLに独自クラスやインラインstyleが混入していないか自動検証する関数"""
    errors = []
    if "style=" in html_code:
        errors.append("❌ 規約違反：禁止されているインライン `style` 属性が含まれています。")
    
    used_classes = re.findall(r'class="([^"]+)"', html_code)
    for cls_group in used_classes:
        for cls in cls_group.split():
            if not any(cls in allowed for allowed in allowed_class_set):
                errors.append(f"❌ 規約違反：定義書に存在しない独自クラス `{cls}` が使用されています。")
    return errors

def call_gemini_with_retry(client, contents, config, max_retries=8):
    """503混雑エラー時に自動で待機リトライ＆別モデルへフォールバックする関数"""
    candidate_models = ["gemini-3.6-flash", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]
    last_error = None
    for model_name in candidate_models:
        for attempt in range(max_retries):
            try:
                return client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=config,
                )
            except Exception as e:
                last_error = e
                err_str = str(e)
                if "PerDay" in err_str:
                    st.write(f"🔄 {model_name} の本日無料枠上限に達したため、別モデルへ切り替えます...")
                    break
                elif "503" in err_str or "UNAVAILABLE" in err_str or "429" in err_str:
                    st.write(f"⏳ サーバー混雑中（{model_name}）... 3秒後に自動再試行します（{attempt + 1}/{max_retries}回目）")
                    time.sleep(3)
                else:
                    break
    raise last_error

# メイン画面：左右2カラム構成
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("1. デザイン画像のアップロード")
    uploaded_file = st.file_uploader("デザインカンプ（PNG / JPG）をドラッグ＆ドロップ", type=["png", "jpg", "jpeg"])
    
    if uploaded_file is not None:
        st.image(uploaded_file, caption="アップロードされたデザイン", use_container_width=True)

with col2:
    st.subheader("2. 解析・HTML自動生成の実行")
    if uploaded_file is not None and st.button("🚀 デザインを解析してHTMLを生成する", type="primary"):
        if not api_key:
            st.warning("左側のサイドバーに Gemini API Key（AIzaSy...）を入力してください。")
            st.stop()

        client = genai.Client(api_key=api_key)
        pil_image = Image.open(io.BytesIO(uploaded_file.getvalue()))

        # --- フェーズ0：RAG（NumPyベクトル検索）インデックス構築
        with st.status("RAG（NumPyベクトル検索）構築 ＆ デザイン解析を実行中...", expanded=True) as status:
            st.write("📚 modules.md をベクトル化し、NumPy検索インデックスを構築しています...")
            vectorstore, module_count = build_module_vectorstore("modules.md", api_key)
            st.write(f"✅ ベクトルDB構築完了（登録モジュール数：{module_count}件）")

            # --- フェーズ1：デザイン解析（JSON＋レイアウト特徴抽出） ---
            st.write("🔍 画像からセクションごとのレイアウト特徴とテキストを抽出しています...")
            extract_prompt = """
            あなたは優秀なフロントエンドアーキテクトです。
            添付されたデザイン画像を上から順に解析し、各セクションの「レイアウト特徴（自然言語）」と「テキストデータ」をJSONで抽出してください。

            # 厳守ルール
            1. テキスト内の明示的な改行位置（特にカード内の複数行テキストなど）は、デザイン画像の改行通りに `<br>` タグを入れて抽出すること。
            2. `alt` 属性のテキストには `<br>` タグを入れず、通常のテキストとして抽出すること。
            3. 料金（price）は「月額」や「円（税込）」を含めず、数値とカンマのみ（例："5,720"）を抽出すること。
            4. 注釈リスト（note_items）は、画像内にある※1、※2などの全項目を省略せずすべて配列で抽出すること。

            # 出力JSONフォーマット
            {
              "sections": [
                {
                  "order": 1,
                  "layout_description": "例：ページ最上部の大見出しとリード文のヒーローセクション",
                  "data": { "title": "...", "lead_text": "..." }
                }
              ]
            }
            """
            extract_res = call_gemini_with_retry(
                client=client,
                contents=[extract_prompt, pil_image],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.0,
                ),
            )
            extracted_json = extract_res.text
            parsed_data = json.loads(extracted_json)

            # --- フェーズ1.5：RAGによる動的モジュール検索（Top-3） ---
            st.write("🔎 各セクションのレイアウト特徴から、適合モジュール上位3件をRAG（ベクトル検索）で検索しています...")
            all_search_logs = []
            candidate_blocks = []
            for sec in parsed_data.get("sections", []):
                desc = sec.get("layout_description", "")
                candidates_text, logs = retrieve_candidate_modules(vectorstore, desc, k=3)
                candidate_blocks.append(candidates_text)
                all_search_logs.append({"section": desc, "hits": logs})

            retrieved_spec = "\n\n====================\n\n".join(candidate_blocks)

            # --- フェーズ2：検索されたモジュールのみによるHTML組み立て ---
            st.write("🧩 RAG検索で抽出された正規モジュール定義のみを使い、HTMLを組み立てています...")
            build_prompt = f"""
            あなたは厳格なコーディング規約を遵守するマークアップエンジニアです。
            以下の【RAG検索で抽出された候補モジュール】のHTMLテンプレートのみを使用し、【JSONデータ】を流し込んでHTMLを出力してください。

            # 絶対厳守ルール
            - 定義書に記載のない独自のclass名、id名、style属性は1文字も追加しないこと。
            - JSON内のテキストに含まれる `<br>` タグのみ、デザイン通りの改行再現のためにそのまま出力すること。
            - HTMLコードのみを出力し、```html などのマークダウン記法や解説文は含めないこと。

            # RAG検索で抽出された候補モジュール
            {retrieved_spec}

            # 【JSONデータ】
            {extracted_json}
            """
            build_res = call_gemini_with_retry(
                client=client,
                contents=build_prompt,
                config=types.GenerateContentConfig(
                    temperature=0.0,
                ),
            )
            final_html = build_res.text.strip()
            final_html = re.sub(r"^```html\s*|\s*```$", "", final_html, flags=re.MULTILINE)

            # --- フェーズ3：プログラムによる自動品質チェック ---
            st.write("🛡️ 独自クラス混入・規約違反の自動品質チェックを実行しています...")
            validation_errors = verify_html_compliance(final_html, allowed_classes)
            status.update(label="✅ RAG検索・HTML生成・品質チェックが完了しました！", state="complete", expanded=False)

        # --- 結果の表示（4タブ切り替え） ---
        if not validation_errors:
            st.success("🎉 【品質チェック合格】独自クラス・インラインstyleの混入ゼロ！規約を100%遵守しています。")
        else:
            for err in validation_errors:
                st.error(err)

        tab1, tab2, tab3, tab4 = st.tabs([
            "💻 生成されたHTMLコード",
            "👁️ 簡易プレビュー",
            "🔎 RAG検索ログ（NumPy）",
            "📊 抽出された中間JSON"
        ])
        
        with tab1:
            st.code(final_html, language="html")
            st.download_button(
                label="📥 完成HTMLをダウンロード (output.html)",
                data=final_html,
                file_name="output.html",
                mime="text/html"
            )
        with tab2:
            st.info("※共通CSS（style.css）を自動適用した状態のプレビュー表示です")
            try:
                with open("style.css", "r", encoding="utf-8") as css_file:
                    common_css = css_file.read()
            except FileNotFoundError:
                common_css = ""
            preview_html = f"<style>{common_css}</style>\n{final_html}"
            st.components.v1.html(preview_html, height=910, scrolling=False)
        with tab3:
            st.json(all_search_logs)
        with tab4:
            st.json(parsed_data)
