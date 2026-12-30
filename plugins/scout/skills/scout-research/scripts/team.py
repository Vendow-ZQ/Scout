"""Host-neutral assignment, evidence and budget policy. No network or model calls."""

from __future__ import annotations

import re
from itertools import combinations
from urllib.parse import urlsplit, urlunsplit

# Axes are questions to cover. Branches are independent ways of observing them.
PROFILES = {
    "ai": (
        "业务 产品 Agent LLM Infra",
        [
            (
                "buyers",
                "谁在续费、实际收益与预算怎样变化？",
                "McKinsey、BCG、Bain、Deloitte、PwC、EY、KPMG 企业调查，核实样本与失败案例",
            ),
            (
                "science",
                "哪些能力可复现，基准能否外推到生产？",
                "Stanford HAI、MIT、Harvard、arXiv、Semantic Scholar、Nature、Science、ScienceDirect 原始研究",
            ),
            (
                "labs",
                "哪些模型、价格或工具变化改变了产品边界？",
                "OpenAI、Anthropic、DeepSeek、Qwen、GLM、Kimi、MiniMax、xAI 发布与独立测评，中外配对",
            ),
            (
                "users",
                "开发者实际在采用、抱怨或放弃什么？",
                "GitHub 仓库 releases/issues 与 HN、Reddit、X，给项目、时间窗和分母，不外推市场份额",
            ),
            (
                "capital",
                "资金和算力流向哪里，哪些订单或回报存疑？",
                "财报、IEA、监管文件；Bloomberg、Reuters、CNN、Fox 线索回溯原始披露",
            ),
        ],
    ),
    "competition": (
        "用户 功能 定价 迁移",
        [
            ("product", "哪些任务能做，条件是什么？", "厂商说明、定价与更新日志"),
            (
                "users",
                "用户为何迁移或弃用？",
                "GitHub issues、论坛、商店评价与流失案例",
            ),
            (
                "test",
                "真实成本与兼容性如何？",
                "独立实测、公开基准、样例仓库与迁移记录",
            ),
            ("buyers", "谁支付替换成本？", "采购案例、合同报价与现有方案"),
        ],
    ),
    "science": (
        "方法 结果 局限",
        [
            ("papers", "主要因果机制和效应量？", "学术索引、原始论文、系统综述"),
            ("data", "样本及测量能否复现？", "数据集、协议、代码、勘误"),
            ("field", "现实应用是否相符？", "独立复现、行业标准与现场实测"),
        ],
    ),
    "market": (
        "需求 供给 经济性 风险",
        [
            ("buyers", "客户为什么付费或流失？", "采购样本、行业调查、用户社区"),
            ("supply", "供给变化及瓶颈？", "厂商披露、产品目录与供应链数据"),
            ("capital", "谁获得利润，资金流向哪里？", "财报、统计局、交易与独立媒体"),
            ("science", "有哪些技术或政策约束？", "论文、标准、监管原文"),
        ],
    ),
}
CHECK = (
    "challenge",
    "找到最可能推翻已有判断的独立证据，检查时间、分母、资金方向和预测是否已实现。",
    "原始反例、失败样本和替代解释",
)


def plan(
    question: str, budget: int = 48, parallel: int = 3, profile: str = "auto"
) -> dict:
    q = question.strip()
    if not q or not 2 <= budget <= 300 or not 1 <= parallel <= 8:
        raise ValueError("Provide a question, 2–300 web calls and 1–8 slots")
    if profile == "auto":
        rules = [
            ("competition", r"竞品|对比|选型|compare|versus|\bvs\b"),
            ("science", r"文献综述|系统综述|复现|实验研究|literature review"),
            ("ai", r"人工智能|大模型|智能体|(?<![a-z])(ai|llms?|agents?)(?![a-z])"),
        ]
        profile = next(
            (k for k, pattern in rules if re.search(pattern, q, re.I)), "market"
        )
    if profile not in PROFILES:
        raise ValueError("Unknown profile")
    axes, pool = PROFILES[profile]
    reserve = max(1, budget // 5)
    count = min(len(pool), max(1, (budget - reserve) // 3))
    workers = min(parallel, count)
    unit, extra = divmod(budget - reserve, count)
    tasks = []
    for i, (name, ask, sources) in enumerate([*pool[:count], CHECK]):
        tasks.append(
            dict(
                id=name,
                question=ask,
                sources=sources,
                wave=i // workers if i < count else (count + workers - 1) // workers,
                limit=reserve if i == count else unit + int(i < extra),
            )
        )
    return dict(
        question=q,
        profile=profile,
        axes=axes.split(),
        budget=budget,
        parallel=workers,
        tasks=tasks,
        deferred=[t[0] for t in pool[count:]],
    )


def canonical(url):
    try:
        p = urlsplit(url.strip())
        if p.scheme in ("http", "https") and p.hostname and not p.username:
            return urlunsplit(
                (p.scheme, p.netloc.lower(), p.path.rstrip("/"), p.query, "")
            )
    except ValueError:
        pass
    return ""


def review(schedule, records, spent=0):
    """Check structural coverage. A piece of evidence can support several axes."""
    if spent < 0:
        raise ValueError("negative spending")
    axes = schedule["axes"]
    ids = [t["id"] for t in schedule["tasks"]]
    matrix = {k: dict.fromkeys(axes, 0) for k in ids}
    seen = set()
    evidence = []
    invalid = []
    for i, row in enumerate(records):
        fields = (
            "branch",
            "axis",
            "claim",
            "url",
            "locator",
            "period",
            "origin",
            "stance",
        )
        if not all(isinstance(row.get(k), str) and row[k].strip() for k in fields):
            invalid.append(i)
            continue
        branch, axis, claim, url, locator, period, origin, stance = (
            row[k].strip() for k in fields
        )
        url = canonical(url)
        if (
            not url
            or axis not in axes
            or branch not in ids
            or stance not in ("support", "counter")
        ):
            invalid.append(i)
            continue
        key = (axis, claim, url, stance)
        if key in seen:
            continue
        seen.add(key)
        matrix[branch][axis] += 1
        evidence.append(
            dict(
                zip(
                    fields,
                    [
                        branch,
                        axis,
                        claim,
                        url,
                        locator,
                        period,
                        origin.casefold(),
                        stance,
                    ],
                )
            )
        )
    gaps = []
    for axis in axes:
        items = [x for x in evidence if x["axis"] == axis]
        support = [x for x in items if x["stance"] == "support"]
        if not any(
            all(a[k] != b[k] for k in ("origin", "branch", "url"))
            for a, b in combinations(support, 2)
        ):
            gaps.append(axis + " 缺跨分支独立支持")
        if not any(x["stance"] == "counter" for x in items):
            gaps.append(axis + " 缺反证")
    missing = [k for k, v in matrix.items() if not sum(v.values())]
    left = schedule["budget"] - spent
    return dict(
        matrix=matrix,
        evidence=evidence,
        rejected=invalid,
        missing=missing,
        gaps=gaps,
        remaining=max(0, left),
        overrun=max(0, -left),
        next="stop"
        if left <= 0 or not (gaps or missing)
        else "check gaps within budget",
    )
