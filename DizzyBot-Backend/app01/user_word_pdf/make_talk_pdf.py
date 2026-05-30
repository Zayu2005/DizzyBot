from itertools import zip_longest
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

def build_pdf_with_outer_frame(
    questions,
    answers,
    name,
    age,
    gender,
    summary,
    title="医患交流信息",
    output_path="/home/li/Python/src/Django/my_new_com/app01/reslut_template/result/医患交流信息.pdf",

):
    pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5"))
    body_font = "STSong-Light"
    bold_font = "HeiseiKakuGo-W5"

    primary   = colors.HexColor("#2B6CB0")
    border    = colors.HexColor("#C9DAF8")
    header_bg = colors.HexColor("#E9F0FF")
    pair_bg   = colors.HexColor("#F7FAFF")
    white     = colors.white

    ss = getSampleStyleSheet()
    styles = {
        "title": ParagraphStyle(name="TitleCN", parent=ss["Title"], fontName=bold_font,
                                fontSize=22, leading=26, textColor=primary, alignment=1),
        "header": ParagraphStyle(name="HeaderText", parent=ss["Normal"], fontName=bold_font,
                                 fontSize=12.5, leading=18, textColor=primary),
        "body": ParagraphStyle(name="BodyCN", parent=ss["Normal"], fontName=body_font,
                               fontSize=12, leading=18),
        "qbold": ParagraphStyle(name="QBold", parent=ss["Normal"], fontName=bold_font,
                                fontSize=12, leading=18),
        "ans": ParagraphStyle(name="Ans", parent=ss["Normal"], fontName=body_font,
                              fontSize=12, leading=18, leftIndent=18),
    }

    left, right, top, bottom = 48, 48, 54, 54
    doc = SimpleDocTemplate(output_path, pagesize=A4,
                            leftMargin=left, rightMargin=right,
                            topMargin=top, bottomMargin=bottom)
    page_w, page_h = A4
    avail_w = page_w - left - right

    story = []
    story.append(Paragraph(title, styles["title"]))
    story.append(Spacer(1, 6))

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    info_data = [
        [Paragraph("患者基本信息", styles["header"]), "", "", ""],
        [Paragraph(f"时间：{now_str}", styles["body"]),
         Paragraph(f"姓名：{name}", styles["body"]),
         Paragraph(f"年龄：{age}", styles["body"]),
         Paragraph(f"性别：{gender}", styles["body"])],
    ]
    info_col_widths = [avail_w*0.40, avail_w*0.22, avail_w*0.18, avail_w*0.20]
    info_table = Table(info_data, colWidths=info_col_widths, hAlign="LEFT")
    info_table.setStyle(TableStyle([
        ('SPAN', (0,0), (-1,0)),
        ('BACKGROUND', (0,0), (-1,0), header_bg),
        ('BACKGROUND', (0,1), (-1,1), white),
        ('BOX', (0,0), (-1,-1), 1, border),
        ('INNERGRID', (0,1), (-1,1), 0.6, border),
        ('LEFTPADDING',  (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING',   (0,0), (-1,-1), 6),
        ('BOTTOMPADDING',(0,0), (-1,-1), 6),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 10))

    qa_rows = [[Paragraph("医患问答记录", styles["header"])]]
    for i, (q, a) in enumerate(zip_longest(questions, answers, fillvalue=""), start=1):
        qa_rows.append([Paragraph(f"问{i}：{q}", styles["qbold"])])
        qa_rows.append([Paragraph(f"答{i}：{a}", styles["ans"])])

    qa_table = Table(qa_rows, colWidths=[avail_w], hAlign="LEFT")
    tbl_style = [
        ('BACKGROUND', (0,0), (-1,0), header_bg),
        ('BOX', (0,0), (-1,-1), 1, border),
        ('LEFTPADDING',  (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ('TOPPADDING',   (0,0), (-1,-1), 6),
        ('BOTTOMPADDING',(0,0), (-1,-1), 6),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]
    total_pairs = len(questions)
    for pair_idx in range(1, total_pairs + 1):
        q_row = 1 + (pair_idx - 1) * 2
        a_row = q_row + 1
        bg = pair_bg if (pair_idx % 2 == 0) else white
        tbl_style.append(('BACKGROUND', (0, q_row), (-1, q_row), bg))
        tbl_style.append(('BACKGROUND', (0, a_row), (-1, a_row), bg))
        tbl_style.append(('LINEBELOW', (0, q_row), (-1, q_row), 0.5, border))  
        tbl_style.append(('LINEBELOW', (0, a_row), (-1, a_row), 0.6, border))  
    qa_table.setStyle(TableStyle(tbl_style))
    story.append(qa_table)

    story.append(Spacer(1, 10))

    if summary is None:
        summary_text = "（此处填写总结）"
    elif isinstance(summary, (list, tuple)):
        summary_text = "<br/>".join(f"• {str(s)}" for s in summary)
    else:
        summary_text = str(summary).replace("\n", "<br/>")

    summary_rows = [
        [Paragraph("患者情况总结", styles["header"])],
        [Paragraph(summary_text, styles["body"])],
    ]
    summary_table = Table(summary_rows, colWidths=[avail_w], hAlign="LEFT")
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), header_bg),
        ('BACKGROUND', (0,1), (-1,1), white),
        ('BOX', (0,0), (-1,-1), 1, border),
        ('LEFTPADDING',  (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ('TOPPADDING',   (0,0), (-1,-1), 6),
        ('BOTTOMPADDING',(0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(summary_table)

    frame_margin = 24
    outer_color = colors.HexColor("#2B6CB0")
    line_w = 1.6
    def draw_outer_frame(canvas, _doc):
        canvas.saveState()
        canvas.setStrokeColor(outer_color)
        canvas.setLineWidth(line_w)
        x = frame_margin
        y = frame_margin
        w = page_w - 2 * frame_margin
        h = page_h - 2 * frame_margin
        canvas.roundRect(x, y, w, h, 10, stroke=1, fill=0)
        canvas.restoreState()

    doc.build(story, onFirstPage=draw_outer_frame, onLaterPages=draw_outer_frame)
    return output_path


if __name__ == "__main__":
    questions = ["你叫什么名字", "在干什么", "具体点", "吃啥呢"]
    answers   = ["lixx", "干自己的事情", "吃饭饭", "吃米饭"]
    pdf_path = build_pdf_with_outer_frame(questions, answers, name="张三", age=12, gender="男", summary='这是总结的文字')

