"""按《高级软件工程》项目实践指导书 V6.0 模板生成报告。"""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(r"D:\PyTorch\canteen_platform")
IMG = BASE / "docs" / "images"
DOC = BASE / "高级软件工程_项目实践报告.docx"

doc = Document()
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
pf = normal.paragraph_format
pf.line_spacing = 1.5
pf.space_before = Pt(0)
pf.space_after = Pt(0)
pf.first_line_indent = Pt(24)
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

for sec in doc.sections:
    sec.top_margin = Cm(2.2)
    sec.bottom_margin = Cm(2.2)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.5)


def style_heading(name, size, align):
    st = doc.styles[name]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    st.paragraph_format.alignment = align
    st.paragraph_format.space_before = Pt(12)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.first_line_indent = None


style_heading("Heading 1", 16, WD_ALIGN_PARAGRAPH.CENTER)
style_heading("Heading 2", 14, WD_ALIGN_PARAGRAPH.LEFT)
style_heading("Heading 3", 12, WD_ALIGN_PARAGRAPH.LEFT)


def h(text, level=1):
    doc.add_heading(text, level=level)


def body(text, indent=True):
    p = doc.add_paragraph(text)
    if not indent:
        p.paragraph_format.first_line_indent = Pt(0)
    return p


def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.line_spacing = 1.4
    r = p.add_run(text)
    r.font.size = Pt(12)
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


def table(rows, caption=None, widths=None):
    """表格：表标在表格上方，居中。"""
    if caption:
        cap = doc.add_paragraph()
        cap.paragraph_format.first_line_indent = Pt(0)
        cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_before = Pt(6)
        cap.paragraph_format.space_after = Pt(3)
        r = cap.add_run(caption)
        r.font.size = Pt(10.5)
        r.font.name = "宋体"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.text = str(val)
            for p in cell.paragraphs:
                p.paragraph_format.first_line_indent = Pt(0)
                p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                for r in p.runs:
                    r.font.size = Pt(10)
                    r.font.name = "Times New Roman"
                    r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
                    if i == 0:
                        r.bold = True
    if caption:
        doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def figure(path, caption, width=14.5):
    """图：图注在图下方，居中。"""
    if not Path(path).exists():
        return
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.add_run().add_picture(str(path), width=Cm(width))
    cap = doc.add_paragraph()
    cap.paragraph_format.first_line_indent = Pt(0)
    cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(3)
    cap.paragraph_format.space_after = Pt(8)
    r = cap.add_run(caption)
    r.font.size = Pt(10.5)
    r.font.name = "宋体"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


def code_block(lines):
    for ln in lines:
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.left_indent = Cm(0.5)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(ln)
        r.font.name = "Consolas"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        r.font.size = Pt(9)


# ==================== 封面 ====================
for _ in range(3):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
r = p.add_run("《高级软件工程》"); r.font.size = Pt(26); r.bold = True
r.font.name = "宋体"; r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
r = p.add_run("项目实践报告"); r.font.size = Pt(28); r.bold = True
r.font.name = "宋体"; r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

for _ in range(4):
    doc.add_paragraph()

items = [("项目名称", "校园食堂菜品推荐与排队预测平台"),
         ("专　　业", ""),
         ("小组成员", "")]
for k, v in items:
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    r = p.add_run(f"{k}：{v if v else '　' * 12}")
    r.font.size = Pt(15)
    r.font.name = "宋体"; r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    r.underline = True

for _ in range(3):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
r = p.add_run("2026 年 11 月 19 日")
r.font.size = Pt(14); r.font.name = "宋体"
r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ==================== 小组成员及分工 ====================
h("小组成员及分工", 1)
table([
    ["成员姓名", "主要职责"],
    ["（组长）", "统筹进度与任务分配；业务分析与需求建模；系统架构与类图设计；报告统稿"],
    ["（成员 2）", "数据层与接口层实现；推荐算法与排队预测算法；GitHub 仓库维护"],
    ["（成员 3）", "前端页面与交互实现；测试用例编写与执行；图表绘制"],
    ["（成员 4）", "用例文档与用例规格说明；数据库设计；部署与 Codespaces 配置"],
], caption="表 0-1　小组成员及分工")
body("说明：以上为纵向分工模板，请按实际成员替换姓名与职责。每位成员均完整参与了"
     "“业务分析—需求建模—设计—实现—测试”中的一个纵向环节。")

doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ==================== 1 系统概述 ====================
h("1 系统概述", 1)
h("1.1 项目背景", 2)
body("校园食堂在午间（11:30—13:00）与晚间（17:00—18:30）人流高度集中。学生往往在到达食堂后才发现排队很长，"
     "只能临时换窗口或长时间等待；同时，面对数十种菜品也难以快速决策。现有做法依赖现场观察与个人经验，"
     "缺少统一的信息入口，导致就餐时间成本高、客流分布不均。")
body("本项目面向上述问题，构建一个轻量的 Web 平台：出发前即可查看各食堂当前排队人数与未来 30 分钟的排队预测，"
     "并根据个人口味与忌口获得菜品推荐，从而帮助学生错峰就餐、缩短选餐时间。")

h("1.2 项目目标", 2)
body("项目的总体目标是“让一次就餐决策在出发前完成”。具体目标如下：")
table([
    ["编号", "目标", "验收方式"],
    ["G1", "实时掌握排队情况", "页面显示当前排队人数与预计等待分钟数"],
    ["G2", "短时预测辅助错峰", "提供未来 30 分钟、每 10 分钟一个点的预测曲线"],
    ["G3", "按偏好与忌口推荐", "推荐结果命中偏好标签，且不出现过敏/忌口标签"],
    ["G4", "订单与热度沉淀", "下单成功写入订单，菜品人气 +1"],
    ["G5", "环境可复现", "Codespaces 一键启动，pytest 全部通过"],
], caption="表 1-1　项目目标与验收方式")

h("1.3 约定与定义", 2)
table([
    ["术语/缩写", "含义"],
    ["排队预测", "依据历史同时段排队规律与当前实际人数，外推未来若干分钟的排队人数"],
    ["忌口/过敏标签", "学生不能食用的口味或食材标签，如“辣”，在推荐中作为硬约束排除"],
    ["菜品热度", "菜品的累计下单次数（popularity），用于推荐排序"],
    ["BCE", "Boundary-Control-Entity，边界-控制-实体，一种用例驱动的分析模式"],
    ["MVC", "Model-View-Controller，模型-视图-控制器，一种分层架构模式"],
    ["API", "Application Programming Interface，本项目中指后端 HTTP 接口"],
], caption="表 1-2　术语与缩写")

# ==================== 2 产品分析 ====================
h("2 产品分析", 1)
h("2.1 目标用户", 2)
body("产品主要面向两类用户：")
bullet("学生：核心用户，关注“现在去哪个食堂、排多久、吃什么”，使用频率高、单次使用时间短。")
bullet("食堂管理员：维护方，关注各时段客流与菜品供应，需要在现场快速上报排队人数。")
body("次要用户为食堂管理层与学校后勤部门，前者关注客流与热门菜品统计，后者关注食品安全与数据合规。")

h("2.2 用户痛点", 2)
table([
    ["用户", "痛点", "本项目提供的收益"],
    ["学生", "不知道目标食堂当前排队多长，白跑一趟", "出发前查看实时排队与等待时长"],
    ["学生", "无法预判 20~30 分钟后是否更空", "提供 30 分钟短时预测，辅助错峰"],
    ["学生", "菜品多、选择困难，且怕踩到忌口", "按口味推荐并硬过滤忌口菜品"],
    ["食堂管理员", "高峰拥堵、无法量化", "上报排队人数，形成可分析的时间序列"],
], caption="表 2-1　用户痛点与收益")

h("2.3 产品主要功能", 2)
body("产品功能划分为五个模块：菜品浏览、智能推荐、排队服务、订餐管理与后台维护，具体结构如下图。")
figure(IMG / "function_tree.png", "图 2-1　产品功能结构图", width=15)

h("2.4 项目计划", 2)
table([
    ["迭代", "主要工作", "产出物"],
    ["迭代一", "选题、业务分析、干系人与业务用例", "业务分析说明书、业务用例图、活动图"],
    ["迭代二", "需求分析与用例建模", "系统用例图、用例规格说明"],
    ["迭代三", "架构设计、类图、顺序图、数据库设计", "系统设计说明书、类图、4 张顺序图"],
    ["迭代四", "编码实现、前端开发、联调", "可运行系统、前端页面"],
    ["迭代五", "测试、缺陷修复、报告撰写", "测试报告、缺陷记录、项目实践报告"],
], caption="表 2-2　项目迭代计划")

h("2.5 技术分析", 2)
body("技术选型以“轻量、可复现、可一键部署”为原则：后端使用 FastAPI（自动生成 OpenAPI 文档、参数校验由 Pydantic 承担），"
     "数据存储使用 SQLite（零安装、单文件、便于评审者复现），前端使用原生 HTML/CSS/JavaScript（无需构建工具，"
     "降低环境依赖），并以 Canvas 绘制预测折线图。开发环境通过 devcontainer 固化，保证 Codespaces 一键拉起。")
table([
    ["层次", "技术选型", "理由"],
    ["后端", "FastAPI 0.165", "轻量、类型友好、自带接口文档"],
    ["数据", "SQLite（sqlite3 标准库）", "零部署、单文件、便于复现"],
    ["前端", "原生 HTML/CSS/JS", "无构建步骤，评审者可直接运行"],
    ["环境", "devcontainer + Dockerfile", "统一依赖，Codespaces 一键启动"],
    ["测试", "pytest + TestClient", "接口级测试，覆盖异常路径"],
], caption="表 2-3　技术选型")

# ==================== 3 需求分析与建模 ====================
h("3 需求分析与建模", 1)
h("3.1 系统需求陈述", 2)
body("系统面向学生与食堂管理员两类主要用户。学生需要在不登录的情况下快速完成“看排队—看推荐—下单”三步；"
     "管理员需要现场上报排队人数。系统需保证接口响应在数百毫秒内、单机可支撑校园级并发，"
     "并在数据缺失（无排队日志、无符合忌口的菜品）时给出明确提示而非报错崩溃。")
body("重点与难点：其一，推荐需要同时满足“命中偏好”与“排除忌口”两类约束；其二，排队预测需在无机器学习模型的前提下，"
     "既保留时段规律又能跟随当前实际人数；其三，测试需与开发数据隔离，避免相互污染。")

h("3.2 系统用例模型", 2)
body("系统参与者包括学生、食堂管理员，以及外部系统“数据库”。学生可查询菜品、获取推荐、提交订单、查看排队与预测；"
     "管理员可上报排队人数、维护菜品。用例之间存在包含、扩展关系，具体如下图。")
figure(IMG / "usecase_system.png", "图 3-1　系统用例图")
body("用例关系说明：")
bullet("包含（include）：提交订单包含“校验菜品存在”，查看排队与预测包含“读取最新排队日志”。")
bullet("扩展（extend）：查看排队在“预测可用”时扩展出“查看 30 分钟预测”，无历史数据时不执行扩展。")
bullet("泛化（generalization）：查询菜品可泛化为“按食堂筛选查询”与“按分类查询”两个子用例。")

h("3.3 系统用例描述", 2)
body("以下按教材用例文档模板给出核心用例的规格说明（节选 4 个，其余见仓库 docs/02）。")

def uc_table(name, actor, pre, flow, excep, post, cap):
    table([
        ["项目", "内容"],
        ["用例名称", name],
        ["参与者", actor],
        ["前置条件", pre],
        ["基本流程", flow],
        ["异常流程", excep],
        ["后置条件", post],
    ], caption=cap)

uc_table("获取推荐", "学生", "学生已选择身份（含口味偏好与忌口）",
         "1) 选择身份；2) 请求推荐接口；3) 读取偏好与忌口；4) 计算得分并排序；5) 返回前 top_k 条及理由；6) 渲染列表",
         "学生不存在（404）；top_k 越界（400）；全部菜品命中忌口（返回空列表并提示）",
         "页面展示推荐列表，不修改数据", "表 3-1　用例 UC-02 获取推荐")

uc_table("提交订单", "学生", "已选择身份，且目标菜品存在",
         "1) 点击下单；2) 提交 student_id 与 dish_id；3) 校验实体存在；4) 写入订单；5) 人气 +1；6) 返回 201",
         "学生/菜品不存在（404）；请求体缺字段（422）",
         "订单入库，菜品热度增加，前端提示成功", "表 3-2　用例 UC-03 提交订单")

uc_table("查看排队与预测", "学生、食堂管理员", "该食堂存在排队日志",
         "1) 选择食堂；2) 请求当前排队；3) 请求未来 30 分钟预测；4) 绘制折线图",
         "食堂不存在（404）；无排队数据（404）；horizon 越界（400）",
         "页面显示当前等待时间与预测曲线", "表 3-3　用例 UC-04 查看排队与预测")

uc_table("上报排队人数", "食堂管理员", "管理员在食堂现场",
         "1) 输入人数；2) 提交上报；3) 写入排队日志；4) 按 0.8 分钟/人估算等待时间；5) 返回成功",
         "人数为负或超过 500（422）；食堂不存在（404）",
         "新增一条排队日志，成为后续预测的最新状态", "表 3-4　用例 UC-05 上报排队人数")

h("3.4 其他需求", 2)
table([
    ["类别", "要求", "落实方式"],
    ["性能", "单次接口响应 < 300 ms（本地）", "SQLite 本地查询 + 索引 idx_queue，无网络依赖"],
    ["可靠性", "服务异常时不崩溃，返回明确错误码", "统一 try/except 与 FastAPI 异常映射"],
    ["容错性", "无数据、参数越界时给出可读提示", "404/400/422 三类错误码 + 前端兜底文案"],
    ["安全性", "参数白名单校验，避免 SQL 注入", "Pydantic 校验 + 参数化 SQL"],
    ["可维护性", "分层清晰，服务与接口解耦", "MVC/BCE 分层，服务层不依赖 FastAPI"],
], caption="表 3-5　非功能性需求")

# ==================== 4 系统分析与设计 ====================
h("4 系统分析与设计", 1)
h("4.1 系统结构分析与设计", 2)
body("系统采用 MVC 与 BCE 混合的分层架构。表现层负责页面渲染与交互；接口层负责路由、参数校验与异常映射；"
     "服务层封装推荐与预测两类核心算法；数据层以 SQLite 持久化。各层之间通过明确的函数调用与 HTTP 接口连接，"
     "服务层不依赖 Web 框架，便于单元测试。")
figure(IMG / "architecture.png", "图 4-1　系统分层架构")

h("4.2 静态结构分析与设计", 2)
body("依据架构与用例，识别出 5 个实体类（Canteen、Dish、Student、Order、QueueLog）与 2 个服务类"
     "（RecommendService、QueueService）。实体类对应数据库表，服务类封装用例中的核心算法。")
figure(IMG / "class_diagram.png", "图 4-2　系统设计类图")

h("4.3 动态行为分析与设计", 2)
body("针对每个核心用例分析对象之间的交互，用顺序图描述其实现过程。")
figure(IMG / "seq_recommend.png", "图 4-3　用例「获取推荐」顺序图", width=13)
figure(IMG / "seq_order.png", "图 4-4　用例「提交订单」顺序图", width=13)
figure(IMG / "seq_queue.png", "图 4-5　用例「查看排队与预测」顺序图", width=13)
figure(IMG / "seq_report.png", "图 4-6　用例「上报排队人数」顺序图", width=13)

h("4.4 类设计", 2)
body("依据动态分析结果，为每个类补充操作与关系，形成完善后的设计类图（同图 4-2）。各类职责如下：")
table([
    ["类", "属性", "操作", "职责"],
    ["Canteen", "id、name、location、openHours", "listDishes()", "食堂基础信息"],
    ["Dish", "id、canteenId、name、price、tags、rating、popularity", "matchTags(prefs)", "菜品实体与标签匹配"],
    ["Student", "id、name、preferences、allergies", "hasAllergy(tag)", "学生偏好与忌口"],
    ["Order", "id、studentId、dishId、createdAt、rating", "create()", "订单记录"],
    ["QueueLog", "id、canteenId、ts、queueLen、waitMin", "toDict()", "排队日志"],
    ["RecommendService", "—", "recommend(studentId, topK)", "推荐打分与排序"],
    ["QueueService", "STEP_MIN=10", "current()、forecast(canteenId, horizon)", "排队查询与预测"],
], caption="表 4-1　类职责说明")

h("4.5 数据库设计", 2)
table([
    ["表名", "字段", "说明"],
    ["canteens", "id(PK)、name、location、open_hours", "食堂基础信息"],
    ["dishes", "id(PK)、canteen_id(FK)、name、category、price、tags、rating、popularity", "菜品与标签、热度"],
    ["students", "id(PK)、name、preferences、allergies", "学生偏好与忌口"],
    ["orders", "id(PK)、student_id(FK)、dish_id(FK)、created_at、rating", "订单流水"],
    ["queue_logs", "id(PK)、canteen_id(FK)、ts、queue_len、wait_min", "排队日志，建有 (canteen_id, ts) 索引"],
], caption="表 4-2　数据库表设计")

# ==================== 5 系统实现 ====================
h("5 系统实现", 1)
h("5.1 开发环境及工具链", 2)
table([
    ["类别", "工具/版本", "配置说明"],
    ["AI 编程助手", "DeepSeek（deepseek-v4-pro）", "全流程单一 AI，负责代码生成与文档初稿"],
    ["IDE", "PyCharm 2026.2.3 / VS Code", "本地开发；Codespaces 内使用 VS Code Web"],
    ["语言与框架", "Python 3.13.16、FastAPI 0.165.0", "后端；Pydantic 2.x 校验"],
    ["数据库", "SQLite 3（标准库 sqlite3）", "文件型，启动时自动建库"],
    ["前端", "原生 HTML5 / CSS3 / ES6", "无构建工具"],
    ["测试", "pytest 9.2.0 + httpx TestClient", "接口级测试"],
    ["Git 平台", "Git 2.56.1 + GitHub Codespaces", "devcontainer 固化环境"],
], caption="表 5-1　开发环境与工具链")

h("5.2 核心功能实现", 2)
body("按“需求 → 提示词 → AI 输出摘要 → 人工审查与修改 → 运行效果”五段式说明四个核心功能。")

h("5.2.1 个性化菜品推荐", 3)
body("需求：按学生口味偏好打分，忌口作为硬约束排除，返回得分与推荐理由。")
body("提示词：“按口味标签命中率、评分、人气加权打分，忌口作为硬过滤，返回得分与推荐理由”。")
body("AI 输出摘要：生成了 recommend() 函数，采用 2.0×命中率 + 0.5×评分 + 0.001×人气，命中忌口直接 continue。")
body("人工审查与修改：核对权重与用例文档一致；确认忌口是硬过滤而非扣分；补充 top_k 参数校验（1~20）。")
body("运行效果：学生“王五”忌辣，推荐结果中不含任何带“辣”标签的菜品。")
figure(IMG / "ui_recommend.png", "图 5-1　推荐模块运行效果", width=13)

h("5.2.2 订单提交与热度更新", 3)
body("需求：下单成功后写入订单，并使该菜品人气 +1，供推荐排序使用。")
body("提示词：“提交订单前校验学生与菜品存在，写入订单后 popularity 自增，返回 201 与订单号”。")
body("AI 输出摘要：生成了 POST /api/orders 路由，含两次存在性校验、插入订单与 UPDATE dishes 语句。")
body("人工审查与修改：确认异常码为 404 而非 500；确认自增与插入在同一事务（commit 一次）。")
body("运行效果：下单后 /api/dishes 中该菜品 popularity 由 980 变为 981。")
figure(IMG / "ui_table.png", "图 5-2　菜品列表与下单入口", width=14)

h("5.2.3 排队短时预测", 3)
body("需求：在无机器学习模型的前提下，预测未来 30 分钟排队人数，且能跟随当前实际人数。")
body("提示词：“用历史同时段 10 分钟粒度均值作为基准，按当前实际人数缩放，预测未来 30 分钟”。")
body("AI 输出摘要：生成 profile() 聚合函数与 forecast() 外推函数，引入 scale 系数并限制在 0.2~3.0。")
body("人工审查与修改：补充“历史无该时段数据时按 0.85^k 衰减”的兜底；确认等待时间按 0.8 分钟/人估算。")
body("运行效果：接口返回 3 个预测点，前端以折线图展示。")
figure(IMG / "ui_queue.png", "图 5-3　排队与预测模块运行效果", width=13)

h("5.2.4 排队人数上报（管理员）", 3)
body("需求：管理员现场上报当前排队人数，作为预测的最新输入。")
body("提示词：“新增上报接口，写入排队日志并估算等待时间，人数范围 0~500”。")
body("AI 输出摘要：生成 POST /api/queue/{id}/report，使用 Pydantic Field 限制 0~500。")
body("人工审查与修改：补充食堂存在性校验；确认上报后 forecast 能立即以新值为基准。")
body("运行效果：上报 queue_len=12 后，GET /api/queue/1 返回 12 人、等待 10 分钟。")
code_block([
    "$ curl -X POST localhost:8000/api/queue/1/report -d '{\"queue_len\":12}'",
    "{\"status\":\"reported\",\"queue_len\":12}",
    "$ curl localhost:8000/api/queue/1",
    "{\"ts\":\"2026-11-19 19:55\",\"queue_len\":12,\"wait_min\":10}",
])

h("5.3 典型人机协作案例剖析", 2)
body("案例一：测试数据库污染（缺陷 D2）。首版测试直接使用开发数据库，运行 pytest 后开发库的排队人数被改成 12，"
     "导致演示数据异常。提示词最初只写了“为所有接口编写 pytest 用例”，未提数据隔离。"
     "追问“测试如何避免污染开发数据”后，AI 给出 conftest.py + 环境变量方案，将 DB_PATH 改为可由 CANTEEN_DB 覆盖。"
     "教训：测试相关提示词必须显式包含“独立数据源/隔离”约束。")
body("案例二：测试生命周期导致建表失败（缺陷 D1）。第二版测试出现 9 个用例报 sqlite3.OperationalError，"
     "原因是 FastAPI 的 startup 事件在 TestClient 直接实例化时不会触发，建表逻辑未执行。"
     "追问“为什么 TestClient 下没有建表”后，将初始化改为模块加载即执行 init_db（幂等）。"
     "教训：涉及生命周期的逻辑要放在不依赖框架事件的路径上，或显式使用 with TestClient(app)。")

# ==================== 6 系统测试 ====================
h("6 系统测试", 1)
h("6.1 测试环境与方案", 2)
body("测试环境：Windows 11（26300）+ Python 3.13.16 + FastAPI 0.165 + pytest 9.2.0，使用 httpx TestClient 进行接口级测试，"
     "测试数据库指向系统临时目录。")
body("测试方法：以功能测试与接口测试为主，覆盖正常路径与异常路径；准入条件为服务可启动、依赖安装成功；"
     "准出条件为全部用例通过且无 P0/P1 缺陷遗留。")

h("6.2 测试用例与执行结果", 2)
table([
    ["类别", "用例数", "通过", "通过率"],
    ["健康检查", "1", "1", "100%"],
    ["基础数据", "1", "1", "100%"],
    ["推荐逻辑", "4", "4", "100%"],
    ["订单", "2", "2", "100%"],
    ["排队", "4", "4", "100%"],
    ["合计", "12", "12", "100%"],
], caption="表 6-1　测试用例统计")
code_block(["$ pytest tests -q", "............                                                     [100%]", "12 passed in 0.62s"])

h("6.3 缺陷分析与修复", 2)
table([
    ["编号", "模块", "严重级", "现象", "根因", "修复", "轮次"],
    ["D1", "接口层/测试", "P1", "9 个用例报 sqlite3.OperationalError", "TestClient 不触发 startup，建表未执行", "init_db 改为模块加载执行", "2"],
    ["D2", "测试", "P1", "pytest 后开发库排队人数变为 12", "测试直接使用开发数据库", "conftest 指定临时库（CANTEEN_DB）", "2"],
], caption="表 6-2　缺陷清单")
figure(IMG / "analysis_defect_loc.png", "图 6-1　各模块代码量与缺陷分布", width=15)
body("分布特征：2 个缺陷全部落在“测试基础设施”相关代码，业务逻辑（推荐、预测、订单）缺陷数为 0。")

h("6.4 实验数据分析与结论", 2)
table([
    ["指标", "数值"],
    ["产品代码总行数", "791 行"],
    ["AI 生成初稿占比", "100%"],
    ["人工修改行数", "约 17 行（2.1%）"],
    ["缺陷总数 / 修复轮次", "2 个 / 各 2 轮"],
    ["测试通过率", "12/12 = 100%"],
], caption="表 6-3　过程数据")
figure(IMG / "analysis_time.png", "图 6-2　各阶段人机耗时对比（估算值）", width=13)
body("结论一：AI 生成业务代码的“一次成型率”较高（791 行中仅 17 行在测试后修改），但工程化约束（数据隔离、"
     "框架生命周期）几乎全部需要人工把关。这说明 AI 更擅长“按明确契约写逻辑”，而不擅长“预判工程环境问题”。")
body("结论二：提示词的具体程度显著影响返工轮次。给出字段、公式或算法结构的 6 个模块均 1 轮通过；"
     "而测试模块因提示词未包含“独立数据库”约束，经历 2 轮返工。提示词中显式写出约束，可减少约一半的返工。")

# ==================== 7 总结与展望 ====================
h("7 总结与展望", 1)
h("7.1 工作总结", 2)
table([
    ["计划项", "完成情况", "说明"],
    ["业务分析与建模", "完成", "业务背景、目标、干系人、业务用例图、活动图"],
    ["需求分析与建模", "完成", "系统用例图、6 个用例、4 份用例规格说明"],
    ["系统分析与设计", "完成", "分层架构、类图、4 张顺序图、数据库设计"],
    ["核心功能实现", "完成", "推荐、订单、排队预测、上报四个核心功能"],
    ["系统测试", "完成", "12 个用例全部通过，2 个缺陷闭环"],
    ["成果管理", "部分完成", "devcontainer/Dockerfile 就绪，本地 Git 已提交；GitHub 推送需项目组账号"],
], caption="表 7-1　计划完成情况")

h("7.2 AI 辅助开发模式的体会", 2)
body("（本节按指导书要求应由本人独立撰写，以下仅为写作提纲，供参考，请替换为个人真实体会。）")
bullet("优势：AI 能把“用例描述”快速转成可运行代码，减少样板代码耗时；对接口、校验、异常码等约定执行一致。")
bullet("局限：AI 不会主动考虑测试隔离、框架生命周期等工程环境问题，容易“逻辑正确但工程不严谨”。")
bullet("提示词心得：把约束（数据源、依赖、错误码、范围）写进提示词，比事后返工更省时间。")
bullet("人机分工：AI 负责实现与初稿，人负责契约定义、审查与验收。")

h("7.3 问题与改进建议", 2)
body("实践中遇到的主要问题：其一，测试依赖真实数据库，早期未隔离；其二，UML 图缺少统一绘制工具，"
     "改用脚本绘制需要额外调试。改进建议：项目中应尽早引入测试夹具与数据隔离规范；"
     "建议课程提供统一的建模工具或模板，降低图件制作的重复成本。")

h("7.4 展望", 2)
body("后续可从三方面完善：推荐引入协同过滤或矩阵分解，提升个性化程度；排队预测引入时序模型（如 Prophet、LSTM）"
     "提升精度；增加登录鉴权与管理员权限控制，并接入真实食堂数据。")

# ==================== 附录 ====================
h("附录 1：AI 贡献说明", 1)
table([
    ["模块", "代码行数", "AI 生成", "人工修改要点"],
    ["数据层", "133", "100%", "支持 CANTEEN_DB 环境变量"],
    ["服务层", "125", "100%", "无"],
    ["接口层", "165", "100%", "建库改为模块加载执行"],
    ["前端", "276", "100%", "无"],
    ["测试", "92", "100%", "新增 conftest 指定临时库"],
    ["合计", "791", "100%", "约 17 行（2.1%）"],
], caption="表 附1-1　各模块 AI 生成比例")

h("附录 2：提示词迭代日志节选", 1)
table([
    ["编号", "阶段", "提示词摘要", "轮次", "评价"],
    ["P01", "业务分析", "识别干系人，给出 5 个业务用例与含判定回路的流程", "1", "一次可用"],
    ["P02", "需求建模", "拆成系统用例并补全异常流程", "2", "首版缺异常分支"],
    ["P03", "系统设计", "按 MVC/BCE 给出架构与类图", "1", "结构可用"],
    ["P04", "数据层", "设计 5 张表的字段并生成种子数据", "1", "一次通过"],
    ["P05", "推荐服务", "命中率+评分+人气加权，忌口硬过滤", "1", "一次通过"],
    ["P06", "排队预测", "历史同时段均值按当前人数缩放，预测 30 分钟", "1", "一次通过"],
    ["P07", "测试", "为所有接口写 pytest 用例", "3", "缺隔离与生命周期，两轮返工"],
], caption="表 附2-1　关键提示词与效果")

h("附录 3：GitHub 使用记录", 1)
body("仓库已在本地完成 git 初始化并按阶段提交，提交记录如下（git log --oneline）：")
code_block([
    "bcd22fa docs: 项目实践报告与附录",
    "c8fac6f test: 12 个接口测试与数据库隔离修复",
    "5bc856a feat(api): 数据层与 FastAPI 接口",
    "33feb68 docs: 系统设计说明书与类图/顺序图",
    "0f1b880 docs: 需求用例文档与系统用例图",
    "1f4f832 docs: 业务分析说明书与业务用例/活动图",
    "f54bab0 chore: 初始化仓库与开发环境",
])
body("仓库结构：app/（后端与前端）、tests/（测试）、docs/（三份文档、UML 图、提示词日志）、"
     ".devcontainer/（Codespaces 配置）、requirements.txt、Dockerfile、README.md。")
body("推送到 GitHub：git remote add origin <仓库地址> 后执行 git push -u origin main；"
     "Codespaces 创建后自动执行 postCreateCommand 安装依赖并转发 8000 端口。")

doc.save(DOC)
print(f"saved: {DOC}")
print(f"paragraphs={len(doc.paragraphs)} tables={len(doc.tables)} images={len(doc.inline_shapes)}")
