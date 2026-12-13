#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2027 江西省考 · 行测政治理论模块 备考推送

用法：python push.py daily | weekly
环境变量：SCT_KEY / MOONSHOT_API_KEY / KIMI_MODEL / EXAM_DATE
"""

import datetime
import json
import os
import re
import sys
import urllib.parse
import urllib.request

TZ8 = datetime.timezone(datetime.timedelta(hours=8))
COURSE_END = datetime.date(2027, 3, 20)
EXAM_DATE = datetime.date.fromisoformat(os.environ.get("EXAM_DATE") or "2027-03-27")
MODEL = os.environ.get("KIMI_MODEL") or "kimi-k3"
WD = "一二三四五六日"

THEMES = {
    0: ("马原 / 党史原理 + 江西案例配对",
        "从马克思主义哲学（唯物论、辩证法、认识论、唯物史观）和党史中选原理，"
        "每一条原理都要配一个江西本地的实践案例作为落地印证"
        "（红色资源、脱贫攻坚、乡村振兴、生态文明、基层治理、制造业产业链等江西做法）。"),
    1: ("新法 / 党内法规",
        "围绕公考政治理论常考的法律与党内法规，重点是与国家治理、党的建设相关的条款要义，"
        "不做法条背诵、不考具体罚则。"),
    2: ("全国大政",
        "围绕中央重大会议、重要文件、重大论断，讲清新提法、新表述、新的目标顺序。"),
    3: ("江西本土时政",
        "围绕江西省重要会议、省政府工作报告、重大战略部署"
        "（营商环境、内陆开放型经济、乡村振兴、生态产品价值实现、制造业重点产业链等）。"),
    4: ("红色精神辨析（井冈山 / 苏区 / 长征）",
        "把井冈山精神、苏区精神、长征精神放在一起做辨析：各自的科学内涵、核心表述、"
        "精神谱系的共同点与差异，专门针对「选项张冠李戴」设计。"),
    5: ("原理配对",
        "做原理与现实的配对训练，重点是原理与案例、原理与名言、原理与方法论的对应关系。"),
    6: ("周小结 + 5 道综合复盘题",
        "把本周六个主题各提炼关键内容形成周小结，再出 5 道综合复盘单选覆盖全周。"),
}
THEME_SHORT = {0: "原理+江西案例", 1: "新法·党内法规", 2: "全国大政", 3: "江西时政",
               4: "红色精神辨析", 5: "原理配对", 6: "周小结"}

SYSTEM = (
    "你是江西省公务员考试行测政治理论模块的资深教研员，深谙江西省考命题风格："
    "重原理、重辨析、重本土案例，干扰项惯用张冠李戴、偷换主体、扩大范围、混淆时间、因果倒置。"
    "你的产出会直接推送到考生微信，必须严格按指定格式输出：不要寒暄、不要解释、不要免责声明、不要代码块包裹。"
)

COMMON_RULES = """【硬规则，逐条遵守】
1. 时间边界：涉及时政、会议政策、新法新规的，只取 2026 年 3 月至 2027 年 3 月之间已公开的内容；马原原理、党史、红色精神不受时间限制。
2. 来源限定：只使用江西省政府网(www.jiangxi.gov.cn)、江西发布、江西日报、人民网、新华网已公开的信息。凡无法确认出自上述来源的具体会议名称、文件名称、日期、数字、讲话原文，一律不写；宁可换成概括表述，也绝不编造。不确定就写"（请以官方通稿为准）"。
3. 不堆砌原文：每条都要落到"关键词 → 考点 → 坑点"，坑点必须具体说明干扰项怎么设（张冠李戴 / 偷换主体 / 扩大范围 / 混淆时间 / 因果倒置）。
4. 语言克制：不用"重磅""必考""押题"一类词，不做考试结果承诺。"""


def ask(prompt):
    key = os.environ["MOONSHOT_API_KEY"].strip()
    payload = json.dumps({
        "model": MODEL,
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request(
        "https://api.moonshot.cn/v1/chat/completions", data=payload, method="POST",
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        data = json.loads(r.read().decode())
    text = data["choices"][0]["message"]["content"].strip()
    return re.sub(r"^```[a-zA-Z]*\s*|\s*```$", "", text).strip()


def push(title, desp):
    key = os.environ["SCT_KEY"].strip()
    m = re.match(r"sctp(\d+)", key)
    url = (f"https://{m.group(1)}.push.ft07.com/send/{key}.send" if m
           else f"https://sctapi.ftqq.com/{key}.send")
    body = urllib.parse.urlencode({"title": title[:32], "desp": desp}).encode()
    req = urllib.request.Request(url, data=body, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.loads(r.read().decode())
    if res.get("code") != 0:
        raise SystemExit(f"推送失败: {res}")
    print("已推送:", title)


def daily_prompt(today):
    wd = today.weekday()
    theme, rule = THEMES[wd]
    days = (EXAM_DATE - today).days
    date_str = f"{today.month}月{today.day}日（周{WD[wd]}）"

    if wd == 6:
        body = f"""今天是 {date_str}，距 2027 年 3 月江西省考笔试约 {days} 天。
今天周日，主题是「周小结 + 5 道综合复盘题」，本周六个主题依次是：
周一 马原/党史原理+江西案例配对；周二 新法/党内法规；周三 全国大政；
周四 江西本土时政；周五 红色精神辨析（井冈山/苏区/长征）；周六 原理配对。

{COMMON_RULES}

【输出格式】严格照此模板，6 条小结 + 5 道单选：

距笔试 {days} 天 · 本周复盘

**一、马原 / 党史原理 × 江西案例**
考点：……
坑点：……

（二到六同上，每条 1 条，不超过 80 字）

**综合复盘（5 题）**

1. 题干……
A. ……　B. ……　C. ……　D. ……
**答案：X**　解析：一句话点明错项错在哪

（共 5 题，覆盖本周六个主题）"""
    else:
        q_type = ["全国时政", "江西本土", "理论原理"][today.toordinal() % 3]
        body = f"""今天是 {date_str}，距 2027 年 3 月江西省考笔试约 {days} 天。

【今日主题】{theme}
{rule}

{COMMON_RULES}

【体量】正文 4 到 6 条，每条不超过 90 字。

【输出格式】严格照此模板，不要任何前言或结语：

距笔试 {days} 天 · 今日主题：{theme}

**1｜关键词**
考点：……
坑点：……

（共 4-6 条，序号连续）

**今日单选（{q_type}）**
题干……

A. ……
B. ……
C. ……
D. ……

**答案：X**
解析：逐项说明干扰项错在哪"""

    return body, f"政治理论·每日 {today.month}/{today.day}｜{THEME_SHORT[wd]}"


def weekly_prompt(today):
    monday = today - datetime.timedelta(days=6)  # 周日跑，汇总前一周一到周六
    fmt = lambda d: f"{d.month}/{d.day}"
    return f"""今天是 {fmt(today)}（周日），请把 {fmt(monday)} 至 {fmt(today - datetime.timedelta(days=1))} 这一周六个主题的核心素材，整理成一份可保存、可打印的「周素材包」。

本周主题：周一 马原/党史原理+江西案例配对｜周二 新法/党内法规｜周三 全国大政｜周四 江西本土时政｜周五 红色精神辨析（井冈山/苏区/长征）｜周六 原理配对

{COMMON_RULES}

【输出格式】严格照此模板：

本周素材包 · {fmt(monday)}–{fmt(today - datetime.timedelta(days=1))}

**一、马原 / 党史原理 × 江西案例**
- 关键词｜考点｜坑点

（每个主题 3 条，共六节）

**七、易混点对照表**
| 易混项 | A 的表述 | B 的表述 |
|---|---|---|
（至少 3 行，覆盖红色精神、党的纪律、重要会议提法等高频混淆点）

**八、下周预告**
一句话"""


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "daily"
    today = datetime.datetime.now(TZ8).date()

    for k in ("SCT_KEY", "MOONSHOT_API_KEY"):
        if not os.environ.get(k):
            raise SystemExit(f"缺少环境变量 {k}，请检查仓库 Secrets 配置")

    if today > COURSE_END:
        if today <= COURSE_END + datetime.timedelta(days=7):
            push("政治理论·结课通知", f"""## 结课通知

2027 年江西省考行测政治理论模块的每日积累，已于 {COURSE_END} 满期结课，之后不再自动推送。

**考前最后阶段**
- 把错题本过一遍，只看错因标签
- 重读最后一份周素材包的易混点对照表
- 每天 15 分钟保温，不刷新题

祝顺利。""")
        print("已结课，静默退出")
        return

    if mode == "weekly":
        text = ask(weekly_prompt(today))
        push(f"政治理论·周素材 {today.month}/{today.day}", text)
    else:
        prompt, title = daily_prompt(today)
        push(title, ask(prompt))


if __name__ == "__main__":
    main()
