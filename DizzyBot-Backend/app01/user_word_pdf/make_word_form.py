
from docx import Document


SRC_DOCX = "/home/li/Python/src/Django/my_new_com/app01/reslut_template/template/头痛日记_模板.docx"         
DST_DOCX = "/home/li/Python/src/Django/my_new_com/app01/reslut_template/result/头痛日记.docx"    

def total_cols_of(tables):
    return sum(len(t.rows[0].cells) if len(t.rows) else 0 for t in tables)

def fill_last_row_across_tables(answers, tables, values):

    pos = 0
    for t in tables:
        if not t.rows:
            continue
        row_idx = len(t.rows) - 1           
        cols = len(t.rows[0].cells)         
        for c in range(cols):
            if pos >= len(values):
                raise ValueError("提供的答案数量不足以写满所有问题列。")
            t.cell(row_idx, c).text = str(values[pos])
            pos += 1
    if pos != len(values):
        raise ValueError(f"提供的答案数量（{len(values)}）超过问题列总数（{pos}）。")


def create_word_form(answers):
    doc = Document(SRC_DOCX)
    if not doc.tables:
        raise RuntimeError("文档中未检测到表格。")

    tables = doc.tables
    need = total_cols_of(tables)
    if len(answers) != need:
        raise ValueError(f"答案数组长度必须为 {need}，当前为 {len(answers)}。")

    fill_last_row_across_tables(answers, tables, answers)
    doc.save(DST_DOCX)
    print(f"已生成：{DST_DOCX}")

