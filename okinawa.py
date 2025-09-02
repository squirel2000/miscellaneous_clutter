from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
import urllib.parse

# Register a font that supports Traditional Chinese
pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))

# Create the PDF document
pdf_path = "./okinawa_trip_plan.pdf"
doc = SimpleDocTemplate(pdf_path, pagesize=A4)

# Update styles to use the Chinese font
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='Title-CN', parent=styles['Title'], fontName='STSong-Light'))
styles.add(ParagraphStyle(name='Heading2-CN', parent=styles['Heading2'], fontName='STSong-Light'))
styles.add(ParagraphStyle(name='Normal-CN', parent=styles['Normal'], fontName='STSong-Light'))
styles.add(ParagraphStyle(name='Link-CN', parent=styles['Normal'], fontName='STSong-Light', textColor=colors.blue))

story = []

# Main Title
story.append(Paragraph("沖繩二日行程表（含時間＋導航）", styles["Title-CN"]))
story.append(Spacer(1, 12))

# Day 1
story.append(Paragraph("Day 1 | 8/30 (六) 文化 × 海邊 × 在地美食", styles["Heading2-CN"]))
story.append(Spacer(1, 12))

itinerary_day1 = [
    ["時間", "行程內容", "交通方式", "Google Maps 導航"],
    ["09:15", "抵達那霸機場 (OKA)", "—", "那霸機場"],
    ["09:30", "搭 Yui Rail → 旭橋站 (12 分鐘) → 步行 7 分 → Hotel JAL City Naha 寄放行李", "Yui Rail + 步行", "那霸機場 → Hotel JAL City Naha"],
    ["10:30", "搭 Yui Rail → Omoromachi 站", "Yui Rail 約 10 分鐘", "飯店 → 沖繩縣立博物館・美術館"],
    ["11:00–12:30", "沖繩縣立博物館・美術館 參觀", "步行", "沖繩縣立博物館"],
    ["12:30", "午餐（博物館咖啡廳 或 DFS Galleria）", "步行", "DFS Galleria"],
    ["13:30", "國際通逛街 + Blue Seal 冰淇淋", "步行", "國際通"],
    ["15:00", "搭計程車 → 波上宮", "計程車約 10 分", "國際通 → 波上宮"],
    ["16:30", "回飯店休息", "計程車", "波上宮 → 飯店"],
    ["18:00", "Urizun 晚餐 (已訂位建議)", "步行 or 計程車", "Hotel JAL City Naha → Urizun"],
    ["19:30", "晚餐後散步國際通 + 購物", "步行", "國際通"]
]

# Process Day 1 data to create links
data_day1 = []
header = [Paragraph(cell, styles['Normal-CN']) for cell in itinerary_day1[0]]
data_day1.append(header)

for row in itinerary_day1[1:]:
    processed_row = [Paragraph(cell, styles['Normal-CN']) for cell in row[:3]]
    nav_text = row[3]
    if nav_text not in ["—", "✈️"]:
        query = urllib.parse.quote_plus(nav_text)
        url = f"https://www.google.com/maps/search/?api=1&query={query}"
        link_html = f'<a href="{url}"><u>{nav_text}</u></a>'
        processed_row.append(Paragraph(link_html, styles['Link-CN']))
    else:
        processed_row.append(Paragraph(nav_text, styles['Normal-CN']))
    data_day1.append(processed_row)

table_day1 = Table(data_day1, colWidths=[80, 180, 100, 140])
table_day1.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.lightblue),
    ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
    ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
]))
story.append(table_day1)
story.append(Spacer(1, 24))

# Day 2
story.append(Paragraph("Day 2 | 8/31 (日) 瀨長島 Chill × 國際通最後衝刺 × 機場", styles["Heading2-CN"]))
story.append(Spacer(1, 12))

itinerary_day2 = [
    ["時間", "行程內容", "交通方式", "Google Maps 導航"],
    ["08:00", "早餐 + Check-out → 行李寄放飯店", "—", "Hotel JAL City Naha"],
    ["08:45", "搭計程車 → 瀨長島 Umikaji Terrace（約 20 分鐘）", "計程車", "飯店 → 瀨長島"],
    ["09:15–11:30", "漫步瀨長島、早餐（幸せのパンケーキ 或 海景咖啡廳）", "步行", "Umikaji Terrace"],
    ["11:30", "搭計程車 → 國際通", "計程車", "瀨長島 → 國際通"],
    ["12:00–14:30", "午餐（推薦：遊壽司、花笠食堂）+ 國際通購物", "步行", "遊壽司 / 花笠食堂"],
    ["14:30–15:30", "回飯店拿行李，整理", "步行", "國際通 → 飯店"],
    ["15:45", "搭 Yui Rail → 那霸機場（約 30 分鐘含步行）", "Yui Rail", "飯店 → 那霸機場"],
    ["17:00", "抵達那霸機場 → DFS 取貨、辦理登機", "—", "那霸機場"],
    ["19:55", "搭 BR185 回台灣", "—", "✈️"]
]

# Process Day 2 data to create links
data_day2 = []
header_2 = [Paragraph(cell, styles['Normal-CN']) for cell in itinerary_day2[0]]
data_day2.append(header_2)

for row in itinerary_day2[1:]:
    processed_row = [Paragraph(cell, styles['Normal-CN']) for cell in row[:3]]
    nav_text = row[3]
    if nav_text not in ["—", "✈️"]:
        query = urllib.parse.quote_plus(nav_text)
        url = f"https://www.google.com/maps/search/?api=1&query={query}"
        link_html = f'<a href="{url}"><u>{nav_text}</u></a>'
        processed_row.append(Paragraph(link_html, styles['Link-CN']))
    else:
        processed_row.append(Paragraph(nav_text, styles['Normal-CN']))
    data_day2.append(processed_row)

table_day2 = Table(data_day2, colWidths=[80, 180, 100, 140])
table_day2.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.lightgreen),
    ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
    ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
]))
story.append(table_day2)

# Build and save the PDF
doc.build(story)

print(f"PDF successfully generated at: {pdf_path}")
