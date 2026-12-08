# 共通コーディング規約（厳守事項）
1. 独自のclass名やstyle属性は一切追加しないこと。
2. 必ず以下の定義済みモジュール（MOD-01〜MOD-05）のみを組み合わせてHTMLを構築すること。
3. テキスト内の注釈記号（※1など）がある場合は、必ずページ最下部に `MOD-05` を配置すること。

---

## MOD-01：メイン見出し（H2セクションヘッダー）
- **用途**: 各セクションの冒頭に配置する大見出しとサブタイトル。
- **使用条件**: 1セクションにつき1回のみ使用可。
- **HTMLテンプレート**:
```html
<section class="c-section">
  <div class="c-heading-block">
    <h2 class="c-heading-lv2">{{title}}</h2>
    <p class="c-heading-lead">{{lead_text}}</p>
  </div>
</section>
```

---

## MOD-02：2カラム特徴カード（画像＋テキスト）
- **用途**: 製品の特長やメリットを2つ並べて紹介するブロック。
- **使用条件**: 必ず左右2枚セットで使用すること。
- **HTMLテンプレート**:
```html
<div class="c-grid-col2">
  <div class="c-card">
    <figure class="c-card__img"><img src="{{img_path_1}}" alt="{{alt_1}}"></figure>
    <h3 class="c-card__title">{{card_title_1}}</h3>
    <p class="c-card__text">{{card_text_1}}</p>
  </div>
  <div class="c-card">
    <figure class="c-card__img"><img src="{{img_path_2}}" alt="{{alt_2}}"></figure>
    <h3 class="c-card__title">{{card_title_2}}</h3>
    <p class="c-card__text">{{card_text_2}}</p>
  </div>
</div>
```

---

## MOD-03：料金シミュレーション・プラン表
- **用途**: 月額料金やプラン比較を表示するテーブル。
- **使用条件**: 金額表記は必ず半角カンマ区切り・税込表記とする。
- **HTMLテンプレート**:
```html
<div class="c-price-box">
  <p class="c-price-box__label">{{plan_name}}</p>
  <p class="c-price-box__amount">月額 <span class="is-num">{{price}}</span>円（税込）</p>
  <p class="c-price-box__note">{{note}}</p>
</div>
```

---

## MOD-04：CTAボタン（申し込み・詳細リンク）
- **用途**: ユーザーにアクションを促す強調ボタン。
- **HTMLテンプレート**:
```html
<div class="c-btn-wrap">
  <a href="{{url}}" class="c-btn-primary">{{btn_label}}</a>
</div>
```

---

## MOD-05：注釈リスト（ページ下部用）
- **用途**: 本文中の「※1」「※2」に対応する注意事項の列挙。
- **HTMLテンプレート**:
```html
<div class="c-note-box">
  <p class="c-note-box__title">{{note_title}}</p>
  <ul class="c-note-list">
    <li>{{note_item_1}}</li>
    <li>{{note_item_2}}</li>
  </ul>
</div>
```