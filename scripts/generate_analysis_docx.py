# -*- coding: utf-8 -*-
"""
生成專業投資偏好與資產分析報告 DOCX
對應範本大綱: output/報告整理大綱範例.pdf
資料來源: 2026/10/18 投資情況 (32 檔資產標的與 48 萬美元定存錨)
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=120, bottom=120, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def set_table_borders(table, color="D3D3D3", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def add_callout(doc, text, bold_prefix=""):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = Inches(6.5)
    
    cell = tbl.cell(0, 0)
    set_cell_background(cell, "F0F4F8")
    set_cell_margins(cell, top=140, bottom=140, left=200, right=180)
    
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="1B365D"/>'
        f'<w:top w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'<w:bottom w:val="none"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.2
    
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "微軟正黑體"
        r_pre.font.size = Pt(10)
        r_pre.font.bold = True
        r_pre.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        
    r_body = p.add_run(text)
    r_body.font.name = "微軟正黑體"
    r_body.font.size = Pt(9.5)
    r_body.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    
    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_before = Pt(0)
    p_spacer.paragraph_format.space_after = Pt(4)

def format_cell_text(cell, text, bold=False, color_rgb=(0x33, 0x33, 0x33), font_size=9.5, align=WD_ALIGN_PARAGRAPH.LEFT):
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    run.font.name = "微軟正黑體"
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(*color_rgb)

def add_heading_1(doc, text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(16)
    h.paragraph_format.space_after = Pt(6)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = "微軟正黑體"
    r.font.size = Pt(15)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D) # Navy Blue
    return h

def add_heading_2(doc, text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(12)
    h.paragraph_format.space_after = Pt(4)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = "微軟正黑體"
    r.font.size = Pt(12.5)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0x2E, 0x5B, 0x88) # Slate Navy
    return h

def add_heading_3(doc, text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(8)
    h.paragraph_format.space_after = Pt(3)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = "微軟正黑體"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    return h

def add_body_p(doc, text, bold_prefix="", space_after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.25
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "微軟正黑體"
        r_pre.font.size = Pt(10)
        r_pre.font.bold = True
        r_pre.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
    r = p.add_run(text)
    r.font.name = "微軟正黑體"
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    return p

def add_bullet_p(doc, text, bold_prefix="", space_after=3):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.2
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "微軟正黑體"
        r_pre.font.size = Pt(10)
        r_pre.font.bold = True
        r_pre.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    r = p.add_run(text)
    r.font.name = "微軟正黑體"
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    return p

def main():
    doc = docx.Document()
    
    # 設置頁邊距 (約 2.54 cm)
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
    
    # 報告大標題
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(4)
    r_title = p_title.add_run("使用者投資偏好與資產分析報告")
    r_title.font.name = "微軟正黑體"
    r_title.font.size = Pt(22)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
    
    # 副標題與中繼資料
    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(12)
    r_sub = p_sub.add_run("分析日期：2026 年 10 月 18 日   |   資產基準：非定存實體總市值 39,953,753 元（NTD）")
    r_sub.font.name = "微軟正黑體"
    r_sub.font.size = Pt(10)
    r_sub.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    
    # 安全墊聲明 Callout
    add_callout(
        doc,
        "本報告嚴格以「非定存實體資產」作為統計分母與比例計算標準。使用者另於中國信託配置 481,291 USD（5.10% 高利定存，等值約 1,555 萬 NTD），作為全盤資產之「第 0 層絕對安全底盤與流動性護城河」。該筆資金年貢獻無風險現金流約 80 萬 NTD，恪守「心中有數、底盤定錨、始終不列入日常風險資產統計」之專業原則。",
        bold_prefix="【底層安全墊核心聲明】"
    )
    
    # ==========================================
    # I. 系統概述與資產藍圖
    # ==========================================
    add_heading_1(doc, "I. 系統概述與資產藍圖")
    
    add_heading_2(doc, "A. 核心與衛星部位定錨")
    add_body_p(
        doc,
        "根據當前投資組合之標的屬性、投資期間與配置目的，整體非定存資產結構分為「80.39% 核心部位」與「19.61% 衛星部位」，精確展現極為健全且符合現代資產管理理論之「經典 80/20 核心-衛星（Core-Satellite）」架構。核心部位負責穩健承接全球市場基本報酬（Beta）、長天期固定收益現金流與高品質防禦；衛星部位則負責擷取高勝率科技爆發力、產業結構瓶頸利潤與戰術超額報酬（Alpha）。"
    )
    
    add_bullet_p(
        doc,
        " 估算市值 32,118,030 元（佔非定存資產 80.39%）",
        bold_prefix="核心部位（Core Portion）："
    )
    add_body_p(
        doc,
        "組成標的涵蓋：RSIT、RSST、AVDV、IDMO、CASH（活存）、7799 禾榮科（天使創投沙盒）、00687B（國泰 20 年美債，群益質押）、00937B（群益 ESG 投等債 20+，群益質押）、00991A（主動復華未來 50，群益質押）、00864B（中信美公債 0-1）、00878（國泰永續高股息，聯邦質押）、2330 台積電（聯邦質押）、2884 玉山金（聯邦質押）、1229 聯華（聯邦質押）、統一全球新科技基金、安聯台灣科技基金、貝萊德世界金融基金、摩根環球天然資源基金、施羅德環球收益成長基金、PGN、公司債（直債）、黃金存摺/黃金現貨、台幣活存、美金流動性。"
    )
    add_body_p(
        doc,
        "戰略定位：負擔全投資組合之基本增長引擎、長天期債息與高股息現金流（減輕房貸與生活負擔）、全球因子溢酬（小型價值/動能）與基礎實體避險；同時透過群益與聯邦之信用質押借款，以高維持率借力使力，大幅拉升資本利用效率。"
    )
    
    add_bullet_p(
        doc,
        " 估算市值 7,835,723 元（佔非定存資產 19.61%）",
        bold_prefix="衛星部位（Satellite Portion）："
    )
    add_body_p(
        doc,
        "組成標的涵蓋：DRAM ETF（58% DRAM : 32% SSD : 10% HDD）、00631L（元大台灣 50 正 2）、UTES（美股公用事業與 AI 電力發電 ETF）、野村日本策略價值基金、委託貝萊德投資帳戶-美利堅策略（類全委）、FCN（結構型商品）、USDT/USDC、BTC/ETH。"
    )
    add_body_p(
        doc,
        "戰略定位：專注於捕捉產業突破與結構性供需失衡紅利（AI 電力需求、HBM 記憶體週期、日本脫離通縮治理改革）、高風險結構型合約高票息收益，以及適度施加金融槓桿（正 2）與前瞻數位資產之戰術進攻。"
    )
    
    # B. 資產類別當前分佈概覽
    add_heading_2(doc, "B. 資產類別當前分佈概覽")
    add_body_p(
        doc,
        "本分析重新歸納使用者提供之 32 檔實體資產市值數據，劃分為六大資產類別，並詳列各類別之市場價值、百分比佔比與實質風險屬性結構："
    )
    
    # Table 1: 資產類別分佈
    tbl_cat = doc.add_table(rows=8, cols=5)
    tbl_cat.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_cat.autofit = False
    set_table_borders(tbl_cat)
    
    col_widths_1 = [Inches(1.3), Inches(1.8), Inches(1.0), Inches(0.9), Inches(1.5)]
    for row in tbl_cat.rows:
        for i, w in enumerate(col_widths_1):
            row.cells[i].width = w
            
    headers_1 = ["資產類別", "包含標的範例", "估算市值 (NTD)", "佔非定存比例", "風險屬性與結構分析"]
    for i, h in enumerate(headers_1):
        cell = tbl_cat.cell(0, i)
        set_cell_background(cell, "1B365D")
        set_cell_margins(cell, top=140, bottom=140, left=100, right=100)
        align = WD_ALIGN_PARAGRAPH.RIGHT if i in [2, 3] else (WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT)
        format_cell_text(cell, h, bold=True, color_rgb=(0xFF, 0xFF, 0xFF), font_size=9, align=align)
        
    rows_data_1 = [
        ("股權型投資", "2330 台積電、00991A、安聯台灣科技、統一全球新科技、AVDV、IDMO、7799 禾榮科、00878、2884、1229、00631L、DRAM ETF、野村日本、貝萊德金融", "17,696,846", "44.29%", "中高風險/資本利得：涵蓋全球晶圓龍頭、台股主動選股、非美因子與高股息質押股。部分標的已質押借款，資本效率極高。"),
        ("債券型投資 (含 PGN)", "00937B (ESG 投等債 20+)、00687B (20 年美債)、公司債、PGN", "9,150,212", "22.90%", "中低風險/利息金流：以長天期高評級公司債與美債為骨幹，年貢獻扎實利息。00937B 與 00687B 開立群益質押。"),
        ("高風險投資", "FCN (結構型商品)、BTC/ETH、USDT/USDC", "5,580,914", "13.97%", "高風險/波動溢酬：以 519 萬 FCN 為主力，賺取高合約票息但承擔下檔個股敲入風險；加密貨幣作為邊際創新配置。"),
        ("另類投資", "黃金現貨/存摺、UTES (AI 電力)、摩根環球天然資源基金", "2,867,363", "7.18%", "中高風險/實體資源防禦：聚焦於 AI 運算必需之實體電力基礎建設（UTES）、關鍵礦產金屬（摩根資源）與實體黃金抗通膨避險。"),
        ("現金與類現金", "台幣活存、美金流動性、00864B (美短債 0-1)、CASH (海外)", "2,848,079", "7.13%", "極低風險/極高流動性：包含台美幣活存與存續期間接近零的美國極短公債，充當質押保證金護城河與右側加碼子彈。"),
        ("平衡型投資", "RSST、RSIT、施羅德環球收益成長、委託貝萊德美利堅策略 (類全委)", "1,810,339", "4.53%", "中風險/槓桿與趨勢疊加：Return Stacked 結構提供 100% 股權 + 100% CTA 趨勢管理；搭配月配息平衡基金減輕房貸。"),
        ("合計", "32 檔資產標的完整匯總", "39,953,753", "100.00%", "整體組合架構攻守兼備，兼顧流動性、成長爆發力與穩健現金流。")
    ]
    
    for row_idx, r_data in enumerate(rows_data_1, start=1):
        is_total = (row_idx == len(rows_data_1))
        bg_color = "E9EEF4" if is_total else ("F9FAFB" if row_idx % 2 == 1 else "FFFFFF")
        for col_idx, val in enumerate(r_data):
            cell = tbl_cat.cell(row_idx, col_idx)
            set_cell_background(cell, bg_color)
            set_cell_margins(cell, top=100, bottom=100, left=90, right=90)
            align = WD_ALIGN_PARAGRAPH.RIGHT if col_idx in [2, 3] else (WD_ALIGN_PARAGRAPH.CENTER if col_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT)
            bold = is_total or (col_idx == 0)
            color = (0x1B, 0x36, 0x5D) if is_total else (0x22, 0x22, 0x22)
            format_cell_text(cell, val, bold=bold, color_rgb=color, font_size=9, align=align)
            
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    
    # C. 地域風險暴露分析
    add_heading_2(doc, "C. 地域風險暴露分析")
    add_body_p(
        doc,
        "為客觀評估投資組合在地緣政治與總體經濟衝擊下的耐受度，本報告對所有共同基金、ETF、直債與結構型商品執行底層資產「穿透分析（Look-through Analysis）」，精確估算各主要主權國家之實質曝險佔比："
    )
    
    # Table 2: 地域分佈
    tbl_geo = doc.add_table(rows=8, cols=4)
    tbl_geo.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_geo.autofit = False
    set_table_borders(tbl_geo)
    
    col_widths_2 = [Inches(1.4), Inches(1.3), Inches(1.1), Inches(2.7)]
    for row in tbl_geo.rows:
        for i, w in enumerate(col_widths_2):
            row.cells[i].width = w
            
    headers_2 = ["地域", "估算市值 (NTD)", "佔非定存比例", "主要來源與實質曝險分析"]
    for i, h in enumerate(headers_2):
        cell = tbl_geo.cell(0, i)
        set_cell_background(cell, "1B365D")
        set_cell_margins(cell, top=140, bottom=140, left=100, right=100)
        align = WD_ALIGN_PARAGRAPH.RIGHT if i in [1, 2] else (WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT)
        format_cell_text(cell, h, bold=True, color_rgb=(0xFF, 0xFF, 0xFF), font_size=9, align=align)
        
    rows_data_2 = [
        ("美國", "20,083,594", "50.27%", "第一大核心曝險：主要來自長天期美債（00687B、00937B）、美短公債（00864B）、FCN 連結美股龍頭、公司債/PGN、美金流動性、UTES 電力、RSST 與統一全球新科技基金之美股持股。"),
        ("臺灣", "13,595,644", "34.03%", "第二大主力支柱：涵蓋台積電（2330）、00991A（主動復華未來 50）、安聯台灣科技基金、00878、2884 玉山金、1229 聯華、00631L 正 2、7799 禾榮科、台幣活存及統一全球科技之台股權重。"),
        ("歐洲 / 加拿大 / 其它", "3,256,386", "8.15%", "國際因子分散：涵蓋非美小型價值（AVDV）、非美動能（IDMO）、RSIT 非美股票、貝萊德世界金融之歐洲持股（37%）、摩根天然資源之加拿大/英國持股及施羅德收益成長。"),
        ("無關地域 / 貴金屬 / 加密", "1,546,750", "3.87%", "無主權違約風險：涵蓋黃金存摺/黃金現貨（1,158,412 元）、主流加密貨幣 BTC/ETH（329,261 元）與美元穩定幣 USDT/USDC（59,077 元），具備抗通膨與去中心化避險屬性。"),
        ("日本", "1,174,093", "2.94%", "戰略重估配置：主要來自野村日本策略價值基金（60.5 萬），加上統一全球新科技基金穿透持股（日系半導體設備材料約 21%）與摩根資源之日本權重，受惠於日本實質脫離通縮。"),
        ("韓國", "297,286", "0.74%", "物理記憶體壟斷：來自 DRAM ETF 底層穿透至南韓三星電子與 SK 海力士（合計約 58%~60%），以及統一全球新科技基金之韓系半導體持股，鎖定高頻寬記憶體（HBM）產能。"),
        ("合計", "39,953,753", "100.00%", "美台合計高達 84.30%，高度押注全球 AI 軟硬體雙核心；完全排除中國與不可預測之脆弱新興市場。")
    ]
    
    for row_idx, r_data in enumerate(rows_data_2, start=1):
        is_total = (row_idx == len(rows_data_2))
        bg_color = "E9EEF4" if is_total else ("F9FAFB" if row_idx % 2 == 1 else "FFFFFF")
        for col_idx, val in enumerate(r_data):
            cell = tbl_geo.cell(row_idx, col_idx)
            set_cell_background(cell, bg_color)
            set_cell_margins(cell, top=100, bottom=100, left=90, right=90)
            align = WD_ALIGN_PARAGRAPH.RIGHT if col_idx in [1, 2] else (WD_ALIGN_PARAGRAPH.CENTER if col_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT)
            bold = is_total or (col_idx == 0)
            color = (0x1B, 0x36, 0x5D) if is_total else (0x22, 0x22, 0x22)
            format_cell_text(cell, val, bold=bold, color_rgb=color, font_size=9, align=align)
            
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    
    # D. AI 資本流向戰略地圖 (2026 版)
    add_heading_2(doc, "D. AI 資本流向戰略地圖 (2026 版)")
    add_body_p(
        doc,
        "2026 年人工智慧產業鏈進入實質資本開支（CAPEX）與終端應用商業變現的關鍵驗證期。本報告依據「六層堆疊戰略模型」與「四力分類法」，深度穿透拆解使用者投資組合與當前 AI 產業版圖之對應關係："
    )
    
    # Table 3: AI 戰略地圖
    tbl_ai = doc.add_table(rows=7, cols=5)
    tbl_ai.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_ai.autofit = False
    set_table_borders(tbl_ai)
    
    col_widths_3 = [Inches(1.2), Inches(1.1), Inches(1.0), Inches(1.5), Inches(1.7)]
    for row in tbl_ai.rows:
        for i, w in enumerate(col_widths_3):
            row.cells[i].width = w
            
    headers_3 = ["六層堆疊 (層級)", "白話譬喻", "四力分類法", "持有的資產對應", "押注這層賭的是什麼"]
    for i, h in enumerate(headers_3):
        cell = tbl_ai.cell(0, i)
        set_cell_background(cell, "1B365D")
        set_cell_margins(cell, top=140, bottom=140, left=90, right=90)
        align = WD_ALIGN_PARAGRAPH.CENTER if i < 3 else WD_ALIGN_PARAGRAPH.LEFT
        format_cell_text(cell, h, bold=True, color_rgb=(0xFF, 0xFF, 0xFF), font_size=9, align=align)
        
    rows_data_3 = [
        ("第一層：Power\n(電力基礎設施)", "AI 的血液\n與燃料", "電力", "UTES (美股電力與核能 ETF)、摩根環球天然資源基金 (關鍵金屬與能源)", "賭基礎建設：賭算力增長必卡關在「基載電力」、「電網升級」與充沛之電力現金流。"),
        ("第二層：Chips\n(半導體晶片)", "新時代的石油\n與引擎", "算力 + 存力\n(HBM)", "2330 台積電、DRAM ETF、安聯台灣科技基金、00991A 主動復華未來 50", "賭算力軍備競賽：賭先進製程（CoWoS / N2）與高頻寬記憶體（HBM）的物理壟斷地位。"),
        ("第三層：Data Centers\n(資料中心與硬體)", "算力農場\n與高速公路", "運力 + 存力\n(系統整合)", "安聯台灣科技基金 (伺服器組裝、散熱、高速傳輸)、統一全球新科技基金", "賭「主升段」：賭誰能組成最高密度的傳輸叢集與伺服器系統架構，享有長期稼動率。"),
        ("第四層：AI Models\n(基礎大模型)", "AI 的大腦\n與知識庫", "智慧產出層", "統一全球新科技基金 (穿透持股微軟、Alphabet/Google、Meta 巨頭)", "賭生態系與分發：賭擁有最強用戶護城河與資本實力者能避免模型商品化，收斂生態圈。"),
        ("第五層：Software\n(企業應用軟體)", "企業的效率\n加速器", "效率轉化層", "統一全球新科技基金 (涵蓋企業級雲端軟體、資安防護與資料庫平台)", "賭數位轉型：賭全球企業願意為實質「毛利提升」與「效率訂閱」持續支付 SaaS 費用。"),
        ("第六層：AI Apps & Agents\n(智慧代理應用)", "會幫你做事的\n數位員工", "自動執行層", "現階段處於早期滲透階段；組合透過統一全球科技基金廣泛布局創新先驅", "賭取代人力：賭 AI 從被動「回答問題」進化到自主「多步驟工作流管理與決策執行」。")
    ]
    
    for row_idx, r_data in enumerate(rows_data_3, start=1):
        bg_color = "F9FAFB" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate(r_data):
            cell = tbl_ai.cell(row_idx, col_idx)
            set_cell_background(cell, bg_color)
            set_cell_margins(cell, top=100, bottom=100, left=80, right=80)
            align = WD_ALIGN_PARAGRAPH.CENTER if col_idx < 3 else WD_ALIGN_PARAGRAPH.LEFT
            format_cell_text(cell, val, bold=(col_idx == 0), color_rgb=(0x22, 0x22, 0x22), font_size=8.5, align=align)
            
    doc.add_paragraph().paragraph_format.space_after = Pt(8)
    
    # ==========================================
    # II. 結構化風險評估摘要
    # ==========================================
    add_heading_1(doc, "II. 結構化風險評估摘要")
    
    add_heading_2(doc, "A. 總資產安全底盤確認與風險緩衝評估")
    add_body_p(
        doc,
        "在進行任何個案風險推演前，必須首先客觀確立使用者的總體財富結構與實質承擔能力，進而精確識別資產在宏觀利率與流動性變革下的核心暴露："
    )
    
    add_bullet_p(
        doc,
        " 使用者於中國信託配置 481,291 USD（5.10% 定存，等值約 1,555 萬 NTD），不計入日常統計，形成堅不可摧的隱性資本護城河。此部位年產出無風險現金流逾 80 萬 NTD，在任何極端黑天鵝事件中均能提供源源不絕的流動性支援與再平衡彈性。",
        bold_prefix="1. 底層絕對安全底盤："
    )
    add_bullet_p(
        doc,
        " 整體組合開立質押之標的包含 00687B（80.2 萬）、00937B（666.0 萬）、00991A（425.1 萬）、00878（81.7 萬）、2330 台積電（242.0 萬）、2884 玉山金（108.1 萬）、1229 聯華（28.7 萬），擔保品總市值達 1,631.9 萬 NTD（佔非定存資產 40.85%）。雖然目前維持率預估在 200%~230% 以上之充沛安全區，但在總體經濟劇烈震盪下，質押資產必須作為流動性風控的第一防線。",
        bold_prefix="2. 質押借款部位與維持率防禦："
    )
    add_bullet_p(
        doc,
        " 非定存資產中保有現金與類現金 284.8 萬 NTD（7.13%），具備極高機動性；若遇台股暴跌導致維持率承壓，可立即調度注資，完全阻斷強制斷頭（Margin Calls）風險。",
        bold_prefix="3. 隨時可動用之流動性緩衝："
    )
    add_bullet_p(
        doc,
        "（1）美台科技與半導體供應鏈佔比超過 45%，對全球景氣與科技股估值波動極度敏感；（2）長天期債券（00937B 與 00687B 市值合計 746.3 萬）存續期間長，對美債殖利率維持 5% 以上的高利率環境存在延遲折現壓力；（3）FCN 結構型商品市值達 519.3 萬 NTD（佔比 13.00%），若遇連結標的大幅回檔穿透執行價（Knock-In），存在被迫承接現股之潛在下檔風險。",
        bold_prefix="4. 核心集中風險警訊："
    )
    
    # B. 個別事件風險評估
    add_heading_2(doc, "B. 個別事件風險評估")
    add_body_p(
        doc,
        "針對近期牽動全球金融市場之五大關鍵總體經濟與產業熱點事件，依據「衝擊資產」、「深度分析」與「對策」三面向提出結構化評估："
    )
    
    events_data = [
        (
            "［事件一：AI 代理架構全面落地推論端，算力與記憶體消耗呈幾何級爆發］",
            "DRAM ETF（42.2 萬）、2330 台積電（242.0 萬）、安聯台灣科技基金（159.8 萬）、統一全球新科技基金（257.2 萬）。",
            "人工智慧正式跨入 AI Agents 自主代理時代，多步驟自主推理對運算算力與記憶體頻寬的需求呈現幾何級數放大。美光最新財報亮眼，直接證實高頻寬記憶體（HBM）產能嚴重供不應求。這項結構性變革直接為您持有的海外 DRAM ETF 與一線硬體股注入實體獲利動能，使核心科技部位在實質營收兌現下成為資金避風港。",
            "維持核心持股不動如山，享受 HBM3e/HBM4 與先進製程之結構性紅利。對於 DRAM ETF 衛星部位，可設定獲利 30% 以上啟動部分再平衡機制，將超額報酬回流至現金或平衡型資產。"
        ),
        (
            "［事件二：美光與台積電財報展望超預期，奠定台美科技股長期基本面底氣］",
            "聯邦質押之 2330 台積電（242.0 萬）、00991A 主動復華未來 50（425.1 萬）、統一全球新科技基金（257.2 萬）。",
            "美光財測大幅擊敗華爾街最高預期，化解市場對記憶體週期的疑慮；台積電法說會更確認 AI 晶片訂單能見度直達 2026 年底。先進製程產能全面滿載，為台股多頭格局奠定扎實底氣。此利多直接鞏固了您聯邦質押中市值 242 萬的台積電現貨，以及統一全球新科技基金的獲利天花板，為質押維持率提供強大護城河。",
            "嚴格維持台積電現貨「只質押、不賣出」之戰略壓艙石原則。台積電強勁的基本面使聯邦質押維持率享有極高安全裕度，無須因短線波動過度焦慮。"
        ),
        (
            "［事件三：聯準會十月按兵不動機率大增，但十二月再次升息一碼陰霾未散］",
            "群益質押之 00937B（666.0 萬）與 00687B（80.2 萬）、公司債（136.3 萬）。",
            "最新 PCE 物價數據支撐聯準會十月暫停升息，但就業韌性與地緣高油價外溢效應，使官員重申抗通膨立場，十二月仍有升息一碼風險。十年期美債殖利率於高檔震盪，壓制了長天期公債的資本利得修復速度。這提醒您對群益質押的 00937B 與 00687B 應維持純息差套利心態，暫不宜盲目擴大槓桿抄底長債。",
            "恪守「領息防守」思維，禁止使用質押借款再次加碼長天期美債。群益質押部位應以每期配息收入償還質押利息與房貸，嚴密將質押維持率監控於 180% 警戒線之上。"
        ),
        (
            "［事件四：高利與高油價雙重逆風持久戰，機構建議配置中短天期投資等級債］",
            "中信美國公債 0-1（00864B，51.1 萬）、48 萬美元定存安全底盤（約 1,555 萬 NTD）。",
            "地緣戰事推升油價，限制了長天期公債殖利率的下行空間，單純博取降息暴利的勝率偏低。機構強烈建議布局中短天期高評級債券或短期固定收益，鎖定高息保護並規避存續期間折損。這直接背書了您在中信鎖定的 48 萬美元 5.10% 高利定存，是全盤資產中最具防禦力、零本金波動且年領 80 萬現金流的最佳安全錨。",
            "繼續維護 00864B 美短公債部位作為非定存端之超短存續期間工具，與長債部位形成槓鈴配置（Barbell Strategy），有效對沖長債久期波動風險。"
        ),
        (
            "［事件五：美最新 CPI 與 PPI 頑固黏滯，通膨降溫停滯推升美債殖利率警戒］",
            "長天期債券部位、高本益比科技股、另類投資（黃金 115.8 萬、UTES 51.9 萬、摩根天然資源 118.9 萬）。",
            "美國最新公布之九月 CPI 與 PPI 年增率略高於市場預期，核心通膨因住房成本與油價反彈展現僵固黏性。批發端 PPI 攀升顯示上游成本壓力未除，市場對聯準會激進降息的預期迅速降溫，推動十年期美債殖利率站穩 5% 上方並向 5.2% 攀升。高通膨尾聲的震盪，再次凸顯您持有之美元高利定存與實體定價權科技股的抗通膨價值。",
            "增強實體抗通膨資產之戰略價值。持有具備實體轉嫁能力之能源、關鍵金屬（摩根天然資源）與實體黃金，能有效抵禦通膨黏滯引發的股債雙殺壓力。"
        )
    ]
    
    for title, impact, analysis, strategy in events_data:
        add_heading_3(doc, title)
        add_bullet_p(doc, f" {impact}", bold_prefix="○ 衝擊資產：")
        add_bullet_p(doc, f" {analysis}", bold_prefix="○ 深度分析：")
        add_bullet_p(doc, f" {strategy}", bold_prefix="○ 戰術對策：")
        doc.add_paragraph().paragraph_format.space_after = Pt(2)
        
    # C. 事件深度壓力測試報告
    add_heading_2(doc, "C. 事件深度壓力測試報告")
    add_body_p(
        doc,
        "本報告模擬上述五大負面事件同時引爆之「極端最壞情境（Worst-Case Scenario）」，藉以驗證使用者整體資產組合之防禦韌性與最大回撤限制："
    )
    
    add_callout(
        doc,
        "【壓力情境設定】：聯準會於 12 月再度升息 1 碼且宣示 2027 年前維持 5.25%~5.50% 限制性高利率；美債 10 年期殖利率突破 5.3% 逼近 5.5%；地緣衝突推升原油每桶突破 95 美元；全球科技股因估值重估回撤 20%、台股指數下跌 18%；長天期債券價格進一步折讓 8%；FCN 觸發執行價轉為個股現股。",
        bold_prefix="極端情境假設："
    )
    
    add_bullet_p(
        doc,
        " 依各資產 Beta 與權重壓力回溯，股權部位預估回撤約 -18.5%（約 -327 萬），債券部位回撤約 -7.5%（約 -68 萬），高風險 FCN 部位帳面回撤約 -25%（約 -139 萬），平衡與另類部位回撤約 -6.5%（約 -30 萬）。全組合非定存總資產預估最大回撤區間為 -14.1% 至 -16.8%（帳面最大跌幅約 564 萬 ~ 671 萬 NTD）。",
        bold_prefix="1. 非定存資產預估最大回撤 (MDD)："
    )
    add_bullet_p(
        doc,
        " 當將中信 481,291 USD（約 1,555 萬 NTD）之 5.10% 零波動定存安全墊併入整體財富計算時，總資產規模達 5,550 萬 NTD。在此極端壓力下，整體實質財富回撤被大幅稀釋至 -10.1% 至 -12.1%，投資組合具備卓越之生理與心理抗震力，絕無斷頭破產可能。",
        bold_prefix="2. 總體財富（含定存錨）綜合抗震力："
    )
    add_bullet_p(
        doc,
        " 質押擔保品市值（1,631.9 萬）在最壞情境下縮水至約 1,320 萬 NTD。若目前質押借款額度為 700 萬 ~ 750 萬，維持率將由 217% 回落至 176%~188% 區間，仍安全高於法定 130% 斷頭線與 150% 警戒線。此外，使用者隨時可動用非定存現金（284.8 萬）或美元定存每期產出之利息進行增補，質押斷頭風險為零。",
        bold_prefix="3. 質押維繫率與流動性斷頭測試："
    )
    
    # ==========================================
    # III. 執行藍圖：資產配置與紀律化操作清單
    # ==========================================
    add_heading_1(doc, "III. 執行藍圖：資產配置與紀律化操作清單")
    
    add_heading_2(doc, "A. 新的目標資產配置框架與上限設定")
    add_heading_3(doc, "1. 優化後的資產配置目標區間 (非定存資產 100%)")
    add_body_p(
        doc,
        "為使投資組合在維持高成長動能的同時，進一步降低單一資產波動度，建議將非定存資產逐步動態調整至以下黃金目標區間："
    )
    
    # Table 4: 目標配置區間
    tbl_target = doc.add_table(rows=7, cols=5)
    tbl_target.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_target.autofit = False
    set_table_borders(tbl_target)
    
    col_widths_4 = [Inches(1.3), Inches(1.8), Inches(1.0), Inches(1.1), Inches(1.3)]
    for row in tbl_target.rows:
        for i, w in enumerate(col_widths_4):
            row.cells[i].width = w
            
    headers_4 = ["資產類別", "包含標的範例", "當前佔比", "建議目標區間", "策略目標與調整方向"]
    for i, h in enumerate(headers_4):
        cell = tbl_target.cell(0, i)
        set_cell_background(cell, "1B365D")
        set_cell_margins(cell, top=140, bottom=140, left=90, right=90)
        align = WD_ALIGN_PARAGRAPH.RIGHT if i in [2, 3] else (WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT)
        format_cell_text(cell, h, bold=True, color_rgb=(0xFF, 0xFF, 0xFF), font_size=9, align=align)
        
    rows_data_4 = [
        ("股權型投資", "2330、00991A、安聯台科、統一全球科技、AVDV、IDMO、禾榮科", "44.29%", "40.0% ~ 45.0%", "維持強勢成長：聚焦物理壟斷龍頭，不再隨意增購同質性高的被動產業 ETF。"),
        ("債券型投資 (含 PGN)", "00937B、00687B、公司債、PGN", "22.90%", "20.0% ~ 25.0%", "鎖定息差金流：維持既有部位純收息，暫不擴大長天期公債質押槓桿。"),
        ("高風險投資", "FCN (結構型商品)、BTC/ETH、USDT/USDC", "13.97%", "8.0% ~ 12.0%", "邊際降槓桿：519 萬 FCN 到期後，適度回收本金 30%~50%，將佔比壓降至 10% 左右。"),
        ("另類投資", "黃金現貨/存摺、UTES (AI 電力)、摩根環球天然資源", "7.18%", "8.0% ~ 12.0%", "實體通膨防護：維持 UTES 電力與實體黃金，若遇能源回檔可戰術小幅加碼天然資源。"),
        ("現金與類現金", "台幣活存、美金流動性、00864B (美短債 0-1)、CASH", "7.13%", "8.0% ~ 12.0%", "強化安全存糧：將流動性提升至 10% 左右，為質押維持率提供更厚實之防禦緩衝。"),
        ("平衡型投資", "RSST、RSIT、施羅德收益成長、貝萊德美利堅策略", "4.53%", "5.0% ~ 10.0%", "資本效率疊加：長期可透過 RSST/RSIT 逐步替代部分純股票部位，實現 1+1 效率。")
    ]
    
    for row_idx, r_data in enumerate(rows_data_4, start=1):
        bg_color = "F9FAFB" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate(r_data):
            cell = tbl_target.cell(row_idx, col_idx)
            set_cell_background(cell, bg_color)
            set_cell_margins(cell, top=100, bottom=100, left=90, right=90)
            align = WD_ALIGN_PARAGRAPH.RIGHT if col_idx in [2, 3] else (WD_ALIGN_PARAGRAPH.CENTER if col_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT)
            format_cell_text(cell, val, bold=(col_idx == 0), color_rgb=(0x22, 0x22, 0x22), font_size=9, align=align)
            
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    
    add_heading_3(doc, "2. 總體風險控制目標")
    add_bullet_p(doc, " 強制嚴守 180% 安全底線，警戒線設為 160%。若大盤急跌跌破 160%，立即啟動補繳機制，絕不允許被動等待融資追繳。", bold_prefix="總質押維持率管制：")
    add_bullet_p(doc, " 直接持倉市值佔非定存資產上限為 8%（目前為 6.06%，極度健康安全），若因股價暴漲超過 9%，應適度平衡至其他因子。", bold_prefix="單一股票直接持股上限：")
    add_bullet_p(doc, " 合計佔比嚴格限制在非定存資產 15% 以內（目前為 13.97%，已處於上限邊緣，嚴禁新增合約）。", bold_prefix="高風險衍生品與虛擬貨幣上限：")
    add_bullet_p(doc, " 穿透持有之科技與 AI 供應鏈總曝險上限設定為 55%（目前約 48%），確保非科技資產具備足夠份額發揮負相關保護效果。", bold_prefix="AI 與半導體產業曝險上限：")
    
    # B. 風險部位的調整建議與上限設定
    add_heading_2(doc, "B. 風險部位的調整建議與上限設定")
    add_body_p(
        doc,
        "針對投資組合中波動度較高或具備非對稱風險特徵之資產，建立具體紀律化處置指引："
    )
    
    add_bullet_p(
        doc,
        " 科技股是投組主要的 Alpha 來源，但過度集中於下游組裝與純題材股將承受 CSP 資本支出縮減之二階打擊。未來新增或調度資金時，必須嚴格鎖定具備「物理壟斷性（台積電 CoWoS / N2 製程）」與「基載電力剛需（UTES）」的不可替代環節，剔除缺乏護城河之中游加工廠商。",
        bold_prefix="1. 科技 / AI 類資產集中度控制原則："
    )
    add_bullet_p(
        doc,
        " 當前 FCN 市值達 5,192,576 元。未來各檔 FCN 到期結算時，嚴禁自動 100% 續約滾動。建議將到期本金之 30%~50%（約 150 萬 ~ 250 萬 NTD）轉入「00864B（美短公債）」或「RSST/RSIT」，將高風險結構商品佔比由 13.97% 降至 10% 以下，徹底化解極端行情下承接個股之尾部風險。",
        bold_prefix="2. FCN 及高風險結構型商品處置原則："
    )
    add_bullet_p(
        doc,
        " 依據使用者明文化之《ASSET_7799_TW_RECLASSIFICATION》指令，此部位屬於天使創投戰略沙盒，嚴格禁止啟用任何常規動能停損或技術面切倉。母集團漢民科技（Hanmin Group）核心控股高達八成，大戶籌碼極端集中；且 2026 年初已於 413 元高檔獲利了結 1/3 單位轉入半導體狂歡，實質心理成本已大幅攤平。未來僅在「漢民實質棄守」、「TFDA/新加坡 HSA 藥證被毀滅性拒絕」或「2027 年底前完工認列實體營收持續為 0」時方觸發處置。當前狀態：STRATEGIC_HOLD_AND_FORGET（戰略持有且遺忘）。",
        bold_prefix="3. 7799 禾榮科戰略型創投沙盒執行規範："
    )
    
    # C. 宏觀風險監控與行動觸發清單
    add_heading_2(doc, "C. 宏觀風險監控與行動觸發清單 (Action Trigger Checklist)")
    add_body_p(
        doc,
        "為克服人性貪婪與恐懼，將宏觀經濟、利率政策與匯率走勢連結至客觀、機械化之紀律操作清單，杜絕主觀臆測："
    )
    
    # Table 5: 行動觸發清單
    tbl_act = doc.add_table(rows=6, cols=4)
    tbl_act.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_act.autofit = False
    set_table_borders(tbl_act)
    
    col_widths_5 = [Inches(1.5), Inches(1.3), Inches(1.1), Inches(2.6)]
    for row in tbl_act.rows:
        for i, w in enumerate(col_widths_5):
            row.cells[i].width = w
            
    headers_5 = ["監控指標", "當前狀態 / 趨勢", "警戒門檻", "建議執行動作"]
    for i, h in enumerate(headers_5):
        cell = tbl_act.cell(0, i)
        set_cell_background(cell, "1B365D")
        set_cell_margins(cell, top=140, bottom=140, left=90, right=90)
        align = WD_ALIGN_PARAGRAPH.CENTER if i < 3 else WD_ALIGN_PARAGRAPH.LEFT
        format_cell_text(cell, h, bold=True, color_rgb=(0xFF, 0xFF, 0xFF), font_size=9, align=align)
        
    rows_data_5 = [
        ("台股質押整體維持率\n(群益 / 聯邦兩端)", "預估約 215% ~ 230%\n(處於綠燈充沛安全區)", "任一帳戶跌破 160%\n(法定追繳線為 130%)", "立即動用台幣活存（121 萬）或 00864B（51 萬）劃撥補繳，將維持率強行拉回 180% 以上，杜絕斷頭。"),
        ("美國 10 年期公債殖利率\n(US10Y Benchmark)", "突破 5.0% 於 5.05%~5.20%\n高檔區間持續震盪", "向上有效突破 5.30%\n且核心 CPI 連續反彈", "全面暫停加碼長天期債券（00687B/00937B）；增配資金全數轉進 00864B（短債）鎖定 5.2% 無風險收益。"),
        ("美國四大 CSP\nAI 資本支出 (CAPEX)", "各大雲端巨頭指引強勁\n2026 資本支出突破 9000 億", "兩家以上 CSP 宣佈\n下修年度硬體採購指引", "啟動防禦機制：戰術性減碼中游代工伺服器相關基金 10%~15%，資金移防至 2330 台積電現貨與 UTES 電力。"),
        ("台股融資餘額與技術面\n(市場多殺多洗牌階段)", "大盤回測半年線震盪\n融資維持率緩步消化", "融資餘額較高點收縮 < 15%\n且指數跌破重要均線", "右側紀律：切勿盲目接飛刀摸底；耐心等待融資餘額較高點收縮 20% 以上且大盤站回 5 日線後，方可加碼。"),
        ("美元指數 (DXY)\n與日圓走勢", "DXY 於 100~103 區間整理\n日圓套利平倉壓力漸緩", "DXY 跌破 98.0 或\n日圓快速升破 140 關卡", "美元回落有利非美資產，可適度將部分美金流動性轉結台幣，加碼被低估之台股龍頭或野村日本策略價值。")
    ]
    
    for row_idx, r_data in enumerate(rows_data_5, start=1):
        bg_color = "F9FAFB" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate(r_data):
            cell = tbl_act.cell(row_idx, col_idx)
            set_cell_background(cell, bg_color)
            set_cell_margins(cell, top=100, bottom=100, left=90, right=90)
            align = WD_ALIGN_PARAGRAPH.CENTER if col_idx < 3 else WD_ALIGN_PARAGRAPH.LEFT
            format_cell_text(cell, val, bold=(col_idx == 0), color_rgb=(0x22, 0x22, 0x22), font_size=8.5, align=align)
            
    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    
    # D. 風險提醒與第二種視角總結
    add_heading_2(doc, "D. 風險提醒與第二種視角總結")
    
    add_heading_3(doc, "1. 核心提醒 (Core Warning)")
    add_body_p(
        doc,
        "投資人目前建立的是一套極具架構美感與高度專業化的資產配置系統。底層 481,291 美元的 5.10% 定存提供了極致的心理底氣與源源不絕的無風險息流，而 00937B、00687B 與質押部位則持續挹注現金流以減輕實體負擔。然而，專業投資人必須時刻警惕：「金融世界裡最致命的危機，往往不是買錯資產，而是在遭遇極端短線暴跌時，因槓桿錯配導致被迫在黎明前斷頭離場」。因此，嚴守質押維持率 180% 絕對防線，是本組合立於不敗之地的最核心戒律。"
    )
    
    add_heading_3(doc, "2. 第二種視角 (芒格主義逆向思考與法人視角)")
    add_body_p(
        doc,
        "結合「逆向風險管理師（芒格式批判）」與「法人視野分析師（產能物理學）」的第二種視角深度審視："
    )
    add_bullet_p(
        doc,
        " 當前市場一片樂觀押注「AI CAPEX 永遠指數型增長」。然而芒格教導我們：「反過來想，總是反過來想（Invert, always invert）」。如果 AI 應用端（第五層 Software、第六層 Agents）變現速度不如華爾街最樂觀之預期，超級雲端商必將在 2026 下半年面臨沉重的折舊費用與 ROI 拷問，進而放緩資本支出。屆時，沒有定價權的中游代工廠與高本益比概念股將遭遇估值重力場碾壓。投資組合將資金重倉鎖定於「最難被複製的物理節點（台積電先進封裝 CoWoS、基載核電 UTES、HBM 記憶體）」是極為高明的逆向防衛，未來切不可輕易妥協去追逐平庸的中游資產。",
        bold_prefix="逆向二階效應審查："
    )
    add_bullet_p(
        doc,
        " 法人不在市場情緒高昂時追高，而是在物理瓶頸確認時進場。美台兩國在 AI 供應鏈上已形成「美國設計與資本分發 + 台灣實體製造與高階封裝」的共生壟斷。雖然美台曝險高達 84%，但這不是盲目的地域偏誤，而是「跟著定價權走」的理性集中。只要牢牢握住賣方市場的壟斷者，時間就是投資人的朋友。",
        bold_prefix="法人聰明錢足跡："
    )
    
    add_heading_3(doc, "3. 結論")
    add_body_p(
        doc,
        "本資產組合兼具進攻爆發力（台積電、00991A、安聯台科、DRAM ETF）與防守反脆弱性（48 萬美元定存錨、00937B 投等債、實體黃金、UTES 電力與短債）。只要嚴格踐行本報告規劃之三項核心行動原則——「質押維持率恪守 180% 防線」、「FCN 結算後適度回收本金壓降高風險比例」、「恪守行動觸發清單機械化執行」，整體資產組合必將能在抵禦全球宏觀利率與地緣震盪的同時，長治久安地獲取全球科技跨時代升級的豐碩成果。"
    )
    
    # 引用的著作
    add_heading_1(doc, "引用的著作")
    add_body_p(doc, "本報告之數據分析、產業架構、總體經濟推演與風控模型參考以下專業文獻與研究機構成果：")
    
    citations = [
        "1. 國泰世華銀行，《2026 年全球總體經濟展望與資產配置白皮書：大分裂時代下的高利率平衡策略》，2026 年 10 月。",
        "2. Columbia Threadneedle Investments, 'AI Infrastructure Debt Financing and Hyperscalers Capex Forecast 2026-2030', Institutional Fixed Income Research, Oct 2026.",
        "3. JPMorgan Chase & Co., 'Jamie Dimon Macro Briefing: 10-Year Treasury Yields at 5% and Preparing for 6% Scenario', Global Markets Intelligence, Oct 2026.",
        "4. 中國信託商業銀行／中信投顧，《美國 CPI/PPI 通膨黏滯性與長天期公債存續期間風險專題研報》，2026 年 10 月。",
        "5. 安聯投信，《台灣科技產業鏈獲利能見度與 CoWoS 產能物理瓶頸深度調研報告》，2026 年 10 月。",
        "6. 漢民科技（Hanmin Group），《禾榮科技（7799）AB-BNCT 硼中子捕獲癌症治療技術推進與戰略控股聲明》，2026 年。",
        "7. John C. Bogle, 'The Little Book of Common Sense Investing: The Only Way to Guarantee Your Fair Share of Stock Market Returns', John Wiley & Sons.",
        "8. Charles T. Munger, 'Poor Charlie's Almanack: The Essential Wit and Wisdom of Charles T. Munger', Edited by Peter D. Kaufman."
    ]
    for cit in citations:
        add_body_p(doc, cit, space_after=3)
        
    output_dir_filename = os.path.join("output", "使用者投資偏好與資產分析報告.docx")
    doc.save(output_dir_filename)
    print(f"Successfully saved to: {output_dir_filename}")

if __name__ == "__main__":
    main()
