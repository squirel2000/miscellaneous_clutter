# This script generates a multi-page PDF titled "體適能健身C級_重點筆記與術科檢查表.pdf".
# It includes:
# - Schematic diagrams of anterior, posterior, and side muscle groups.
# - Text pages with muscle tables, exercise breakdowns, and teaching scripts.
# - Links to historical exam papers.
# - A 6-minute checklist for practical exams.
# The script saves the generated PDF to the root directory and prints the file path.

from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
import numpy as np
import textwrap
import os
import tempfile
import atexit
from fontTools.ttLib import TTCollection

from matplotlib import font_manager as fm

# On Debian/Ubuntu, install fonts with:
# sudo apt-get install fonts-noto-cjk fonts-wqy-zenhei
# Then rebuild the font cache:
# fc-cache -f -v

# Preferable CJK fonts to look for on the system
_PREFERRED_CJK = [
    "WenQuanYi Zen Hei", "Noto Sans CJK TC", "Noto Sans CJK SC",
    "Noto Sans CJK JP", "Source Han Sans", "Microsoft JhengHei",
    "AR PL UMing", "AR PL UKai"
]

# track any temporary extracted TTFs so we can remove them on exit
_TEMP_FONT_FILES = []

def _cleanup_temp_fonts():
    for p in _TEMP_FONT_FILES:
        try:
            os.remove(p)
        except Exception:
            pass

atexit.register(_cleanup_temp_fonts)

def _find_and_set_cjk_font(preferred_names=_PREFERRED_CJK):
    """
    Find a CJK-capable font on the system and register a (single-face) TTF with matplotlib.

    If the found font path is a .ttc (TrueType Collection), extract the first face
    into a temporary .ttf file so fontTools' subsetting can operate correctly.
    """
    for fpath in fm.findSystemFonts(fontpaths=None, fontext='ttf'):
        lname = None
        try:
            # Try to get the font's internal name using matplotlib FontProperties
            lname = fm.FontProperties(fname=fpath).get_name()
        except Exception:
            # If that fails, we'll still check the file name
            lname = os.path.basename(fpath)

        # Check preferred names (case-insensitive)
        for pref in preferred_names:
            if pref.lower() in lname.lower():
                chosen_path = fpath

                # If it's a TTC/OTC collection, extract the first face to a temp TTF
                lower = fpath.lower()
                if lower.endswith(".ttc") or lower.endswith(".otc"):
                    try:
                        coll = TTCollection(fpath)
                        # Save the first font in the collection to a temporary ttf file
                        tmp = tempfile.NamedTemporaryFile(suffix=".ttf", delete=False)
                        tmp.close()
                        coll.fonts[0].save(tmp.name)
                        _TEMP_FONT_FILES.append(tmp.name)
                        chosen_path = tmp.name
                    except Exception as e:
                        # fallback: still attempt to use the collection file directly
                        print(f"Warning: couldn't extract TTF from collection {fpath}: {e}. Trying collection file directly.")
                        chosen_path = fpath

                # Register the chosen (single-face) TTF with matplotlib and set it
                try:
                    fm.fontManager.addfont(chosen_path)
                    font_name = fm.FontProperties(fname=chosen_path).get_name()
                    plt.rcParams['font.family'] = font_name
                    plt.rcParams['font.sans-serif'] = [font_name]
                    return font_name, chosen_path
                except Exception as e:
                    # continue searching if registration fails
                    print(f"Warning: failed to register font {chosen_path}: {e}")
                    continue

    return None, None

font_name, font_path = _find_and_set_cjk_font()
if font_name:
    print(f"Using font for CJK rendering: {font_name} ({font_path})")
else:
    # If none found, print instruction; install fonts and rebuild fc-cache
    print("Warning: no preferred CJK font found. Install 'fonts-noto-cjk' or 'fonts-wqy-zenhei' and run fc-cache -f -v.")

cjk_font_props = fm.FontProperties(fname=font_path) if font_path else None

# Ensure minus sign renders correctly and embed TrueType fonts into PDF output
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['pdf.fonttype'] = 42   # embed TrueType fonts in PDF
plt.rcParams['ps.fonttype'] = 42

output_path = "./fitness_notes.pdf"

def text_page(pp, title, paragraphs, font_props=None):
    fig = plt.figure(figsize=(8.27, 11.69))  # A4 in inches
    fig.suptitle(title, fontsize=16, y=0.96, fontproperties=font_props)
    ax = fig.add_axes([0.05, 0.05, 0.9, 0.9])
    ax.axis('off')
    y = 0.9
    for p in paragraphs:
        wrapped = textwrap.fill(p, 100)
        ax.text(0.01, y, wrapped, fontsize=10, va='top', wrap=True, fontproperties=font_props)
        y -= (wrapped.count("\n")+1)*0.035 + 0.02
        if y < 0.12:
            pp.savefig(fig)
            plt.close(fig)
            fig = plt.figure(figsize=(8.27, 11.69))
            fig.suptitle(title, fontsize=16, y=0.96, fontproperties=font_props)
            ax = fig.add_axes([0.05, 0.05, 0.9, 0.9])
            ax.axis('off')
            y = 0.9
    pp.savefig(fig)
    plt.close(fig)

def draw_human_silhouette(ax, offset_x=0):
    # Simple schematic human silhouette using ellipses and rectangles for labeling purposes
    # Head
    head = plt.Circle((0.5+offset_x, 0.88), 0.04, color='black', fill=False, linewidth=1)
    ax.add_patch(head)
    # Torso
    torso = plt.Rectangle((0.42+offset_x, 0.55), 0.16, 0.28, fill=False, linewidth=1)
    ax.add_patch(torso)
    # Pelvis
    pelvis = plt.Rectangle((0.45+offset_x, 0.47), 0.10, 0.08, fill=False, linewidth=1)
    ax.add_patch(pelvis)
    # Arms
    ax.plot([0.42+offset_x, 0.33+offset_x], [0.78, 0.6], color='black')
    ax.plot([0.58+offset_x, 0.67+offset_x], [0.78, 0.6], color='black')
    ax.plot([0.33+offset_x, 0.33+offset_x], [0.6, 0.35], color='black')
    ax.plot([0.67+offset_x, 0.67+offset_x], [0.6, 0.35], color='black')
    # Legs
    ax.plot([0.47+offset_x, 0.47+offset_x], [0.47, 0.12], color='black')
    ax.plot([0.53+offset_x, 0.53+offset_x], [0.47, 0.12], color='black')

def draw_muscle_labels(pp, view, font_props=None):
    fig = plt.figure(figsize=(8.27, 11.69))
    ax = fig.add_axes([0,0,1,1])
    ax.axis('off')
    ax.set_xlim(0,1); ax.set_ylim(0,1)
    ax.text(0.5, 0.97, f"{view} 主要肌群 (示意圖)", ha='center', fontsize=14, fontproperties=font_props)
    draw_human_silhouette(ax)
    # Place some labels for main muscle groups depending on view
    if view == "前面 (Anterior)":
        labels = [
            ("胸大肌\n(Pectoralis Major)", 0.5, 0.78),
            ("腹直肌\n(Rectus Abdominis)", 0.5, 0.66),
            ("股四頭肌\n(Quadriceps)", 0.5, 0.35),
            ("肱二頭肌\n(Biceps brachii)", 0.32, 0.68),
            ("脛前肌\n(Tibialis anterior)", 0.47, 0.18),
            ("三角肌前束\n(Deltoid ant.)", 0.62, 0.76)
        ]
    elif view == "後面 (Posterior)":
        labels = [
            ("背闊肌\n(Latissimus dorsi)", 0.5, 0.74),
            ("豎脊肌\n(Erector spinae)", 0.5, 0.64),
            ("臀大肌\n(Gluteus maximus)", 0.5, 0.5),
            ("股二頭肌\n(Hamstrings)", 0.5, 0.32),
            ("三角肌後束\n(Deltoid post.)", 0.62, 0.74),
            ("腓腸肌\n(Gastrocnemius)", 0.53, 0.18)
        ]
    else: # 側面 lateral
        labels = [
            ("三角肌\n(Deltoid)", 0.65, 0.78),
            ("胸大肌\n(Pectoralis)", 0.45, 0.78),
            ("臀大肌\n(Gluteus Max.)", 0.5, 0.48),
            ("股四頭肌\n(Quadriceps)", 0.5, 0.34),
            ("股二頭肌\n(Hamstrings)", 0.56, 0.34),
            ("腓腸肌\n(Gastrocnemius)", 0.53, 0.18)
        ]
    for (text, x, y) in labels:
        ax.text(x, y, text, fontsize=10, ha='center', va='center', bbox=dict(boxstyle="round,pad=0.3", fc="wheat", alpha=0.9), fontproperties=font_props)
    return fig

# Content generation
with PdfPages(output_path) as pp:
    # Page 1: Title & key links
    title = "體適能健身 C 級 指導員 — 重點筆記、解剖圖與術科檢查表"
    paragraphs = [
        "這份文件包含（1）前三面示意解剖圖（前面/後面/側面）與主要肌群標註、(2) 10 組常考動作的教學語句與動作分解、(3) 歷屆試題下載連結與練習題範例、(4) 術科 6 分鐘完整流程檢查表（Checklist）。",
        "重要官方 / 參考連結（建議先下載歷屆試題練習）：",
        "1) 中華民國健身運動協會 C 級 課程與活動頁：https://www.exercise.org.tw/ 。（請在協會官網查詢可報名的場次）",
        "2) 教育部體育署 / i 運動資訊平台 — 國民體適能指導員 歷屆試題下載（含初級/中級 xlsx）：https://isports.sa.gov.tw/Apps/PFI/PFI03/PFI0340M_01V1.aspx?MENU_PRG_CD=5",
        "3) Wikimedia Commons 示意肌肉圖（可作為速背圖）：https://commons.wikimedia.org/wiki/File:1105_Anterior_and_Posterior_Views_of_Muscles.jpg",
        "4) Britannica — Human muscle system（系統性概念參考）：https://www.britannica.com/science/human-muscle-system",
        "5) 圖像資源（矢量/PNG，若要放入投影片或印製）：Freepik 搜尋 'muscle anatomy'；PNGTree 搜尋 'muscle anatomy'。"
    ]
    text_page(pp, title, paragraphs, font_props=cjk_font_props)
    
    # Pages 2-4: Diagrams anterior/posterior/side
    for view in ["前面 (Anterior)", "後面 (Posterior)", "側面 (Lateral)"]:
        fig = draw_muscle_labels(pp, view, font_props=cjk_font_props)
        pp.savefig(fig)
        plt.close(fig)
    
    # Page: Major muscle groups table (text layout)
    muscles_info = [
        ("胸大肌 (Pectoralis major)", "胸部，推舉動作的主要推力肌。起點: 鎖骨/胸肋骨 停止: 上臂近端(肱骨)", "功能: 上肢水平內收、肩關節內旋、肩屈"),
        ("背闊肌 (Latissimus dorsi)", "背部大肌，划船／下拉動作的主要肌群。", "功能: 肩內收、伸展、內旋"),
        ("三角肌 (Deltoid)", "肩部，分前/中/後束。", "功能: 前束肩屈；中束肩外展；後束肩伸"),
        ("股四頭肌 (Quadriceps)", "大腿前側，膝伸主力。", "功能: 膝伸、股部部分屈曲（髖屈）"),
        ("股二頭肌群 (Hamstrings)", "大腿後側，髖伸與膝彎曲主力。", "功能: 髖伸、膝彎曲"),
        ("臀大肌 (Gluteus maximus)", "臀部，主要髖伸肌。", "功能: 髖伸、外旋"),
        ("腹直肌 (Rectus abdominis)", "腹前側，軀幹屈曲與穩定。", "功能: 軀幹屈曲、腹內壓維持"),
        ("豎脊肌 (Erector spinae)", "脊柱兩側，維持脊柱伸直與姿勢。", "功能: 脊柱伸展、姿勢控制"),
        ("腓腸肌 (Gastrocnemius)", "小腿後側，踝關節屈曲（踮腳）與膝彎曲輔助。", "功能: 足踝蹠屈、膝部分彎曲"),
        ("脛前肌 (Tibialis anterior)", "小腿前側，足背屈主要肌。", "功能: 足背屈、內翻輔助")
    ]
    para = ["主要肌群總表（簡要：功能與粗略起止點 / 作用）："]
    for name, origin, func in muscles_info:
        para.append(f"- {name}：{origin}；{func}")
    text_page(pp, "主要肌群總表（簡要）", para, font_props=cjk_font_props)
    
    # Page: 動作分解（常見健身動作）
    exercises = {
        "深蹲 (Squat)": {
            "主要發力肌群":"股四頭肌、臀大肌、股二頭肌(協同)",
            "穩定肌":"腹直肌、豎脊肌、內收肌群",
            "常見錯誤":"膝蓋內扣、腰椎過度前彎、腳跟離地",
            "教學Cue":"臀部向後坐，膝蓋與腳尖同向，胸椎微展，重量放在腳跟與中足"
        },
        "硬舉 (Deadlift)": {
            "主要發力肌群":"臀大肌、股二頭肌、豎脊肌",
            "穩定肌":"腹橫肌、豎脊肌、肩胛穩定肌",
            "常見錯誤":"腰椎圓背、槓鈴離身過遠、膝蓋過早伸直",
            "教學Cue":"保持脊椎中立，臀部帶動起身，槓鈴靠近脛骨向上拉"
        },
        "推舉/肩推 (Overhead press)": {
            "主要發力肌群":"三角肌、胸大肌上部、三頭肌",
            "穩定肌":"肩胛穩定肌、核心肌群",
            "常見錯誤":"過度前傾、下背過伸、肘位不當",
            "教學Cue":"胸微挺，肩胛固定，肘部在稍前方推起，收緊腹部"
        },
        "划船 (Row)": {
            "主要發力肌群":"背闊肌、菱形肌、肱二頭肌",
            "穩定肌":"豎脊肌、核心肌群、肩胛穩定肌",
            "常見錯誤":"上半身甩動、頸部用力、手臂拉力過早",
            "教學Cue":"胸開，肩胛往後夾，肘部往後拉，保持脊柱中立"
        },
        "伏地挺身 (Push-up)": {
            "主要發力肌群":"胸大肌、三角肌前束、三頭肌",
            "穩定肌":"腹直肌、臀橋、背部伸肌",
            "常見錯誤":"臀部過高或過低、肩胛外展、頸部落下",
            "教學Cue":"身體呈一線，肩胛穩定下沉，胸部靠近地面時吸氣，下壓時呼氣"
        },
        "弓步 (Lunge)": {
            "主要發力肌群":"股四頭肌、臀大肌",
            "穩定肌":"核心、內收肌",
            "常見錯誤":"前膝內扣、前腳跟離地、軀幹前傾",
            "教學Cue":"前腳穩定踏地，後膝輕觸地面，保持軀幹直立"
        },
        "橋式/臀橋 (Glute bridge)": {
            "主要發力肌群":"臀大肌、股二頭肌(協同)",
            "穩定肌":"腹部、髖外側肌群",
            "常見錯誤":"伸髖過度導致腰椎過伸、腳位太遠或太近",
            "教學Cue":"推髖向上感受臀部收縮，保持脊椎中立，勿用反彎腰部完成"
        },
        "引體向上 (Pull-up)": {
            "主要發力肌群":"背闊肌、肱二頭肌",
            "穩定肌":"肩胛穩定肌群、核心",
            "常見錯誤":"擺動借力、肩胛未先下沉、下巴未超出橫桿",
            "教學Cue":"先肩胛下沉，再以背部力量拉起，下巴超過桿面"
        },
        "平板支撐 (Plank)": {
            "主要發力肌群":"腹橫肌、腹直肌",
            "穩定肌":"臀大肌、背伸肌",
            "常見錯誤":"臀部太高或下垂、頸部緊張",
            "教學Cue":"脊柱一線，收緊腹部，想像肚臍貼向脊椎"
        },
        "臥推 (Bench press)": {
            "主要發力肌群":"胸大肌、三頭肌、三角肌前束",
            "穩定肌":"肩胛穩定肌、核心",
            "常見錯誤":"杠鈴路徑不穩、肘部外張過多、下背拱起過高",
            "教學Cue":"腳穩、背微拱，杠鈴路徑往胸中下方移動，收胸肋"
        }
    }
    ex_paras = ["常見健身動作分解（主要發力肌群、穩定肌、常見錯誤與教學Cue）："]
    for ex, info in exercises.items():
        ex_paras.append(f"{ex}：")
        ex_paras.append(f"  主要發力肌群：{info['主要發力肌群']}")
        ex_paras.append(f"  穩定肌：{info['穩定肌']}")
        ex_paras.append(f"  常見錯誤：{info['常見錯誤']}")
        ex_paras.append(f"  教學 Cue：{info['教學Cue']}\n")
    text_page(pp, "常見健身動作分解 x10", ex_paras, font_props=cjk_font_props)
    
    # Page: 10 組常考動作的教學語句（Script）
    scripts = [
        ("深蹲 (Squat)", "「站穩，雙腳與肩同寬，腳尖微外開。吸氣時臀部向後坐，膝蓋與腳尖同向，下至大腿平行或可接受之範圍。呼氣站起，用臀部與大腿前側發力。」"),
        ("硬舉 (Deadlift)", "「雙腳與髖同寬，膝微彎，雙手握住槓鈴，保持脊柱中立，臀部向後並以臀腿帶動，槓鈴沿小腿上升，站立頂端擠壓臀部。」"),
        ("伏地挺身 (Push-up)", "「手掌置於胸略下方，身體一線，肩胛穩定向下，向下時胸部接近地面，透過胸肌與三頭肌發力推起。」"),
        ("臥推 (Bench press)", "「腳踩穩地面，肩胛夾緊，杠鈴下降至胸中下方，胸部發力推起，保持手腕中立。」"),
        ("划船 (Row)", "「膝微彎，上半身微前傾，先夾肩胛，再用背闊肌與菱形肌拉動，肘部朝後方拉近身體。」"),
        ("引體向上 (Pull-up)", "「先下沉肩胛提升張力，再用背闊肌拉起，確保下巴超過橫桿，控制下放。」"),
        ("弓步 (Lunge)", "「大步向前，後膝輕觸地面，前膝不超過腳尖，保持軀幹直立，前腿用力站起。」"),
        ("橋式/臀橋 (Glute bridge)", "「躺平膝彎曲，腳跟踩地，推動髖部向上，感受臀部收縮至頂點，勿過度伸展腰椎。」"),
        ("平板支撐 (Plank)", "「前臂撐地或手掌撐地，收腹，臀部與肩在一線，保持呼吸均勻。」"),
        ("側平舉 (Lateral raise)", "「站立，手臂微彎，從側方抬起至與地面平行，使用三角肌中束，避免借力揮動。」")
    ]
    script_paras = ["10 組常考動作教學短句（可直接背誦或套用）："]
    for name, s in scripts:
        script_paras.append(f"- {name}：{s}")
    text_page(pp, "教學語句範例 x10", script_paras, font_props=cjk_font_props)
    
    # Page: 術科 6 分鐘完整流程檢查表（Checklist）
    checklist = [
        "術科 6 分鐘完整流程檢查表（建議模擬用，考場上逐項核對）：",
        "□ 開場自我介紹（姓名、今天流程與安全提醒）",
        "□ 確認學員/考官無不適（詢問痛症、禁忌）",
        "□ 中心姿勢示範與講解（站姿、重心、脊柱中立）",
        "□ 上半身示範動作（選1）：伏地挺身 / 臥推 / 推舉（包含示範+口令）",
        "□ 下半身示範動作（選1）：深蹲 / 弓步 / 臀橋（包含示範+口令）",
        "□ 動作糾錯示範（至少 1 次，針對常見錯誤給出修改方式）",
        "□ 伸展／放鬆動作（簡短 30-60 秒示範）",
        "□ 時間掌控（整個流程控制在考官要求時間，例如 6 分鐘左右）",
        "□ 教學用語清楚、有節奏（避免長時間停頓）",
        "□ 結尾詢問（是否有問題）並謝謝考官/學員"
    ]
    text_page(pp, "術科 6 分鐘流程檢查表（Checklist）", checklist, font_props=cjk_font_props)
    
    # Page: 歷屆試題與模擬題來源說明 + 範例練習題（10 題）
    practice = [
        "歷屆試題下載（請至下列官方頁面下載 xlsx 檔練習）：",
        "1) i 運動資訊平台（教育部體育署）歷屆試題（含初級/中級）：https://isports.sa.gov.tw/Apps/PFI/PFI03/PFI0340M_01V1.aspx?MENU_PRG_CD=5",
        "2) 中華民國健身運動協會活動頁（課程與考核公告）：https://www.exercise.org.tw/",
        "3) Wikimedia Commons 肌肉示意圖： https://commons.wikimedia.org/wiki/File:1105_Anterior_and_Posterior_Views_of_Muscles.jpg",
        "",
        "範例練習題（10 題，為模擬題型練習）:",
        "1. 哪一個肌群為深蹲主要的伸展肌？ (A) 股四頭肌 (B) 臀大肌 (C) 腓腸肌 (D) 三角肌",
        "2. 在硬舉開始階段，哪一個動作最重要以避免腰椎負擔？ (A) 膝蓋完全伸直 (B) 保持脊柱中立 (C) 抬頭仰望 (D) 膝蓋內扣",
        "3. 推舉時，哪一個肌群為主要的推進者？ (A) 股四頭肌 (B) 三角肌 (C) 胸大肌 (D) 背闊肌",
        "4. 平板支撐主要訓練哪一個肌群？ (A) 腹直肌/腹橫肌 (B) 臀大肌 (C) 股二頭肌 (D) 背闊肌",
        "5. 何者不是肩關節的主要活動方向？ (A) 屈曲 (B) 伸展 (C) 內收 (D) 旋後",
        "6. 伏地挺身時身體呈現一條直線，主要要避免哪個錯誤？ (A) 臀部過高 (B) 眼睛閉上 (C) 手腕微彎 (D) 呼吸停滯",
        "7. 哪一個肌群為引體向上的主要發力肌群？ (A) 胸大肌 (B) 背闊肌 (C) 腹直肌 (D) 股四頭肌",
        "8. 在術科示範中，若發現學員膝蓋內扣，教練應如何指導？ (A) 加快速度 (B) 提醒膝蓋向腳尖方向推 (C) 讓學員停止呼吸 (D) 讓學員放鬆背部)",
        "9. 哪一個選項屬於等張收縮？ (A) 靜止姿勢保持 (B) 舉重時肌肉縮短/伸長 (C) 肌肉在固定長度收縮 (D) 無法收縮)",
        "10. 在示範動作時接觸學員身體進行矯正，應先做什麼？ (A) 直接協助改動作 (B) 先徵得同意 (C) 先離開 (D) 大聲指責)"
    ]
    text_page(pp, "歷屆試題連結 & 模擬練習題", practice, font_props=cjk_font_props)
    
    # Final page: 考前提醒與如何使用本PDF
    final_para = [
        "考前提醒：",
        "1) 強烈建議實際到健身房對練術科並錄影回看；2) 把您常用的教學語句印出或貼在身邊反覆練習；3) 下載 i 運動資訊平台的歷屆試題 xlsx 做至少 3 套完整模擬；4) 考前保持充足睡眠與適度放鬆。",
        "若你想要，我可以：",
        "A) 把「術科檢查表」做成可列印的 A4 檔（單頁），B) 幫你把 10 組動作的教學 script 轉成逐句提示卡，C) 將本 PDF 內容延伸為 4 週詳細學習計畫並出每日任務。請告訴我要哪一項。"
    ]
    text_page(pp, "考前提醒與後續服務 (可選)", final_para, font_props=cjk_font_props)
    
# Print out path for download
print("Saved PDF to:", output_path)
os.listdir(".")
