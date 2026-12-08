import matplotlib.pyplot as plt
import matplotlib.patches as patches

plt.rcParams['font.sans-serif'] = ['Meiryo', 'Yu Gothic', 'Hiragino Sans', 'sans-serif']

fig, ax = plt.subplots(figsize=(8, 13), dpi=150)
ax.set_xlim(0, 800)
ax.set_ylim(0, 1300)
ax.axis('off')
fig.patch.set_facecolor('#F4F6F9')

ax.add_patch(patches.Rectangle((40, 20), 720, 1260, facecolor='#FFFFFF', edgecolor='#E0E4E8', linewidth=1.5))

ax.add_patch(patches.Rectangle((40, 1100), 720, 180, facecolor='#0F4C81'))
ax.text(400, 1205, '超高速 光回線10Gプラン登場', fontsize=24, fontweight='bold', color='#FFFFFF', ha='center', va='center')
ax.text(400, 1145, '自宅のネット環境を劇的に快適にする次世代通信サービス ※1', fontsize=13, color='#E0ECF8', ha='center', va='center')

ax.add_patch(patches.Rectangle((80, 740), 305, 320, facecolor='#F8FAFC', edgecolor='#CBD5E1', linewidth=1.2))
ax.add_patch(patches.Rectangle((100, 910), 265, 130, facecolor='#DCE8F5'))
ax.text(232.5, 975, 'FEATURE 01 IMAGE\n(10Gbps Speed)', fontsize=11, color='#1E3A8A', ha='center', va='center', fontweight='bold')
ax.text(232.5, 875, '圧倒的な通信速度', fontsize=15, fontweight='bold', color='#1E293B', ha='center', va='center')
ax.text(232.5, 805, '最大10Gbpsの高速通信を実現。\n高画質動画やオンライン会議も\nストレスなく快適に利用可能。', fontsize=11, color='#475569', ha='center', va='center', linespacing=1.5)

ax.add_patch(patches.Rectangle((415, 740), 305, 320, facecolor='#F8FAFC', edgecolor='#CBD5E1', linewidth=1.2))
ax.add_patch(patches.Rectangle((435, 910), 265, 130, facecolor='#DCE8F5'))
ax.text(567.5, 975, 'FEATURE 02 IMAGE\n(Free Setup)', fontsize=11, color='#1E3A8A', ha='center', va='center', fontweight='bold')
ax.text(567.5, 875, '工事費実質無料', fontsize=15, fontweight='bold', color='#1E293B', ha='center', va='center')
ax.text(567.5, 805, '今なら新規お申し込み特典で\n初期工事費が実質0円。\n手軽におトクにスタート可能 ※2', fontsize=11, color='#475569', ha='center', va='center', linespacing=1.5)

ax.add_patch(patches.Rectangle((120, 460), 560, 230, facecolor='#FFFBEB', edgecolor='#F59E0B', linewidth=2))
ax.add_patch(patches.Rectangle((120, 640), 560, 50, facecolor='#F59E0B'))
ax.text(400, 665, 'ファミリープラン（戸建て向け）', fontsize=15, fontweight='bold', color='#FFFFFF', ha='center', va='center')
ax.text(400, 575, '月額 5,720円（税込）', fontsize=26, fontweight='bold', color='#B45309', ha='center', va='center')
ax.text(400, 505, '初月無料キャンペーン適用時の標準料金です ※1', fontsize=12, color='#78350F', ha='center', va='center')

ax.add_patch(patches.FancyBboxPatch((180, 320), 440, 80, boxstyle="round,pad=10,rounding_size=15", facecolor='#E11D48', edgecolor='none'))
ax.text(400, 360, 'Webから今すぐ申し込む ＞', fontsize=18, fontweight='bold', color='#FFFFFF', ha='center', va='center')

ax.add_patch(patches.Rectangle((80, 70), 640, 190, facecolor='#F1F5F9', edgecolor='#E2E8F0', linewidth=1))
ax.text(100, 225, '【ご注意事項】', fontsize=12, fontweight='bold', color='#334155', ha='left', va='center')
ax.text(100, 180, '※1 別途、契約事務手数料3,300円（税込）が初回請求時にかかります。', fontsize=11, color='#475569', ha='left', va='center')
ax.text(100, 130, '※2 通信速度はベストエフォート方式であり、実効速度を保証するものではありません。', fontsize=11, color='#475569', ha='left', va='center')

plt.tight_layout(pad=0)
plt.savefig('dummy_design_comp.png', dpi=150, bbox_inches='tight')
print("完了！dummy_design_comp.png を生成しました。")