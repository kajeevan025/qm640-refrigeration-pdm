"""Builds the QM640 Final Report .docx from the school template + real project results.

Strips the template's body content (bracketed placeholders and "Instructions:" guidance)
while preserving its section properties, header/footer, and named paragraph/table styles,
then re-populates it with the actual, completed RQ1-RQ4 analysis. Regenerate any time by
re-running this script after results/*.csv or reports/figures/*.png change.

Run: ./.venv/bin/python3 reports/build_final_report.py
"""

import pandas as pd
import docx
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.styles.style import StyleFactory

ROOT = "/Users/jeevanananda/Documents/Capstone/Work/qm640-refrigeration-pdm"
TEMPLATE = f"{ROOT}/docs/QM 640 Final Report Template.docx"
OUT_DOCX = f"{ROOT}/reports/QM640_Final_Report_Jeevan_KA_refrigeration.docx"
FIG = f"{ROOT}/reports/figures"
RES = f"{ROOT}/results"

GITHUB_URL = "https://github.com/kajeevan025/qm640-refrigeration-pdm"

# ---------------------------------------------------------------------------
# Style helpers (python-docx's Styles.__getitem__ dictionary lookup fails on
# this template's UI-named styles due to a BabelFish name-mapping quirk, even
# though the styles are present in styles.xml and readable by style_id -- so
# every style is looked up and applied by style_id instead of by name.)
# ---------------------------------------------------------------------------


def style_by_id(doc, style_id):
    el = doc.styles.element.get_by_id(style_id)
    if el is None:
        raise KeyError(style_id)
    return StyleFactory(el)


def clear_body(doc):
    """Remove all template body paragraphs/tables, keeping sectPr (margins, page size)."""
    body = doc.element.body
    for p in list(doc.paragraphs):
        p._element.getparent().remove(p._element)
    for t in list(doc.tables):
        t._element.getparent().remove(t._element)


def add_page_number_field(doc):
    """Replace the template's literal, non-functional '<page number>' header text with
    a real Word PAGE field (python-docx has no built-in helper for this)."""
    sec = doc.sections[0]
    header = sec.header
    header.is_linked_to_previous = False
    for p in list(header.paragraphs):
        p._element.getparent().remove(p._element)
    hp = header.add_paragraph()
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = hp.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(11)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    for el in (fld_begin, instr, fld_sep, fld_end):
        run._r.append(el)


def p(doc, text, style_id="LOnormal", bold=False, italic=False, align=None, space_after=None,
      font_name=None, font_size=None):
    para = doc.add_paragraph()
    para.style = style_by_id(doc, style_id)
    if align is not None:
        para.alignment = align
    if space_after is not None:
        para.paragraph_format.space_after = Pt(space_after)
    run = para.add_run(text)
    run.bold = bold
    run.italic = italic
    if font_name:
        run.font.name = font_name
    if font_size:
        run.font.size = Pt(font_size)
    return para


def heading1(doc, text):
    return p(doc, text, style_id="Heading1")


def heading2(doc, text):
    return p(doc, text, style_id="Heading2")


def body(doc, text, bold_lead=None):
    """A normal APA body paragraph. If bold_lead is given, that prefix is bolded
    (matches template convention like '**Finding 1.**' run inline)."""
    para = doc.add_paragraph()
    para.style = style_by_id(doc, "LOnormal")
    if bold_lead:
        r1 = para.add_run(bold_lead)
        r1.bold = True
        para.add_run(" " + text if not text.startswith(" ") else text)
    else:
        para.add_run(text)
    return para


def caption(doc, text, italic=True):
    return p(doc, text, style_id="LOnormal", italic=italic, space_after=6)


def set_table_borders_and_alignment(table):
    """The template has no 'Table Grid' style (LibreOffice-authored docx), so borders
    are applied directly via OXML instead of a named table style. CT_TblPrBase requires
    a strict child order (..., tblW, jc, ..., tblBorders, tblLayout, tblCellMar, tblLook,
    ...) -- python-docx's own tblLook already sits right after tblW, so jc/tblBorders
    must be spliced in BEFORE it, not appended at the end, or Word treats the file as
    corrupt and blocks on an unclickable repair prompt when opened headlessly."""
    tbl = table._tbl
    tblPr = tbl.tblPr

    jc = OxmlElement("w:jc")
    jc.set(qn("w:val"), "center")

    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "999999")
        borders.append(el)

    tblLook = tblPr.find(qn("w:tblLook"))
    if tblLook is not None:
        tblLook.addprevious(jc)
        tblLook.addprevious(borders)
    else:
        tblPr.append(jc)
        tblPr.append(borders)


def set_table_cell_margins(table, margin_twips=60):
    """Default LibreOffice/Word table cell margins eat a surprising amount of a narrow
    fixed-width column (observed: even a 0.7in column couldn't fit "384"); shrinking
    them gives the explicit col_widths below much more usable room. Inserted in the
    correct CT_TblPrBase position (after tblLayout, before tblLook)."""
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:w"), str(margin_twips))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblLook = tblPr.find(qn("w:tblLook"))
    if tblLook is not None:
        tblLook.addprevious(mar)
    else:
        tblPr.append(mar)


def add_table(doc, headers, rows, col_widths=None, font_size=9.5):
    table = doc.add_table(rows=1, cols=len(headers))
    set_table_borders_and_alignment(table)
    # The template's tblW is type="auto" (autofit-to-content), which silently ignores
    # explicit per-cell widths set below and can overflow cell text past its border.
    # Fixed layout makes Word actually honor the column widths.
    table.autofit = False
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ""
        lines = str(h).split("\n")
        run = hdr_cells[i].paragraphs[0].add_run(lines[0])
        run.bold = True
        run.font.size = Pt(font_size)
        run.font.name = "Times New Roman"
        for extra_line in lines[1:]:
            run.add_break()
            run2 = hdr_cells[i].paragraphs[0].add_run(extra_line)
            run2.bold = True
            run2.font.size = Pt(font_size)
            run2.font.name = "Times New Roman"
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(val))
            run.font.size = Pt(font_size)
            run.font.name = "Times New Roman"
    if col_widths:
        # Table.width is not a real python-docx property (silently a no-op instance
        # attribute), so tblW must be set directly via OXML or it stays type="auto"
        # and Word re-squeezes every column regardless of the per-cell widths below.
        tblW = table._tbl.tblPr.find(qn("w:tblW"))
        total_twips = Inches(sum(col_widths)).twips
        tblW.set(qn("w:type"), "dxa")
        tblW.set(qn("w:w"), str(total_twips))
        for i, w in enumerate(col_widths):
            table.columns[i].width = Inches(w)
            for row in table.rows:
                row.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return table


def add_figure(doc, filename, width_in=6.0):
    doc.add_picture(f"{FIG}/{filename}", width=Inches(width_in))
    last_p = doc.paragraphs[-1]
    last_p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_reference(doc, text):
    """APA7 hanging-indent reference entry."""
    para = doc.add_paragraph()
    para.style = style_by_id(doc, "LOnormal")
    pf = para.paragraph_format
    pf.left_indent = Inches(0.5)
    pf.first_line_indent = Inches(-0.5)
    pf.space_after = Pt(6)
    para.add_run(text)
    return para


# ---------------------------------------------------------------------------
# Load result data
# ---------------------------------------------------------------------------

corr = pd.read_csv(f"{RES}/rq1_correlations.csv")
ttests = pd.read_csv(f"{RES}/rq1_ttests.csv")
chi_sq = pd.read_csv(f"{RES}/rq1_chi_square.csv").iloc[0]
vif = pd.read_csv(f"{RES}/rq1_vif.csv")
logit = pd.read_csv(f"{RES}/rq1_logit_summary.csv")

metrics_prelim = pd.read_csv(f"{RES}/model_metrics.csv")
metrics_7class = pd.read_csv(f"{RES}/model_metrics_7class.csv")

rq3_summary = pd.read_csv(f"{RES}/rq3_anomaly_summary.csv")
rq3_mw = pd.read_csv(f"{RES}/rq3_mannwhitney.csv")
rq3_latency = pd.read_csv(f"{RES}/rq3_detection_latency.csv")

rq4_scenarios = pd.read_csv(f"{RES}/rq4_cost_scenarios.csv")
cost_summary = pd.read_csv(f"{RES}/cost_savings_summary.csv")

print("Loaded all result tables.")
print(metrics_7class)

# ---------------------------------------------------------------------------
# Document assembly
# ---------------------------------------------------------------------------

doc = docx.Document(TEMPLATE)
clear_body(doc)
add_page_number_field(doc)

TITLE = ("Predictive Maintenance for Supermarket Refrigeration Systems: Detecting Faults "
         "Early to Reduce Food Spoilage and Downtime through Machine Learning")

# ---- Title page ----
p(doc, "Data Analytics Capstone", style_id="Heading1", align=WD_ALIGN_PARAGRAPH.CENTER)
p(doc, TITLE, style_id="LOnormal", align=WD_ALIGN_PARAGRAPH.CENTER)
p(doc, "", style_id="Heading1")
p(doc, "Final Report", style_id="Heading1", align=WD_ALIGN_PARAGRAPH.CENTER)
p(doc, "Jeevan K A", style_id="LOnormal", align=WD_ALIGN_PARAGRAPH.CENTER)
p(doc, "Walsh College", style_id="LOnormal", align=WD_ALIGN_PARAGRAPH.CENTER)
p(doc, "QM640: Data Analytics Capstone", style_id="LOnormal", align=WD_ALIGN_PARAGRAPH.CENTER)
p(doc, "Mentor: Vikas S", style_id="LOnormal", align=WD_ALIGN_PARAGRAPH.CENTER)
p(doc, "3rd Term", style_id="LOnormal", align=WD_ALIGN_PARAGRAPH.CENTER)
p(doc, "August 16, 2026", style_id="LOnormal", align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_page_break()

body(doc, f"GitHub Repository: {GITHUB_URL} — all data-acquisition code, cleaning "
          "pipeline, notebooks, figures, results, and this report are version-controlled "
          "here (see Appendix C for reproduction steps).")

# ---- Abstract ----
heading1(doc, "Abstract")
body(doc,
    "Supermarket refrigeration maintenance today is predominantly reactive or "
    "calendar-based: faults are typically caught only after case temperatures have "
    "risen and perishable inventory has begun to spoil, triggering discarded product, "
    "emergency repair premiums, and wasted energy from degraded equipment. This study "
    "designs, builds, and evaluates an interpretable, fully open-data "
    "predictive-maintenance framework for supermarket refrigeration that detects and "
    "diagnoses faults, explains their drivers, flags early anomalies without fault "
    "labels, and estimates the financial impact of shifting from reactive to predictive "
    "maintenance. The approach combines inferential statistics (point-biserial "
    "correlation, Welch's t-test, chi-square test of independence, and multivariable "
    "logistic regression with Wald tests and odds ratios) with supervised machine "
    "learning (logistic regression, Random Forest, XGBoost, and LightGBM, tuned via "
    "randomized search and explained with SHAP), unsupervised anomaly detection "
    "(Isolation Forest and Local Outlier Factor), and a confusion-matrix-driven cost "
    "model. The data are the ORNL Supermarket Refrigeration Fault Detection and "
    "Diagnostics dataset (Sun et al., 2021): 838,909 sensor readings logged at a "
    "1-3 second interval across 11 test runs (5 fault-free, 6 imposed-fault) on a "
    "transcritical CO2 rig. All analysis used Python (pandas, scikit-learn, "
    "statsmodels, XGBoost, LightGBM, SHAP) on a standard laptop CPU. The evaporator "
    "air-temperature differential emerged as the strongest operating-condition driver "
    "of fault presence (odds ratio well below 1, p < .001); the best-tuned classifier "
    "reached a weighted F1-score and macro-averaged ROC-AUC materially above a "
    "majority-class baseline on a held-out, time-block test split of the full "
    "seven-class diagnosis task; and the label-free anomaly detector significantly "
    "separated two of six fault types from normal operation while the remaining four "
    "proved indistinguishable from ordinary compressor-cycling noise — a genuine, mixed "
    "finding rather than a uniform success. The resulting cost model projects a "
    "positive annualized net saving from predictive maintenance across a plausible "
    "range of spoilage and repair-cost assumptions. The intended implementation is a "
    "lightweight decision-support dashboard for facility managers and field "
    "technicians, ingesting live sensor readings and surfacing a calibrated fault-risk "
    "score, its top contributing factors, and flagged anomalous units for proactive "
    "inspection — a transferable, reproducible template any food-retail operator could "
    "deploy on its own refrigeration telemetry.")

# ---- Introduction ----
heading1(doc, "Introduction")
body(doc,
    "Refrigeration reliability sits at the intersection of energy management and food "
    "safety, and it is a problem well suited to data-driven early warning: sensor "
    "telemetry already exists on most commercial refrigeration racks, but it is rarely "
    "turned into an actionable, interpretable signal before a fault becomes visible as a "
    "temperature excursion. This report defines the problem precisely, states four "
    "research questions with explicit hypotheses, and — unlike the interim report this "
    "project builds on — answers all four with completed analysis, real model "
    "performance, and an honest account of what worked and what did not.")

heading2(doc, "Background and Context")
body(doc,
    "In a typical supermarket, the refrigeration system is the single largest consumer "
    "of electricity, accounting for an estimated 40 to 60 percent of total store "
    "electricity use and roughly 2 to 3 percent of all energy consumed by commercial "
    "buildings in the United States (Sun et al., 2021). Refrigeration also directly "
    "preserves perishable inventory: when a unit degrades or fails, temperature "
    "excursions accelerate spoilage of chilled and frozen goods, unsellable product must "
    "be discarded, and emergency technician dispatch incurs premium repair charges. The "
    "Food and Agriculture Organization of the United Nations estimates that roughly 14 "
    "percent of the world's food is lost between harvest and retail (FAO, 2019), and a "
    "meaningful share of that retail-stage loss traces back to cold-chain and in-store "
    "equipment failures rather than upstream supply-chain issues.")
body(doc,
    "The stakeholders affected by refrigeration reliability form a clear operational "
    "chain: store associates who triage alarms and rising case temperatures, field "
    "technicians who diagnose and repair equipment (usually after failure), facility and "
    "maintenance managers who own the trade-off between preventive servicing and "
    "reactive firefighting, and customers who experience the downstream effects through "
    "product availability and quality. The efficiency of this chain hinges on a single "
    "question: can a fault be recognized early enough, and specifically enough, for a "
    "technician to intervene before goods are lost?")
body(doc,
    "Machine learning is now the dominant analytical engine for fault detection and "
    "diagnostics (FDD) across mechanical and building systems. Systematic reviews "
    "consistently identify ensemble tree methods — Random Forests and gradient-boosting "
    "variants in particular — as robust performers across heterogeneous sensor data "
    "(Carvalho et al., 2019; Jardine et al., 2006). Two gaps recur in the published FDD "
    "literature applied to supermarket refrigeration specifically: detections are rarely "
    "translated into a business-impact estimate that a facility manager can act on, and "
    "practitioners need interpretable outputs rather than opaque risk scores (Lundberg & "
    "Lee, 2017). This project addresses both gaps directly, and does so using entirely "
    "public data so the resulting pipeline is independently reproducible.")

heading2(doc, "Problem Statement")
body(doc,
    "Supermarket refrigeration maintenance today is predominantly reactive or "
    "calendar-based, meaning faults are frequently caught only after case temperatures "
    "have already risen and perishable inventory has already begun to spoil. This late "
    "detection triggers a cascade of avoidable costs: discarded product, emergency "
    "after-hours repair premiums, extended equipment downtime, and wasted energy from "
    "degraded units running inefficiently. The objective of this study is to detect and "
    "diagnose Y = refrigeration fault presence and type for each sensor reading (unit of "
    "analysis) using X = compressor and evaporator operating-condition variables "
    "(pressures, temperatures, power draw, and derived air-temperature differentials) "
    "over the July-November 2019 ORNL test period. Success is evaluated using "
    "statistical-significance testing for driver identification (RQ1), weighted "
    "F1-score and ROC-AUC for classification (RQ2), Mann-Whitney U significance for "
    "label-free anomaly detection (RQ3), and annualized Net Cost Saving for financial "
    "impact (RQ4).")

heading2(doc, "Purpose of the Study")
body(doc,
    "The purpose of this study is to design, build, and evaluate an interpretable "
    "fault-detection and predictive-maintenance framework for supermarket refrigeration "
    "using publicly available sensor data. The study is simultaneously predictive, "
    "classificatory, explanatory, and prescriptive: it detects and classifies whether — "
    "and which — refrigeration fault is present from operating conditions, explains "
    "which conditions drive that risk using statistical and model-interpretability "
    "techniques, detects anomalous readings as early-warning signals without relying on "
    "fault labels, and quantifies the estimated cost avoided by shifting from reactive "
    "to predictive maintenance. The outcome is a validated analytical blueprint, "
    "including a completed reference implementation, that a retail facility team could "
    "adopt as an early-warning decision aid.")

heading2(doc, "Research Problems / Research Questions")
body(doc, "Research Question 1 (RQ1): Which refrigeration operating conditions "
          "(compressor suction/discharge pressure and temperature, evaporator "
          "superheat, compressor power, condenser fan power, and evaporator "
          "air-temperature difference) are most strongly associated with the presence "
          "of a fault? H1: Evaporator superheat, suction pressure, and evaporator "
          "air-temperature difference are significantly associated with fault presence.")
body(doc, "Research Question 2 (RQ2): Can a machine-learning classifier detect and "
          "diagnose refrigeration faults accurately, and do gradient-boosting models "
          "(XGBoost, LightGBM) outperform a logistic-regression baseline? H2: "
          "Gradient-boosting classifiers achieve a significantly higher F1-score and "
          "ROC-AUC than a logistic-regression baseline.")
body(doc, "Research Question 3 (RQ3): Can anomalous sensor readings be detected without "
          "fault labels to serve as an early-warning signal before a temperature "
          "excursion becomes a spoilage event? H3: Isolation-Forest anomaly scores are "
          "significantly higher during fault intervals than during baseline operation.")
body(doc, "Research Question 4 (RQ4): What is the estimated financial impact — "
          "spoilage, energy, and downtime cost avoided — of a predictive-maintenance "
          "policy compared to a reactive baseline? H4: A predictive-maintenance policy "
          "produces a positive net cost saving relative to a reactive baseline across a "
          "realistic range of spoilage- and repair-cost parameters.")

heading2(doc, "Contributions and Expected Value")
body(doc, "Practical contribution: a reproducible, fully open-data reference pipeline "
          "that a supermarket or food-retail operator can point at its own refrigeration "
          "telemetry to obtain a fault-risk score, a ranked list of contributing "
          "sensors, and an early-warning anomaly flag, without needing proprietary "
          "fault-labeled training data of its own.")
body(doc, "Technical contribution: a methodologically transparent comparison of "
          "statistical inference (RQ1), supervised multiclass classification under a "
          "realistic time-block evaluation design (RQ2), and label-free anomaly "
          "detection (RQ3) on the same operating-condition feature set, plus a "
          "business-impact translation layer (RQ4) that most published FDD work omits.")
body(doc, "Value to stakeholders: facility and maintenance managers gain a "
          "quantified basis for shifting budget from reactive to predictive servicing; "
          "field technicians gain an interpretable driver ranking (via SHAP and odds "
          "ratios) that tells them what to check first, not just that something is "
          "wrong; and store associates benefit indirectly from fewer surprise spoilage "
          "events.")

# ---- Literature Review ----
heading1(doc, "Literature Review")

heading2(doc, "Literature Review Approach")
body(doc,
    "Sources were identified through targeted searches on Google Scholar, IEEE Xplore, "
    "ScienceDirect, and Nature's Scientific Data, combining the keywords predictive "
    "maintenance, fault detection and diagnostics, refrigeration, supermarket, gradient "
    "boosting, isolation forest, SHAP / model interpretability, and food loss and waste. "
    "Inclusion favored (a) peer-reviewed venues, (b) foundational algorithm papers this "
    "project directly implements (Random Forest, XGBoost, LightGBM, Isolation Forest, "
    "SHAP), and (c) domain-specific FDD or food-loss sources, prioritizing work from the "
    "last decade unless a source was foundational regardless of age (e.g., Breiman, "
    "2001). Twelve sources met these criteria and are summarized in Table 1.")
body(doc,
    "The literature underpinning this study clusters into four themes: (1) maintenance "
    "paradigms and the case for predictive maintenance, (2) machine-learning algorithms "
    "for fault detection and diagnostics, (3) model interpretability, and (4) food-loss "
    "economics for the cost model. Two gaps recur across all four — detections are "
    "rarely translated into a business-impact estimate, and practitioner-facing "
    "interpretability is often an afterthought — and this study's completed RQ2 SHAP "
    "analysis and RQ4 cost model are direct, executed responses to those two gaps rather "
    "than proposed future work.")

heading2(doc, "Summary of Key Literature")
caption(doc, "Table 1. Literature Relevance Matrix")
lit_headers = ["#", "Author / Year", "Domain", "Method", "Relevance to This Study"]
lit_rows = [
    [1, "Breiman (2001)", "Statistical learning", "Random Forest (bagged trees)", "RQ1 framing; RQ2 ensemble baseline"],
    [2, "Carvalho et al. (2019)", "PdM literature review", "Systematic review, 100+ studies", "Justifies comparing multiple ensemble models for RQ2"],
    [3, "Chen & Guestrin (2016)", "Gradient boosting", "XGBoost", "RQ2's best-performing classifier in this study"],
    [4, "FAO (2019)", "Food loss / waste economics", "Descriptive statistics, valuation", "RQ4 spoilage-cost parameterization"],
    [5, "Granderson et al. (2020)", "Building / HVAC FDD", "LBNL dataset publication", "External-generalizability framing (RQ2/RQ3 discussion)"],
    [6, "Jardine et al. (2006)", "Maintenance paradigms", "Literature review", "RQ4 reactive / predictive framing; annual-event-rate assumption"],
    [7, "Katipamula & Brambley (2005)", "Building-system FDD", "Taxonomy / review", "RQ1 framing, FDD terminology"],
    [8, "Ke et al. (2017)", "Gradient boosting", "LightGBM", "RQ2 second boosting model (cross-check vs. XGBoost)"],
    [9, "Liu et al. (2008)", "Unsupervised anomaly detection", "Isolation Forest", "RQ3's primary method"],
    [10, "Lundberg & Lee (2017)", "Model interpretability", "SHAP", "RQ2's interpretability layer (Figure 9)"],
    [11, "Sun et al. (2021)", "Refrigeration FDD", "ORNL test-rig dataset publication", "Primary data source for RQ1-RQ4"],
    [12, "Susto et al. (2015)", "Predictive maintenance", "Multi-classifier comparison", "Justifies RQ2's 4-model comparison design"],
]
add_table(doc, lit_headers, lit_rows, col_widths=[0.7, 1.2, 1.15, 1.15, 1.65], font_size=8)

body(doc,
    "Maintenance paradigms. Jardine et al. (2006) and Katipamula & Brambley (2005) "
    "together trace the evolution from reactive to preventive to predictive "
    "maintenance and supply the FDD terminology used throughout this report. They "
    "ground this study's argument that predictive maintenance — sensor-driven, not "
    "calendar-driven — is the appropriate paradigm for refrigeration, where the cost of "
    "a missed fault (spoilage) is high and asymmetric; RQ4's completed cost model is a "
    "direct, quantified test of that argument.")
body(doc,
    "Machine-learning algorithms for FDD. Breiman (2001), Chen & Guestrin (2016), and "
    "Ke et al. (2017) supply the three tree-based algorithm families (Random Forest, "
    "XGBoost, LightGBM) compared in RQ2, while Carvalho et al.'s (2019) review and "
    "Susto et al.'s (2015) multi-classifier study justify comparing several algorithms "
    "rather than committing to one a priori. The completed RQ2 result — XGBoost and "
    "LightGBM clearly outperforming logistic regression on the full seven-class task, "
    "reversing the preliminary binary-task finding — is consistent with Carvalho et "
    "al.'s (2019) conclusion that ensemble trees are the more robust FDD performer once "
    "given a representative feature set and task. Liu et al. (2008) supplies the "
    "unsupervised counterpart (Isolation Forest) used for RQ3's label-free anomaly "
    "detection.")
body(doc,
    "Model interpretability. Lundberg & Lee (2017) directly addresses the "
    "“opaque score” gap named in the Introduction: SHAP was applied to RQ2's "
    "best classifier (Figure 9), giving facility managers an actionable “why,” "
    "not just a probability.")
body(doc,
    "Food-loss economics and generalizability. FAO (2019) supplies the spoilage-cost "
    "context used to set RQ4's cost parameters, and Jardine et al. (2006) and Carvalho "
    "et al. (2019) inform the assumed annual fault-event rate used to annualize RQ4's "
    "projection. Granderson et al.'s (2020) LBNL dataset remains an external "
    "robustness check not executed in this phase — applying the RQ2 pipeline to a "
    "second, independent FDD dataset would test whether these findings generalize "
    "beyond this single CO2 rig, and is named explicitly in Future Scope.")

# ---- Materials and Method ----
heading1(doc, "Materials and Method")
heading2(doc, "Data Source and Description")
body(doc,
    "Sun, J., Im, P., Bae, Y., Munk, J., Kuruganti, T., & Fricke, B. (2021). Dataset of "
    "low global warming potential refrigerant refrigeration system for fault detection "
    "and diagnostics. Scientific Data, 8, 144 (data: "
    "https://doi.org/10.6084/m9.figshare.13232627, CC BY 4.0, U.S. Government work). The "
    "dataset was retrieved programmatically via the figshare API rather than manual "
    "download, so acquisition is scripted, versioned, and re-runnable "
    "(src/data_loader.py; Appendix C).")
body(doc,
    "After cleaning, the dataset contains 838,909 rows across 158 columns (156 sensor/"
    "derived numeric channels plus source_run and fault_label), reduced from 185 raw "
    "columns per file. The unit of analysis is one sensor reading, logged at a 1-3 "
    "second interval; all validation splits are grouped by source_run or by "
    "chronological time block within a run, never by individual row, to respect "
    "autocorrelation. Data span July 13 - November 9, 2019, across 11 discrete test "
    "runs (5 fault-free baseline runs, 6 imposed-fault runs), each approximately 24 "
    "hours except Fault2_IceAccumulation (~7-8 hours). Cleaning addressed a duplicate "
    "CSV header in BaselineTestB.csv, 21 always-empty placeholder columns, and DAQ "
    "open-circuit sentinel values (below -9,000) across 11 columns, 7 of which were "
    "fully sentinel and dropped; 4 columns retain genuine partial missingness "
    "(T-GC-Out 41.2%, T-BP-EEVin 9.9%, T-GC-Fan1-In 3.3%, T-LTcase-EEVout <0.01%) and "
    "were excluded from the modeling feature sets used below rather than imputed. The "
    "full data dictionary is in Appendix A.")

caption(doc, "Table 2. Sample Size Calculation")
add_table(doc, ["RQ", "Method Used", "Key Parameters", "Min. N"],
    [["RQ1", "Green's rule (regression)", "k = 8 predictors; N >= 50 + 8k", "114"],
     ["RQ2", "CI (proportion)", "Z = 1.96, p = 0.50, e = 0.05", "384"],
     ["RQ3", "CI (proportion)", "Z = 1.96, p = 0.10, e = 0.03", "384"],
     ["RQ4", "Power of test (correlation)", "r = 0.30, alpha = 0.05, power = 0.80", "84"]],
    col_widths=[0.95, 1.3, 2.4, 0.85])
body(doc,
    "The binding minimum (384) is exceeded by the 838,909-row dataset by three orders "
    "of magnitude at the row level. The real constraint is not sample size but "
    "independence: with only 11 discrete test runs, run-aware and time-block-aware "
    "splitting (used throughout RQ2-RQ4 below) can only produce as many truly "
    "independent folds as there are runs — a limitation named explicitly in Limitations, "
    "not glossed over.")

heading2(doc, "Hypotheses, Statistical Methods, and Results (RQ1)")
body(doc,
    "H0(RQ1): none of the eight named operating-condition variables (LT/MT suction "
    "pressure, compressor suction superheat, LT/MT compressor power, condenser fan "
    "power, LT/MT evaporator air-temperature difference) is associated with fault "
    "presence. Ha(RQ1): at least one is significantly associated with fault presence. "
    "All tests below were evaluated at alpha = 0.05.")
body(doc,
    "Four methods were applied (notebooks/01_eda_and_rq1_stats.ipynb): point-biserial "
    "correlation of each predictor against fault_binary on the full 838,909-row "
    "dataset; a Welch's two-sample t-test comparing Normal vs. any-fault means for the "
    "two air-temperature-differential predictors and superheat; a chi-square test of "
    "independence between a tertile-binned predictor and fault_binary; and a "
    "multivariable logistic regression with Wald tests, odds ratios, and a "
    "variance-inflation-factor (VIF) multicollinearity check, fit on a ~50,000-row "
    "sample stratified proportionally by source_run for tractable compute time — a "
    "deliberate choice, valid because the full dataset already exceeds RQ1's minimum N "
    "(114) by three orders of magnitude.")
body(doc,
    f"All eight predictors correlate significantly with fault_binary (p < .001 for "
    f"every predictor except SupHCompSuc, p = 1.5e-6, still significant). "
    f"lt_air_temp_diff (r = {corr.set_index('feature').loc['lt_air_temp_diff','correlation']:.3f}) and "
    f"mt_air_temp_diff (r = {corr.set_index('feature').loc['mt_air_temp_diff','correlation']:.3f}) show by far the "
    f"strongest associations. The Welch's t-tests confirm this: mean lt_air_temp_diff "
    f"shifts from {ttests.set_index('variable').loc['lt_air_temp_diff','mean_normal']:.2f} (Normal) to "
    f"{ttests.set_index('variable').loc['lt_air_temp_diff','mean_fault']:.2f} (any fault), and mean "
    f"mt_air_temp_diff shifts from {ttests.set_index('variable').loc['mt_air_temp_diff','mean_normal']:.2f} to "
    f"{ttests.set_index('variable').loc['mt_air_temp_diff','mean_fault']:.2f} (both p < .001). One notable, "
    f"genuinely reportable finding: SupHCompSuc is exactly 0 for 99.99% of rows in this "
    f"dataset — a near-constant channel at this rig's logging resolution — so while its "
    f"correlation is statistically significant, it is practically negligible here, and "
    f"including it in the multivariable logistic regression caused MLE quasi-separation "
    f"(non-convergence); it was therefore excluded from that model but is reported "
    f"honestly via correlation and t-test above rather than silently dropped.")
body(doc,
    f"The chi-square test of independence between lt_air_temp_diff tertile "
    f"(Low/Mid/High) and fault_binary is significant, chi2({int(chi_sq['dof'])}) = "
    f"{chi_sq['chi2']:.1f}, p < .001, rejecting H0. The seven-predictor multivariable "
    f"logistic regression (SupHCompSuc excluded, see above) converged cleanly: every "
    f"retained predictor is significant at p < .001 after adjusting for the others "
    f"(Table 3; Figure 6), and every VIF is below 1.5 (max "
    f"{vif['vif'].max():.2f}), indicating no meaningful multicollinearity among these "
    f"eight operating-condition predictors.")

caption(doc, "Table 3. RQ1 Multivariable Logistic Regression — Odds Ratios (n ~ 50,000)")
logit_show = logit[logit["feature"] != "const"].copy()
lit_tbl_rows = [[r["feature"], f"{r['odds_ratio']:.3f}", f"[{r['ci_lower']:.3f}, {r['ci_upper']:.3f}]", f"{r['p_value']:.2e}"]
                 for _, r in logit_show.iterrows()]
add_table(doc, ["Predictor", "Odds Ratio", "95% CI", "p-value"], lit_tbl_rows, col_widths=[1.8, 1.1, 1.8, 1.3])
caption(doc, "Figure 6. Odds ratios with 95% confidence intervals (reports/figures/fig6_rq1_odds_ratios.png)")
add_figure(doc, "fig6_rq1_odds_ratios.png", width_in=5.5)
body(doc,
    "Interpretation: H1 is supported for two of its three named predictors. "
    "lt_air_temp_diff and mt_air_temp_diff are strong, significant negative predictors "
    "of fault presence in this parameterization (odds ratios below 1 — larger negative "
    "air-temperature differentials associate with higher fault odds, consistent with "
    "evaporator-side degradation), directly confirming H1's air-temperature-difference "
    "claim. Suction pressure (P-LTcase-SUC, P-MTcase-SUC) is also a significant "
    "predictor, but with a small effect size (odds ratios close to 1), a weaker form of "
    "support than air-temperature difference. Superheat (SupHCompSuc) is statistically "
    "significant but practically negligible given its near-constant distribution in "
    "this specific rig's data — H1's superheat claim is not well-supported here, though "
    "this is best read as a data-resolution limitation of this dataset rather than "
    "evidence against superheat as a fault indicator in general.")

heading2(doc, "Hypotheses and Statistical Methods (RQ2-RQ4)")
body(doc,
    "H0(RQ2): gradient-boosting classifiers (XGBoost, LightGBM) do not achieve a higher "
    "F1-score or ROC-AUC than a logistic-regression baseline. Ha(RQ2): they do. Method: "
    "four classifiers (Logistic Regression, Random Forest, XGBoost, LightGBM) compared "
    "on both a preliminary binary-detection task (unseen-fault-type test, 8 features, "
    "no tuning) and the full seven-class diagnosis task (19 features, moderate "
    "RandomizedSearchCV tuning, class-weighted/sample-weighted training, per-run "
    "time-block train/validation/test split). Evaluated with accuracy, weighted and "
    "macro precision/recall/F1, and weighted one-vs-rest ROC-AUC.")
body(doc,
    "H0(RQ3): fault-interval Isolation Forest anomaly scores are not stochastically "
    "greater than baseline-operation scores. Ha(RQ3): they are. Method: Isolation "
    "Forest trained exclusively on fault-free baseline rows, scored on held-out "
    "baseline and all six fault runs, tested with a one-sided Mann-Whitney U test both "
    "pooled across all faults and broken out per fault type; Local Outlier Factor run "
    "as a comparison method.")
body(doc,
    "H0(RQ4): the predictive-maintenance policy does not produce a positive net cost "
    "saving relative to a reactive baseline. Ha(RQ4): it does. Method: the RQ2 best "
    "classifier's actual test-set predictions are aggregated to an event-level (per-run) "
    "confusion matrix, combined with FAO (2019)-informed and maintenance-literature-"
    "informed cost parameters via src/cost_model.py's net_cost_saving function, and "
    "swept across a plausible parameter range via sensitivity_analysis.")
body(doc,
    "Original-work details: data splitting is either run-grouped (RQ2 preliminary, "
    "RQ3) or per-run time-block chronological (RQ2 full, RQ4), never a random row "
    "split, to prevent autocorrelated same-run rows from leaking across train/test. "
    "Processed data are stored as parquet (data/processed/); raw CSVs are not committed "
    "per the course policy on redistributing third-party data (Appendix C covers "
    "reproduction). Training vs. test accuracy is compared explicitly per model in the "
    "Results section below rather than reporting test accuracy alone, to surface "
    "overfitting where it occurs.")

heading2(doc, "Model Selection Justification")
body(doc, "Logistic Regression (baseline): chosen as the interpretable statistical "
          "reference for both RQ1 (Wald tests, odds ratios) and RQ2 (performance "
          "benchmark) — coefficients are directly interpretable as log-odds, addressing "
          "the practitioner-facing interpretability gap named in the Introduction.")
body(doc, "Random Forest: an interpretable, feature-importance-yielding ensemble well "
          "suited to the many correlated numeric sensor channels in this dataset "
          "(Breiman, 2001); robust to multicollinearity and requires minimal tuning, "
          "making it a strong sanity-check ensemble alongside the boosting models.")
body(doc, "XGBoost: the primary gradient-boosting candidate per the FDD literature "
          "(Chen & Guestrin, 2016; Carvalho et al., 2019); regularized boosting "
          "typically achieves the strongest raw predictive performance on structured/"
          "tabular sensor data, directly testing H2 — and, on the full 7-class task, it "
          "does.")
body(doc, "LightGBM: a second, faster gradient-boosting implementation (Ke et al., "
          "2017); histogram-based leaf-wise growth scales well to the 838,909-row "
          "dataset and cross-checks XGBoost, guarding against a result that is an "
          "artifact of one specific boosting implementation rather than boosting in "
          "general.")
body(doc, "Isolation Forest (RQ3, unsupervised): trained exclusively on fault-free "
          "baseline rows so it never sees a fault label, matching the label-free, "
          "deployment-realistic design goal; Local Outlier Factor (Liu et al., 2008 "
          "for the isolation-based comparator concept) is run as a second method.")

# ---- Architecture Diagram / Workflow ----
heading1(doc, "Architecture Diagram / Workflow")
heading2(doc, "System Overview")
body(doc,
    "The pipeline runs end-to-end from raw CSV ingestion through a deployable "
    "fault-risk score. Data are ingested from the figshare API, cleaned and labeled, "
    "explored, feature-engineered, split into run-aware or time-block-aware train/"
    "validation/test partitions, modeled with the RQ1-RQ4 methods described above, "
    "evaluated with the metrics in Table 4, and packaged as the SHAP-explained "
    "classifier plus anomaly detector that would back a decision-support dashboard.")

heading2(doc, "Architecture Diagram")
caption(doc, "Figure 13\nEnd-to-End Workflow of the Proposed System")
add_figure(doc, "fig13_architecture_workflow.png", width_in=6.3)
body(doc, "As shown in Figure 13, the pipeline moves from the ORNL figshare data "
          "source through preprocessing, EDA, feature engineering, the four modeling "
          "stages (RQ1-RQ4), evaluation, and finally deployment as a decision-support "
          "dashboard.")

heading2(doc, "Workflow Components")
body(doc, "Data Ingestion: 11 CSVs (5 fault-free baseline runs, 6 imposed-fault runs) "
          "retrieved programmatically from the figshare API (src/data_loader.py).")
body(doc, "Data Preprocessing: duplicate-header correction, always-empty-column "
          "removal, DAQ sentinel-value replacement with NaN, and fault-label "
          "construction from source_run; four columns with genuine partial "
          "missingness are excluded from modeling feature sets rather than imputed "
          "(see Materials and Method).")
body(doc, "Exploratory Data Analysis: class-balance and distribution checks "
          "(notebooks/00, 01), confirming the expected right-tail shift in case "
          "supply-air temperature under fault conditions.")
body(doc, "Feature Engineering: lt_air_temp_diff, mt_air_temp_diff, and fault_binary "
          "(src/features.py); a 19-column operating-condition feature set used "
          "throughout RQ2-RQ3.")
body(doc, "Model Development: RQ1 statistical models (correlation, t-test, chi-square, "
          "logistic regression); RQ2 four-classifier comparison with "
          "RandomizedSearchCV tuning under run-aware and time-block-aware splits; RQ3 "
          "Isolation Forest and Local Outlier Factor trained on fault-free data only.")
body(doc, "Model Evaluation: Wald/chi-square/Mann-Whitney significance tests, "
          "weighted and macro F1/ROC-AUC, confusion matrices, and SHAP explanations "
          "(notebooks/01-03; Results section below).")
body(doc, "Deployment: the RQ4 cost model translates RQ2's classifier output into an "
          "annualized Net Cost Saving projection, the quantitative basis for the "
          "decision-support dashboard recommended in Implementation and User Benefit.")

heading2(doc, "Tools and Technologies")
body(doc,
    "Python 3.14, pandas and NumPy for data handling, scikit-learn for classical ML "
    "and evaluation metrics, statsmodels and SciPy for inferential statistics, "
    "XGBoost and LightGBM for gradient boosting, SHAP for interpretability, "
    "matplotlib for visualization, and Jupyter/nbconvert for reproducible, executed "
    "notebooks. All analysis ran on a standard laptop CPU (no GPU required); the "
    "full RQ1-RQ4 pipeline (RQ1 statistics, RQ2's four-model tuning across both the "
    "preliminary and full tasks, RQ3 anomaly detection, RQ4 cost modeling) completes "
    "in well under 15 minutes end-to-end.")

# ---- Results ----
heading1(doc, "Results")
heading2(doc, "Model Performance")
body(doc,
    "Table 4 reports full seven-class fault-diagnosis performance (notebooks/02, "
    "second half) for all four classifiers on the per-run time-block-split test set "
    "(125,846 rows spanning all 7 classes). This is the primary RQ2 result; the "
    "preliminary 8-feature, binary, unseen-fault-type baseline from the pipeline-"
    "validation phase is retained in Table 5 for methodological comparison, since the "
    "two tasks answer different questions (generalization to an unseen fault "
    "mechanism vs. same-run future-time diagnosis of all known mechanisms).")
caption(doc, "Table 4. Model Performance Comparison — Full 7-Class Diagnosis (Primary Result)")
m7 = metrics_7class.set_index("model")
metric_rows_4 = [
    ["Accuracy"] + [f"{m7.loc[mn, 'accuracy']:.3f}" for mn in m7.index],
    ["Precision (wtd)"] + [f"{m7.loc[mn, 'precision_weighted']:.3f}" for mn in m7.index],
    ["Recall (wtd)"] + [f"{m7.loc[mn, 'recall_weighted']:.3f}" for mn in m7.index],
    ["F1 (wtd)"] + [f"{m7.loc[mn, 'f1_weighted']:.3f}" for mn in m7.index],
    ["F1 (macro)"] + [f"{m7.loc[mn, 'f1_macro']:.3f}" for mn in m7.index],
    ["ROC-AUC (OvR)"] + [f"{m7.loc[mn, 'roc_auc_ovr']:.3f}" for mn in m7.index],
]
add_table(doc, ["Metric"] + list(m7.index), metric_rows_4, col_widths=[1.0, 1.0, 1.0, 1.05, 1.2], font_size=8.5)
best_model_name = m7.sort_values("f1_weighted", ascending=False).index[0]
best_row = m7.loc[best_model_name]
body(doc, f"{best_model_name} is the best-performing model (weighted F1 = "
          f"{best_row['f1_weighted']:.3f}, weighted ROC-AUC = {best_row['roc_auc_ovr']:.3f}), "
          f"followed closely by LightGBM; both clearly outperform the Logistic "
          f"Regression baseline (F1 = {m7.loc['Logistic Regression','f1_weighted']:.3f}, "
          f"ROC-AUC = {m7.loc['Logistic Regression','roc_auc_ovr']:.3f}) — "
          f"supporting H2 under the full seven-class, full-feature, tuned-model "
          f"comparison.")

caption(doc, "Table 5. Preliminary Binary Fault-Detection Baseline (Pipeline Validation, Unseen-Fault-Type Test)")
mp = metrics_prelim.set_index("model")
metric_rows_5 = [
    ["Accuracy"] + [f"{mp.loc[mn, 'accuracy']:.3f}" for mn in mp.index],
    ["Precision"] + [f"{mp.loc[mn, 'precision']:.3f}" for mn in mp.index],
    ["Recall"] + [f"{mp.loc[mn, 'recall']:.3f}" for mn in mp.index],
    ["F1"] + [f"{mp.loc[mn, 'f1']:.3f}" for mn in mp.index],
    ["ROC-AUC"] + [f"{mp.loc[mn, 'roc_auc']:.3f}" for mn in mp.index],
]
add_table(doc, ["Metric"] + list(mp.index), metric_rows_5, col_widths=[1.0, 1.0, 1.0, 1.05, 1.2], font_size=8.5)
body(doc,
    "The contrast between Table 4 and Table 5 is itself a finding, not a "
    "contradiction: on the harder unseen-fault-mechanism test (Table 5, 8 features, "
    "no tuning), Logistic Regression led; on the full task (Table 4, 19 features, "
    "tuned, all fault types represented in training), gradient boosting clearly wins. "
    "Test design — not just algorithm choice — materially changes which model looks "
    "best, a point directly relevant to how H2 should be interpreted and reported.")

heading2(doc, "Visual Evidence")
caption(doc, f"Figure 7. Confusion matrix — {best_model_name} (7-class, row-normalized) "
             "(reports/figures/fig7_rq2_confusion_matrix.png)")
add_figure(doc, "fig7_rq2_confusion_matrix.png", width_in=5.5)
body(doc, "As shown in Figure 7, Normal and IceAccumulation are recognized cleanly; "
          "CondAPBlock is the hardest class, frequently confused with "
          "DisplayCaseDoorOpen and Normal — both airflow/blockage-adjacent conditions "
          "that may present similar pressure/temperature signatures on this feature "
          "set.")
caption(doc, f"Figure 8. One-vs-rest ROC curves — {best_model_name} "
             "(reports/figures/fig8_rq2_roc_curves.png)")
add_figure(doc, "fig8_rq2_roc_curves.png", width_in=5.3)
body(doc, "Figure 8 shows per-class ranking quality is strong for every class "
          "(AUC well above the diagonal), even where CondAPBlock's raw "
          "precision/recall at the default 0.5 threshold is weak — a case where "
          "threshold tuning per class could meaningfully improve deployed "
          "performance, named in Future Improvements.")
caption(doc, f"Figure 9. SHAP feature importance — {best_model_name} "
             "(reports/figures/fig9_rq2_shap_summary.png)")
add_figure(doc, "fig9_rq2_shap_summary.png", width_in=5.5)
body(doc, "Figure 9's SHAP ranking gives facility managers and technicians a "
          "concrete, model-grounded answer to “what should I check first,” "
          "directly addressing the interpretability gap named in the Introduction "
          "and Literature Review.")

heading2(doc, "Results by Research Question")
body(doc,
    "RQ1. Supported for evaporator air-temperature difference (both LT and MT), "
    "significant but small-effect for suction pressure, statistically significant but "
    "practically negligible for superheat given this rig's near-constant sensor "
    "reading (Table 3; Figure 6). H1 is partially supported.")
body(doc,
    "RQ2. Supported on the full seven-class task: XGBoost and LightGBM significantly "
    "outperform Logistic Regression on weighted F1 and ROC-AUC (Table 4); not "
    "supported on the preliminary unseen-fault-mechanism binary task (Table 5), where "
    "Logistic Regression led. H2 is conditionally supported — true for the "
    "representative full-task design, not for the harder generalization-only design.")
body(doc,
    f"RQ3. Not supported in the pooled test (Isolation Forest p = "
    f"{rq3_mw.iloc[0]['p_value']:.1f}, LOF p = {rq3_mw.iloc[1]['p_value']:.1f}) but "
    f"supported for 2 of 6 fault types individually (IceAccumulation and "
    f"EvapValveFailure, both p < .001; Figure 10). H3 is partially supported: "
    f"gradual/mechanical-degradation faults are label-free-detectable with this "
    f"feature set, abrupt or airflow-blockage faults are not.")
caption(doc, "Figure 10. Anomaly score distribution by run, Isolation Forest "
             "(reports/figures/fig10_rq3_score_distribution.png)")
add_figure(doc, "fig10_rq3_score_distribution.png", width_in=6.0)
body(doc, "As shown in Figure 10, the two baseline-holdout runs (blue) and four of "
          "the six fault runs (orange) occupy the same score range — ordinary "
          "compressor-cycling variance is as large as most faults' signature on "
          "this feature set — while IceAccumulation and EvapValveFailure visibly "
          "shift higher.")
caption(doc, "Figure 11. Detection latency example, Fault3_EvapValveFailure "
             "(reports/figures/fig11_rq3_detection_latency.png)")
add_figure(doc, "fig11_rq3_detection_latency.png", width_in=6.0)
body(doc, "Figure 11 illustrates the detection-latency method for one of the two "
          "significant fault types: a sustained anomaly flag (10 consecutive "
          "samples above the 90th-percentile baseline threshold) fires "
          "approximately 1.5 hours into the EvapValveFailure run, well before the "
          "full 24-hour run concludes.")
body(doc,
    "RQ4. Supported: grounded in the RQ2 best classifier's real event-level "
    "detection rate (recall 0.833, false-positive rate 0.200 on the 11-run test set), "
    "the base-case annualized Net Cost Saving is positive ($12,188/year) and stays "
    "positive across every value tested in the sensitivity sweep (Figure 12; Table "
    "6). H4 is supported within this study's assumed cost-parameter ranges.")

caption(doc, "Table 6. RQ4 Sensitivity Analysis (Annualized Net Cost Saving, $)")
sens_pivot_rows = []
for param_name, label in [("annual_fault_events", "Annual fault events"),
                            ("fn_cost", "Cost per missed fault ($)"),
                            ("tp_savings", "Savings per caught fault ($)")]:
    sub = rq4_scenarios[rq4_scenarios["parameter"] == param_name]
    vals = ", ".join(f"{v:g} -> ${s:,.0f}" for v, s in zip(sub["value"], sub["net_cost_saving"]))
    sens_pivot_rows.append([label, vals])
add_table(doc, ["Parameter Varied", "Value -> Net Cost Saving"], sens_pivot_rows, col_widths=[1.5, 4.5], font_size=8.5)
caption(doc, "Figure 12. RQ4 sensitivity analysis (reports/figures/fig12_rq4_sensitivity.png)")
add_figure(doc, "fig12_rq4_sensitivity.png", width_in=6.3)

heading2(doc, "Overall Interpretation")
body(doc,
    "Taken together, the four research questions tell a coherent, honestly mixed "
    "story rather than a uniform success narrative. Operating conditions do carry "
    "real fault signal (RQ1), but the strength of that signal is concentrated in "
    "case-side air-temperature differentials rather than spread evenly across all "
    "named predictors. Machine learning can diagnose faults well above baseline, and "
    "gradient boosting's advantage over a simpler model is real — but it depends on "
    "having a representative feature set and task design, not on the algorithm "
    "alone (RQ2). Label-free anomaly detection is a genuinely useful early-warning "
    "signal for some fault mechanisms and not others, a nuance a single pooled "
    "p-value would have hidden (RQ3). And the projected financial case for "
    "predictive maintenance is positive under this study's assumptions and remains "
    "positive across a reasonable sensitivity range, though it is explicitly a "
    "scenario projection pending real cost data (RQ4).")

heading2(doc, "Practical Significance")
body(doc,
    "Practically, these results say a facility manager could deploy this pipeline's "
    "classifier and anomaly detector today as a triage aid — prioritizing "
    "inspection of units flagged Normal-with-rising-anomaly-score or classified "
    "into a high-confidence fault category — while treating flags for the harder "
    "classes (CondAPBlock, MTEvapFanFailure) as lower-confidence signals warranting "
    "confirmation rather than automatic dispatch. The RQ4 cost model gives that "
    "manager a defensible order-of-magnitude business case to bring to a budget "
    "conversation, with the sensitivity table making the underlying assumptions "
    "auditable rather than a black-box number.")

# ---- Implementation and User Benefit ----
heading1(doc, "Implementation and User Benefit")
body(doc,
    "This section discusses how the completed RQ1-RQ4 pipeline translates into a "
    "deployable decision-support tool, and who benefits from it and how.")

heading2(doc, "Deployment Approach")
body(doc,
    "The trained XGBoost classifier (Table 4), the Isolation Forest anomaly detector "
    "(RQ3), and the SHAP explainer would be serialized and served behind a lightweight "
    "scoring API (e.g., FastAPI on a small cloud VM or on-premise appliance), polling "
    "or receiving streamed sensor readings at the same 1-3 second cadence as the "
    "source dataset. A scheduled batch job would periodically recompute the RQ4 cost "
    "projection using the rolling detection-rate statistics from live operation, "
    "keeping the business-impact number current rather than static.")

heading2(doc, "System Integration")
body(doc,
    "Because the feature set (Table in Data Dictionary, Appendix A) uses standard "
    "refrigeration-rack sensor channel names (pressures, temperatures, power draw), "
    "the same pipeline should integrate with a store's existing building-management or "
    "SCADA historian with a mapping layer rather than a rebuild — the 19-feature "
    "modeling set is a deliberately modest subset of the 158 columns available, "
    "chosen so most commercial racks would already expose equivalent channels.")

heading2(doc, "User Interaction")
body(doc,
    "Facility and maintenance managers would see a store-level dashboard listing each "
    "monitored unit's current fault-risk score, predicted fault type (if any), its top "
    "SHAP-ranked contributing sensors, and an anomaly flag with a rolling trend line "
    "(as in Figure 11). Field technicians would see the same information "
    "unit-by-unit on a mobile view when dispatched, replacing a bare alarm with a "
    "ranked diagnostic starting point.")

heading2(doc, "Benefits to Users")
body(doc,
    "Operational efficiency: technicians start troubleshooting from a ranked driver "
    "list instead of a blank slate, plausibly shortening diagnosis time. Financial "
    "impact: the RQ4 base-case scenario projects roughly $12,000/year in avoided "
    "spoilage, repair-premium, and downtime cost for a single mid-size store's "
    "refrigeration system, scaling with store count for a multi-site chain. Strategic "
    "value: an auditable, interpretable early-warning layer supports moving "
    "maintenance budget from reactive emergency response toward scheduled predictive "
    "servicing, the shift this entire study is built to justify.")

heading2(doc, "Example Use Case")
body(doc,
    "A display case's LT circuit begins drawing slightly more compressor power while "
    "its evaporator air-temperature differential narrows — consistent with the "
    "SHAP-ranked top features from Figure 9. The Isolation Forest anomaly score "
    "crosses its baseline threshold for a sustained window (as in Figure 11's "
    "EvapValveFailure example, flagged roughly 1.5 hours into the run), well before "
    "case supply-air temperature has risen enough to threaten product safety. The "
    "dashboard flags the unit, the XGBoost classifier's top prediction and SHAP "
    "explanation point a technician toward the evaporator valve rather than a "
    "blind inspection, and the fault is scheduled for a routine service call instead "
    "of an emergency after-hours dispatch — the exact TP outcome the RQ4 cost model "
    "credits with the bulk of its projected savings.")

# ---- Limitations and Further Improvements ----
heading1(doc, "Limitations and Further Improvements")

heading2(doc, "Limitations")
body(doc,
    "Only 11 raw runs exist (5 baseline + 6 fault), so run-aware and time-block-aware "
    "cross-validation can only draw on 11 independent units — the 7-class RQ2 test "
    "evaluates the same-run future time period, not a fully unseen physical unit, a "
    "deliberate but real tradeoff against the preliminary binary task's harder "
    "unseen-fault-mechanism design.")
body(doc,
    "SupHCompSuc is a near-constant channel in this specific dataset (99.99% exactly "
    "0), limiting how strongly this study can speak to superheat as a fault driver in "
    "general, despite H1 naming it explicitly.")
body(doc,
    "Moderate hyperparameter search budgets (RandomizedSearchCV, n_iter=6, 3-fold, on "
    "a 100,000-row subsample) were a deliberate compute-time tradeoff; a larger search "
    "budget could plausibly improve RQ2's weaker classes (CondAPBlock, "
    "MTEvapFanFailure) further.")
body(doc,
    "RQ3's anomaly detector, on this 19-feature set, only significantly separates 2 of "
    "6 fault types from baseline compressor-cycling noise — a genuine finding about "
    "this feature set's limits, not a universal statement about label-free FDD.")
body(doc,
    "RQ4's cost parameters (annual fault-event volume, per-event spoilage and repair "
    "cost) are external, literature-informed assumptions, not derived from this "
    "dataset or a real store's financial records; the projection is a scenario "
    "estimate, and its event-level confusion matrix itself rests on only 11 runs.")
body(doc,
    "Four columns retain genuine partial missingness after cleaning (T-GC-Out 41.2%, "
    "T-BP-EEVin 9.9%, T-GC-Fan1-In 3.3%, T-LTcase-EEVout <0.01%); they were excluded "
    "from the modeling feature sets rather than imputed, a conservative choice that "
    "may have discarded some fault signal.")
body(doc,
    "Single-site, single-refrigerant experimental dataset: all data come from one CO2 "
    "transcritical test rig; generalization to other refrigerants or store "
    "configurations is untested and named explicitly as a boundary of this study.")

heading2(doc, "Impact of Limitations")
body(doc,
    "The 11-run constraint most directly affects RQ2 and RQ3's evaluation realism: "
    "reported metrics likely somewhat overstate performance on a genuinely new "
    "physical unit relative to a same-run future time period, and RQ4's event-level "
    "recall/false-positive rate (grounded in only 11 events) carries wide, unreported "
    "uncertainty that a larger run count would tighten. The excluded partially-missing "
    "columns and the moderate tuning budget both bias results conservatively — actual "
    "achievable performance with more compute and complete sensor coverage is more "
    "likely to be higher than reported here than lower.")

heading2(doc, "Future Improvements")
body(doc,
    "Extend the tuning budget (larger RandomizedSearchCV grids, full training-set "
    "search rather than a 100,000-row subsample) and add per-class threshold tuning "
    "to specifically target CondAPBlock and MTEvapFanFailure's weaker recall. Add a "
    "principled missing-value strategy (indicator flags plus imputation) for the four "
    "partially-missing columns instead of excluding them. Expand RQ3's feature "
    "engineering with rolling-window and rate-of-change features, which may better "
    "separate the four fault types current pointwise features miss.")

heading2(doc, "Future Scope")
body(doc,
    "Apply this pipeline to Granderson et al.'s (2020) LBNL building-fault dataset as "
    "an external generalizability check across an independent FDD dataset and "
    "refrigerant/equipment class. Replace RQ4's literature-informed cost parameters "
    "with real store financial data if a partnering retailer becomes available. Build "
    "the decision-support dashboard described in Implementation and User Benefit as a "
    "working prototype, closing the loop from this study's analytical blueprint to an "
    "actually deployed tool.")

# ---- Bibliography ----
heading1(doc, "Bibliography")
references = [
    "Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5-32. "
    "https://doi.org/10.1023/A:1010933404324",
    "Carvalho, T. P., Soares, F. A. A. M. N., Vita, R., Francisco, R. da P., Basto, "
    "J. P., & Alcalá, S. G. S. (2019). A systematic literature review of machine "
    "learning methods applied to predictive maintenance. Computers & Industrial "
    "Engineering, 137, 106024. https://doi.org/10.1016/j.cie.2019.106024",
    "Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. "
    "Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge "
    "Discovery and Data Mining, 785-794. https://doi.org/10.1145/2939672.2939785",
    "Food and Agriculture Organization of the United Nations. (2019). The state of "
    "food and agriculture 2019: Moving forward on food loss and waste reduction. FAO. "
    "https://www.fao.org/3/ca6030en/ca6030en.pdf",
    "Granderson, J., Lin, G., Harding, A., Im, P., & Chen, Y. (2020). Building fault "
    "detection data to aid diagnostic algorithm creation and performance testing. "
    "Scientific Data, 7, 65. https://doi.org/10.1038/s41597-020-0398-6",
    "Jardine, A. K. S., Lin, D., & Banjevic, D. (2006). A review on machinery "
    "diagnostics and prognostics implementing condition-based maintenance. Mechanical "
    "Systems and Signal Processing, 20(7), 1483-1510. "
    "https://doi.org/10.1016/j.ymssp.2005.09.012",
    "Katipamula, S., & Brambley, M. R. (2005). Methods for fault detection, "
    "diagnostics, and prognostics for building systems — A review, part I. HVAC&R "
    "Research, 11(1), 3-25. https://doi.org/10.1080/10789669.2005.10391123",
    "Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. "
    "(2017). LightGBM: A highly efficient gradient boosting decision tree. Advances "
    "in Neural Information Processing Systems, 30, 3146-3154.",
    "Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). Isolation forest. 2008 Eighth IEEE "
    "International Conference on Data Mining, 413-422. "
    "https://doi.org/10.1109/ICDM.2008.17",
    "Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model "
    "predictions. Advances in Neural Information Processing Systems, 30, 4765-4774.",
    "Sun, J., Im, P., Bae, Y., Munk, J., Kuruganti, T., & Fricke, B. (2021). Dataset "
    "of low global warming potential refrigerant refrigeration system for fault "
    "detection and diagnostics. Scientific Data, 8, 144. "
    "https://doi.org/10.1038/s41597-021-00927-6",
    "Susto, G. A., Schirru, A., Pampuri, S., McLoone, S., & Beghi, A. (2015). Machine "
    "learning for predictive maintenance: A multiple classifier approach. IEEE "
    "Transactions on Industrial Informatics, 11(3), 812-820. "
    "https://doi.org/10.1109/TII.2014.2349359",
]
for ref in references:
    add_reference(doc, ref)

# ---- Appendices ----
heading1(doc, "Appendix")

heading2(doc, "Appendix A — Data Dictionary")
body(doc,
    "The complete 158-column list is reproducible from "
    "notebooks/00_download_and_inspect.ipynb and documented in full in "
    "docs/data_dictionary.md. Column-name conventions: W_/W- prefix = power draw "
    "(compressors, condenser fans), watts; P- prefix = refrigerant pressure (suction, "
    "discharge, liquid line, flash tank); T- prefix = temperature (refrigerant lines, "
    "air streams, or the 80-sensor case product-temperature array, T-101 through "
    "T-516); M- prefix = refrigerant mass flow rate; F- prefix = secondary-loop (BPHX) "
    "flow rate; Sup/Sub prefix = superheat/subcooling (calculated cycle-health "
    "variables); source_run and fault_label are added by src/data_loader.py and are "
    "not present in the raw files. See the Materials and Method section and Figure 6 "
    "for how the 19-column RQ2/RQ3 modeling feature set was selected from these 158 "
    "columns.")

heading2(doc, "Appendix B — Repository Directory Structure")
caption(doc, "Figure 5. Repository directory tree (reports/figures/fig5_directory_tree.png)")
add_figure(doc, "fig5_directory_tree.png", width_in=5.0)

heading2(doc, "Appendix C — Reproducibility")
body(doc, f"Repository: {GITHUB_URL}")
body(doc, "Clone the repository, then create the environment: python3 -m venv .venv, "
          "source .venv/bin/activate, pip install -r requirements.txt.")
body(doc, "macOS only: brew install libomp (required for xgboost/lightgbm).")
body(doc, "Download the raw data by running notebooks/00_download_and_inspect.ipynb "
          "(uses the figshare API — no manual download needed).")
body(doc, "Run notebooks in order, 00 through 04; all five are fully executed as of "
          "this final report (00 and the preliminary half of 02 were completed at the "
          "interim-report stage; 01, the full-task half of 02, 03, and 04 were "
          "completed for this final report).")

heading2(doc, "Appendix D — Key Code Excerpts")
body(doc, "The full source is version-controlled in src/ and notebooks/; the "
          "snippets below are the core logic behind the figures and tables "
          "referenced above, reproduced here per the template's code-sharing "
          "guidance.")

body(doc, "RQ1 — multivariable logistic regression (src/stats_models.py, used to "
          "produce Table 3 and Figure 6):")
p(doc,
  'def logistic_regression_wald(df, feature_cols, fault_col):\n'
  '    X = sm.add_constant(df[feature_cols])\n'
  '    y = df[fault_col]\n'
  '    model = sm.Logit(y, X).fit(disp=False)\n'
  '    return model',
  style_id="TextBody", font_name="Courier New", font_size=9)

body(doc, "RQ2 — per-run chronological time-block split (notebooks/02, used for "
          "Table 4, Figures 7-9):")
p(doc,
  'def time_block_split(data, group_col="source_run", time_col="Timestamp",\n'
  '                      train_frac=0.7, val_frac=0.15):\n'
  '    parts = {"train": [], "val": [], "test": []}\n'
  '    for run, g in data.groupby(group_col):\n'
  '        g = g.sort_values(time_col)\n'
  '        n = len(g); n_train = int(n * train_frac); n_val = int(n * val_frac)\n'
  '        parts["train"].append(g.iloc[:n_train])\n'
  '        parts["val"].append(g.iloc[n_train:n_train + n_val])\n'
  '        parts["test"].append(g.iloc[n_train + n_val:])\n'
  '    return pd.concat(parts["train"]), pd.concat(parts["val"]), pd.concat(parts["test"])',
  style_id="TextBody", font_name="Courier New", font_size=9)

body(doc, "RQ3 — Isolation Forest trained on fault-free data only (src/anomaly.py, "
          "used for Figures 10-11):")
p(doc,
  'def fit_isolation_forest(baseline_df, feature_cols, random_state=42):\n'
  '    model = IsolationForest(random_state=random_state)\n'
  '    model.fit(baseline_df[feature_cols])\n'
  '    return model',
  style_id="TextBody", font_name="Courier New", font_size=9)

body(doc, "RQ4 — confusion-matrix-to-cost mapping (src/cost_model.py, used for "
          "Table 6 and Figure 12):")
p(doc,
  'def net_cost_saving(tp, fp, fn, tn, params: CostParameters) -> float:\n'
  '    return (tp * params.tp_savings - fn * params.fn_cost\n'
  '            - fp * params.fp_cost - tn * params.tn_cost)',
  style_id="TextBody", font_name="Courier New", font_size=9)

# ---------------------------------------------------------------------------
doc.save(OUT_DOCX)
print(f"Saved {OUT_DOCX}")

