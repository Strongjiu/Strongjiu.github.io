#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
生成：软通动力信息技术（集团）股份有限公司西安分公司 实习考核表（PDF）

用法：
  python3 tools/generate_internship_assessment_pdf.py
  python3 tools/generate_internship_assessment_pdf.py --out "/workspace/软通动力西安分公司实习考核表.pdf"
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle


FONT_NAME = "STSong-Light"  # 内置 CID 字体，支持中文（不依赖额外字体文件）


@dataclass(frozen=True)
class AssessmentItem:
    name: str
    weight: int


@dataclass(frozen=True)
class InternInfo:
    name: str
    gender: str
    birth_date: str  # YYYY-MM-DD
    school: str
    college: str
    major: str
    student_id: str
    phone: str
    email: str
    department: str
    position: str
    mentor: str
    start_date: str  # YYYY-MM-DD
    end_date: str  # YYYY-MM-DD
    assess_date: str  # YYYY-MM-DD


def _register_fonts() -> None:
    # 重复注册不会报错，但做一次即可
    try:
        pdfmetrics.registerFont(UnicodeCIDFont(FONT_NAME))
    except Exception:
        # 某些环境下重复注册会抛异常，忽略即可
        pass


def _p(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(text.replace("\n", "<br/>"), style)


def _draw_demo_stamp(canvas: Canvas, page_w: float, page_h: float) -> None:
    """
    仅绘制“公司印章（示意）”占位章。
    注意：这不是任何真实公司公章/电子章，不具备法律效力，仅用于排版占位。
    """
    red = colors.HexColor("#c40000")
    canvas.saveState()
    canvas.setStrokeColor(red)
    canvas.setFillColor(red)
    canvas.setLineWidth(1.6)

    # 放在第二页右下角附近（避开页边距）
    cx = page_w - 34 * mm
    cy = 55 * mm
    r = 18 * mm

    canvas.circle(cx, cy, r, stroke=1, fill=0)
    canvas.circle(cx, cy, r - 2.2 * mm, stroke=1, fill=0)

    canvas.setFont(FONT_NAME, 9.5)
    canvas.drawCentredString(cx, cy + 2 * mm, "公司印章")
    canvas.setFont(FONT_NAME, 8.8)
    canvas.drawCentredString(cx, cy - 5 * mm, "（示意）")
    canvas.setFont(FONT_NAME, 7.8)
    canvas.drawCentredString(cx, cy - 11 * mm, "请替换为官方章")

    canvas.restoreState()


def build_pdf(out_path: Path, info: InternInfo) -> Path:
    _register_fonts()

    out_path.parent.mkdir(parents=True, exist_ok=True)

    page_w, page_h = A4

    def _on_first_page(canvas: Canvas, doc) -> None:
        # 预留：如需页眉页脚可在此添加
        canvas.saveState()
        canvas.setFont(FONT_NAME, 8.5)
        canvas.setFillColor(colors.grey)
        canvas.drawRightString(page_w - 18 * mm, 10 * mm, "自动生成模板（含示意章占位）")
        canvas.restoreState()

    def _on_later_pages(canvas: Canvas, doc) -> None:
        # 在第 2 页绘制示意章占位
        if getattr(doc, "page", 0) == 2:
            _draw_demo_stamp(canvas, page_w, page_h)
        canvas.saveState()
        canvas.setFont(FONT_NAME, 8.5)
        canvas.setFillColor(colors.grey)
        canvas.drawRightString(page_w - 18 * mm, 10 * mm, f"第 {doc.page} 页")
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="实习考核表",
        author="自动生成",
    )

    title_style = ParagraphStyle(
        name="TitleCN",
        fontName=FONT_NAME,
        fontSize=16,
        leading=20,
        alignment=1,  # center
        spaceAfter=8,
    )
    sub_style = ParagraphStyle(
        name="SubCN",
        fontName=FONT_NAME,
        fontSize=10.5,
        leading=14,
        alignment=1,
        textColor=colors.black,
        spaceAfter=8,
    )
    normal_style = ParagraphStyle(
        name="NormalCN",
        fontName=FONT_NAME,
        fontSize=10.5,
        leading=14,
        spaceAfter=4,
    )
    small_style = ParagraphStyle(
        name="SmallCN",
        fontName=FONT_NAME,
        fontSize=9.5,
        leading=13,
        textColor=colors.black,
    )

    story: list[object] = []

    story.append(_p("软通动力信息技术（集团）股份有限公司西安分公司", title_style))
    story.append(_p("实 习 考 核 表", title_style))
    story.append(_p("（本表适用于实习期考核/鉴定，可打印后手写填写）", sub_style))
    story.append(Spacer(1, 4 * mm))

    # 基本信息表
    # 使用两列表头+值的方式，保证对齐更整齐
    label_style = ParagraphStyle(
        name="LabelCN",
        fontName=FONT_NAME,
        fontSize=10.2,
        leading=14,
        textColor=colors.black,
    )
    value_style = ParagraphStyle(
        name="ValueCN",
        fontName=FONT_NAME,
        fontSize=10.2,
        leading=14,
        textColor=colors.black,
    )

    info_rows = [
        [_p("姓名", label_style), _p(info.name, value_style), _p("性别", label_style), _p(info.gender, value_style)],
        [_p("出生日期", label_style), _p(info.birth_date, value_style), _p("联系电话", label_style), _p(info.phone, value_style)],
        [_p("学校", label_style), _p(info.school, value_style), _p("学院", label_style), _p(info.college, value_style)],
        [_p("专业", label_style), _p(info.major, value_style), _p("学号", label_style), _p(info.student_id, value_style)],
        [_p("邮箱", label_style), _p(info.email, value_style), _p("实习导师", label_style), _p(info.mentor, value_style)],
        [_p("实习部门", label_style), _p(info.department, value_style), _p("实习岗位", label_style), _p(info.position, value_style)],
        [
            _p("实习起止", label_style),
            _p(f"{info.start_date}  至  {info.end_date}", value_style),
            _p("考核日期", label_style),
            _p(info.assess_date, value_style),
        ],
    ]
    info_table = Table(
        info_rows,
        colWidths=[22 * mm, 66 * mm, 22 * mm, 66 * mm],
        rowHeights=[10.2 * mm] * len(info_rows),
        hAlign="LEFT",
    )
    info_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
                ("FONTSIZE", (0, 0), (-1, -1), 10.2),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("BOX", (0, 0), (-1, -1), 1, colors.black),
                ("INNERGRID", (0, 0), (-1, -1), 0.6, colors.black),
                ("BACKGROUND", (0, 0), (0, -1), colors.whitesmoke),
                ("BACKGROUND", (2, 0), (2, -1), colors.whitesmoke),
            ]
        )
    )
    story.append(info_table)
    story.append(Spacer(1, 5 * mm))

    story.append(_p("一、考核项目（建议：总分 100 分，权重可按实际调整）", normal_style))

    items = [
        AssessmentItem("工作态度（认真负责、积极主动、执行力）", 15),
        AssessmentItem("学习能力（理解吸收、总结复盘、持续改进）", 15),
        AssessmentItem("专业能力（技能掌握、代码/文档质量、规范意识）", 20),
        AssessmentItem("工作质量（准确性、完整性、可交付性）", 15),
        AssessmentItem("工作效率（进度把控、时间管理、响应速度）", 10),
        AssessmentItem("沟通协作（表达清晰、协同推进、反馈及时）", 10),
        AssessmentItem("纪律与合规（考勤、保密、流程遵守）", 10),
        AssessmentItem("团队与文化（融入团队、价值观匹配）", 5),
    ]

    header = ["序号", "考核指标", "权重(%)", "得分(0-100)", "评语（可选）"]
    rows: list[list[str]] = [header]
    for idx, it in enumerate(items, start=1):
        rows.append([str(idx), it.name, str(it.weight), "____", ""])
    rows.append(["", "合计", "100", "____", "（总分）"])

    assess_table = Table(
        rows,
        colWidths=[12 * mm, 74 * mm, 20 * mm, 26 * mm, 44 * mm],
        rowHeights=[10 * mm] + [12 * mm] * (len(rows) - 1),
        hAlign="LEFT",
        repeatRows=1,
    )
    assess_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
                ("FONTSIZE", (0, 0), (-1, 0), 10.5),
                ("FONTSIZE", (0, 1), (-1, -1), 10.0),
                ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (0, -1), "CENTER"),
                ("ALIGN", (2, 0), (3, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("BOX", (0, 0), (-1, -1), 1, colors.black),
                ("INNERGRID", (0, 0), (-1, -1), 0.6, colors.black),
            ]
        )
    )
    story.append(assess_table)
    story.append(Spacer(1, 5 * mm))

    story.append(_p("二、综合评语（必填）", normal_style))
    comment_table = Table(
        [["请从工作表现、学习成长、产出贡献、待提升方向等方面进行评价：\n\n\n\n\n"]],
        colWidths=[176 * mm],
        rowHeights=[40 * mm],
        hAlign="LEFT",
    )
    comment_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
                ("FONTSIZE", (0, 0), (-1, -1), 10.0),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("BOX", (0, 0), (-1, -1), 1, colors.black),
            ]
        )
    )
    story.append(comment_table)
    story.append(Spacer(1, 4 * mm))

    story.append(_p("三、考核结论", normal_style))
    conclusion = _p(
        "考核等级（勾选）：□ 优秀（90-100）  □ 良好（80-89）  □ 合格（70-79）  □ 待改进（<70）\n"
        "是否建议转正/留用（如适用）：□ 是  □ 否   建议岗位/方向：____________________",
        small_style,
    )
    story.append(conclusion)
    story.append(Spacer(1, 4 * mm))

    sign_rows = [
        ["实习导师签字：____________________", "日期：____年__月__日"],
        ["部门负责人签字：__________________", "日期：____年__月__日"],
        ["实习生签字：______________________", "日期：____年__月__日"],
    ]
    sign_table = Table(
        sign_rows,
        colWidths=[120 * mm, 56 * mm],
        rowHeights=[12 * mm] * len(sign_rows),
        hAlign="LEFT",
    )
    sign_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
                ("FONTSIZE", (0, 0), (-1, -1), 10.5),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("BOX", (0, 0), (-1, -1), 1, colors.black),
                ("INNERGRID", (0, 0), (-1, -1), 0.6, colors.black),
            ]
        )
    )
    story.append(sign_table)
    story.append(Spacer(1, 3 * mm))

    story.append(
        _p(
            "备注：本表为模板，可按部门实际考核维度与权重进行调整。涉及保密信息请按公司制度处理。",
            ParagraphStyle(
                name="FootCN",
                fontName=FONT_NAME,
                fontSize=9.0,
                leading=12,
                textColor=colors.grey,
            ),
        )
    )

    doc.build(story, onFirstPage=_on_first_page, onLaterPages=_on_later_pages)
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="生成实习考核表 PDF")
    parser.add_argument(
        "--out",
        default="/workspace/软通动力西安分公司实习考核表.pdf",
        help="输出 PDF 路径（默认：/workspace/软通动力西安分公司实习考核表.pdf）",
    )
    args = parser.parse_args()

    # 默认填入用户提供的信息
    info = InternInfo(
        name="罗文倩",
        gender="女",
        birth_date="2003-10-08",
        school="四川轻化工大学",
        college="计算机科学与工程学院",
        major="软件工程",
        student_id="22181030432",
        phone="18282301870",
        email="lwqyb@foxmail.com",
        department="后端部门",
        position="Java开发",
        mentor="张星星",
        start_date="2025-06-17",
        end_date="2025-10-31",
        assess_date="2025-10-31",
    )

    out = build_pdf(Path(args.out), info=info)
    print(str(out))


if __name__ == "__main__":
    main()

