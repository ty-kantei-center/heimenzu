## ファイル全体（plan の中身）
- house：表題の「〇〇様邸」の〇〇（空欄可）。grid：1マス（910/900/1000）。
- floors："1" と "2" の配列。座標は mm（建物の実寸）。x は右向き、y は下向き。1階と2階は同じ座標系（2階は1階の正しい位置に重なるように）。外壁の左上の角を (0,0) にするとよい。元図面に方位があれば元図面と同じ向きで描き north 記号を置く。

## 要素（どれにも "id"（重ならない短い文字列）を付ける）
- room：部屋（四角）x,y,w,h,name, nowall（true で壁を描かず面積・名前・寸法だけ）。外周が壁の太線になり、床面積は room の合計、寸法線も room の区切りから自動で入る。
- wall：壁の直線 x1,y1,x2,y2
- arc：曲線の壁 x1,y1,x2,y2, b（弦の中点からのふくらみ。符号で向き）, area（"add"/"sub"/"none"）, chord（"hide"/"show"）
- part：建具・窓・設備・階段・記号 k,x,y,r（0/90/180/270）,f（左右反転 true/false）,w,d など
- text：文字 x,y,text,size（180/250/350。1行だけ）
- roof：屋根（下屋）x,y,w,h,dir（"h"/"v"）。建物と重なる部分は自動で隠れる
- water：被害範囲 x,y,w,h か pts[[x,y],…], kind（"水濡れ"など）, col（"#1f6fd1"など）, pat（"hatch"/"cross"/"dots"/"solid"/"none"）
- wline：被害箇所（壁・収納の太線）x1,y1,x2,y2 か pts, kind, col
- shape：図形 s（"line"/"arrow"/"rect"/"rrect"/"ellipse"）。線は x1..y2、四角などは x,y,w,h。lw（6/12/22/40）, dash（"solid"/"dash"/"dot"）, fill（"none"/"white"/"gray"）
- 外形だけ・部屋の境目に壁がない図面は、room を nowall:true にして、壁は wall で描く。

## part の種類（k）
- 建具・窓（壁の線の上に置く。x,y は開口の中心、w は開口の幅。角から少し離す）：door 開き戸, door2 両開き戸, slide 引戸, slide2 引違い戸, fold 折戸, win 引違い窓, fix FIX窓, shutter シャッター, bayBox/bayTrap/bayTrapC/bayBow 出窓（d=出幅, n=枚数・面の数）, cornerWin コーナー出窓（x,y は建物の角, pd=出幅）, casFix/casFixCas 開き窓＋FIX（cw=開き窓の幅）
  - r=0：壁は横向き、開き戸は下（+y）側へ開く。出窓・シャッターは上（-y）側＝外へ出る。r=90：壁は縦、左（-x）へ開く。r=180：上へ開く。r=270：右（+x）へ開く。
  - 吊元（ちょうつがい）：r=0 で左端、r=90 で上端、r=180 で右端、r=270 で下端。f=true で反対側。
- 設備（x,y は壁側の辺の中心、+y 方向に奥行き d。r で向きを変える）：toilet（タンクが壁側, w420 d720）, bath（w1600 d800）, sink（w750 d550）, kitchen（w2550 d650）, fridge（w680 d700）, washer（w640 d640）
- 階段（x,y は全体の中心, w×d）：stairs 直（n=段数）, stairsT 直・上で回る, stairsS 直・下で回る, stairsL/stairsLw L字（踊り場/回り段, sw=通路幅）, stairsU/stairsUw 折り返し, tr=1段の奥行(227.5), dir="up"/"down"。黒丸の起点は r=0 で上側。
- 記号（中心基準, w・d が大きさ）：north 方位（r で北の向き）, entry 入口, cause 原因箇所（赤い×）, crackR/crackB クラック, duct ダクト, snowduct スノーダクト, brk 破断線, label でそばに文字
