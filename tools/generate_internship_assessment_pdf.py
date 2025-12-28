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
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle


FONT_NAME = "STSong-Light"  # 内置 CID 字体，支持中文（不依赖额外字体文件）


@dataclass(frozen=True)
class AssessmentItem:
    name: str
    weight: int


def _register_fonts() -> None:
    # 重复注册不会报错，但做一次即可
    try:
        pdfmetrics.registerFont(UnicodeCIDFont(FONT_NAME))
    except Exception:
        # 某些环境下重复注册会抛异常，忽略即可
        pass


def _p(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(text.replace("\n", "<br/>"), style)


def build_pdf(out_path: Path) -> Path:
    _register_fonts()

    out_path.parent.mkdir(parents=True, exist_ok=True)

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
    info_rows = [
        ["姓名：__________", "性别：____", "出生日期：____年__月__日"],
        ["学校：____________________", "学院：________________", "专业：________________"],
        ["学号：____________________", "联系电话：____________________", "邮箱：____________________"],
        ["实习部门：__________________", "实习岗位：__________________", "实习导师：__________________"],
        ["实习起止：____年__月__日  至  ____年__月__日", "考核日期：____年__月__日", ""],
    ]
    info_table = Table(
        info_rows,
        colWidths=[72 * mm, 50 * mm, 44 * mm],
        rowHeights=[10.5 * mm] * len(info_rows),
        hAlign="LEFT",
    )
    info_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
                ("FONTSIZE", (0, 0), (-1, -1), 10.5),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("BOX", (0, 0), (-1, -1), 1, colors.black),
                ("INNERGRID", (0, 0), (-1, -1), 0.6, colors.black),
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

    doc.build(story)
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="生成实习考核表 PDF")
    parser.add_argument(
        "--out",
        default="/workspace/软通动力西安分公司实习考核表.pdf",
        help="输出 PDF 路径（默认：/workspace/软通动力西安分公司实习考核表.pdf）",
    )
    args = parser.parse_args()

    out = build_pdf(Path(args.out))
    print(str(out))


if __name__ == "__main__":
    main()

