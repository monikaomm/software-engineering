#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
重建高三选科测试数据。

清空：score_warning -> score -> student -> class -> subject
重建：10 门科目 / 34 个班级 / 1310+ 名学生 / 每生 6 科成绩（= 选科结果）

选科规则（新高考 3+1+2，再选科目可以扩充）：
    语文、数学、外语            必选，满分 150
    物理 / 历史                 2 选 1，满分 100
    化学、生物、政治、地理、技术    n 选 2，满分 100

班级体系
--------
    高三华武班（h1） 物化生        顶尖   20-30 人
    高三华文班（h2） 历政地        顶尖   20-30 人
    1-5   物化生实验班            实验   50 人左右
    6-12  物化生普通班            普通   50 人左右
    13    历政地实验班            实验   50 人
    14-15 物化技创新班            创新   20-30 人
    16-32 普通班，覆盖其余选科     普通   热门 45-48、冷门 24-26

成绩
----
    按班级层级给不同的水平：h1/h2 > 实验/创新 > 普通。
    同一个班内的梯度较大（标准差给得比较宽）。
    语文最高分控制在 135 左右、数学 145-150、外语 145 左右。
    所有分数只取整数或 .5（录入时用户仍可输入任意小数）。

关于「选科」如何落库
--------------------
本库没有选科表，且 score.score 是 NOT NULL + UNIQUE(student_id, subject_id)。
所以某个学生的选科结果只能由"他在 score 表里有哪些科目行"来表达，
成绩值本身无法省略 —— 因此本脚本会同时写入一份可信的分数。

用法：
    python scripts/seed_gaosan.py --dry-run     # 只打印方案，不碰数据库
    python scripts/seed_gaosan.py --yes         # 备份 + 清空 + 重建
"""

import argparse
import json
import os
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent / "backend"
os.chdir(BACKEND)
sys.path.insert(0, str(BACKEND))

try:
    # 跟随控制台编码（中文 Windows 是 GBK），别强行改 UTF-8
    sys.stdout.reconfigure(errors="replace")
except Exception:
    pass

from sqlalchemy import insert, text  # noqa: E402

from database import SessionLocal, engine  # noqa: E402
from models.class_model import Class  # noqa: E402
from models.score_model import Score  # noqa: E402
from models.score_warning_model import ScoreWarning  # noqa: E402
from models.student_model import Student  # noqa: E402
from models.subject_model import Subject  # noqa: E402


# ============================================================
# 1. 科目
# ============================================================

COMPULSORY = ["语文", "数学", "外语"]              # 必选，满分 150
FIRST_CHOICE = ["物理", "历史"]                    # 2 选 1
SECOND_POOL = ["化学", "生物", "政治", "地理", "技术"]   # n 选 2（技术＝新增课程）

SUBJECTS = COMPULSORY + FIRST_CHOICE + SECOND_POOL     # 共 10 门

FULL_SCORES = {
    "语文": 150,
    "数学": 150,
    "外语": 150,
}
DEFAULT_FULL_SCORE = 100          # 其余 n 科满分 100

GRADE = "高三"


def full_score_of(name):
    return FULL_SCORES.get(name, DEFAULT_FULL_SCORE)


def class_no_of(class_name):
    """班级在学号里的序号。

    华武 / 华文班（名字里带 h1、h2）用 90 + 序号：h1 → 91、h2 → 92，
    这样不会和「高三1班」「高三2班」撞号；
    其余班级取班名里的数字，例如「高三13班」→ 13。
    """
    matched = re.search(r"h(\d+)", class_name)

    if matched:
        return 90 + int(matched.group(1))

    matched = re.search(r"(\d+)", class_name)

    if not matched:
        raise ValueError(f"无法从班级名解析序号: {class_name}")

    return int(matched.group(1))


# ============================================================
# 2. 班级方案
#    (班名, 选科组合三门, 人数, 层级)
#    层级用于配分：顶尖 > 实验/创新 > 普通
# ============================================================

CLASS_PLAN = [
    # 顶尖小班
    ("高三华武班（h1）", ("物理", "化学", "生物"), 25, "顶尖"),   # 华武班
    ("高三华文班（h2）", ("历史", "政治", "地理"), 25, "顶尖"),   # 华文班

    # 物化生实验班 1-5
    ("高三1班", ("物理", "化学", "生物"), 50, "实验"),
    ("高三2班", ("物理", "化学", "生物"), 50, "实验"),
    ("高三3班", ("物理", "化学", "生物"), 49, "实验"),
    ("高三4班", ("物理", "化学", "生物"), 50, "实验"),
    ("高三5班", ("物理", "化学", "生物"), 48, "实验"),

    # 物化生普通班 6-12
    ("高三6班", ("物理", "化学", "生物"), 50, "普通"),
    ("高三7班", ("物理", "化学", "生物"), 50, "普通"),
    ("高三8班", ("物理", "化学", "生物"), 49, "普通"),
    ("高三9班", ("物理", "化学", "生物"), 50, "普通"),
    ("高三10班", ("物理", "化学", "生物"), 48, "普通"),
    ("高三11班", ("物理", "化学", "生物"), 50, "普通"),
    ("高三12班", ("物理", "化学", "生物"), 47, "普通"),

    # 历政地实验班
    ("高三13班", ("历史", "政治", "地理"), 50, "实验"),

    # 物化技创新班（选了新增课程「技术」）
    ("高三14班", ("物理", "化学", "技术"), 26, "创新"),
    ("高三15班", ("物理", "化学", "技术"), 24, "创新"),

    # 以下为普通班，覆盖其余选科组合（热门 45-48，冷门 24-26）
    ("高三16班", ("物理", "化学", "政治"), 48, "普通"),
    ("高三17班", ("物理", "化学", "地理"), 48, "普通"),
    ("高三18班", ("物理", "生物", "地理"), 47, "普通"),
    ("高三19班", ("物理", "生物", "政治"), 45, "普通"),
    ("高三20班", ("物理", "生物", "技术"), 26, "普通"),
    ("高三21班", ("物理", "政治", "地理"), 25, "普通"),
    ("高三22班", ("物理", "政治", "技术"), 24, "普通"),
    ("高三23班", ("物理", "地理", "技术"), 25, "普通"),

    ("高三24班", ("历史", "政治", "生物"), 48, "普通"),
    ("高三25班", ("历史", "地理", "生物"), 45, "普通"),
    ("高三26班", ("历史", "化学", "生物"), 42, "普通"),
    ("高三27班", ("历史", "化学", "政治"), 36, "普通"),
    ("高三28班", ("历史", "化学", "地理"), 32, "普通"),
    ("高三29班", ("历史", "政治", "技术"), 26, "普通"),
    ("高三30班", ("历史", "地理", "技术"), 25, "普通"),
    ("高三31班", ("历史", "生物", "技术"), 24, "普通"),
    ("高三32班", ("历史", "化学", "技术"), 25, "普通"),
]


# ============================================================
# 3. 配分
# ============================================================

# 主三科：按层级直接给绝对分（满分 150）
MAIN_SCORE = {
    # 层级:     语文(均值, 标准差), 数学, 外语
    "顶尖": ((121, 5.5), (130, 8), (128, 7.5)),
    "实验": ((113, 7), (118, 10), (119, 9)),
    "创新": ((110, 7), (115, 10), (117, 9)),
    "普通": ((103, 8), (101, 12), (110, 10)),
}

# 历史方向的顶尖班（华文班）数学弱一些，语文稳一些
MAIN_SCORE_OVERRIDE = {
    "高三华文班（h2）": ((118, 5.5), (112, 9), (126, 7.5)),
    # 历政地实验班同理
    "高三13班": ((111, 7), (106, 10), (117, 9)),
}

# 副科基准均值（满分 100，按普通班水平给）
MINOR_BASE = {
    "物理": 60,
    "化学": 62,
    "生物": 64,
    "历史": 66,
    "政治": 66,
    "地理": 63,
    "技术": 66,
}

# 各层级副科的加分与标准差（梯度给宽一点）
MINOR_ADJUST = {
    "顶尖": (12, 7),
    "实验": (6, 9),
    "创新": (6, 9),
    "普通": (0, 11),
}

# 同一个学生的整体水平偏移（让同一人各科成绩相关）
ABILITY_SD = {
    "顶尖": 3,
    "实验": 4,
    "创新": 4,
    "普通": 5,
}

# 各科最高分封顶：语文 135 左右、数学 145-150、外语 145 左右
SCORE_CAP = {
    "语文": 136,
    "数学": 150,
    "外语": 146,
}
DEFAULT_CAP = 100
SCORE_FLOOR_RATIO = 0.20


def cap_of(name):
    return SCORE_CAP.get(name, DEFAULT_CAP)


def round_half(value):
    """只保留整数或 .5"""
    return round(value * 2) / 2


# ============================================================
# 4. 姓名生成
# ============================================================

SURNAMES = [
    "王", "李", "张", "刘", "陈", "杨", "黄", "赵", "吴", "周",
    "徐", "孙", "马", "朱", "胡", "郭", "何", "高", "林", "罗",
    "郑", "梁", "谢", "宋", "唐", "许", "韩", "冯", "邓", "曹",
    "彭", "曾", "肖", "田", "董", "袁", "潘", "于", "蒋", "蔡",
    "余", "杜", "叶", "程", "苏", "魏", "吕", "丁", "任", "沈",
    "姚", "卢", "姜", "崔", "钟", "谭", "陆", "汪", "范", "金",
    "石", "廖", "贾", "夏", "韦", "付", "方", "白", "邹", "孟",
    "熊", "秦", "邱", "江", "尹", "薛", "闫", "段", "雷", "侯",
    "龙", "史", "陶", "黎", "贺", "顾", "毛", "郝", "龚", "邵",
    "万", "钱", "严", "覃", "武", "戴", "莫", "孔", "向", "汤",
    "文", "常", "温", "康", "施", "洪", "翟", "殷", "颜", "庄",
    "章", "鲁", "倪", "牛", "俞", "包", "宁", "祝", "甘", "樊",
]

COMPOUND_SURNAMES = ["欧阳", "司马", "上官", "诸葛", "司徒"]

GIVEN_MALE_2 = [
    "建国", "建军", "建华", "建平", "志强", "志明", "志刚", "志伟", "志远", "志鹏",
    "国强", "国华", "国平", "国庆", "俊杰", "俊峰", "俊豪", "俊熙", "浩然", "浩宇",
    "浩明", "宇航", "宇轩", "宇辰", "泽宇", "泽楷", "子轩", "子涵", "子豪", "明轩",
    "明杰", "明辉", "明宇", "文博", "文轩", "文杰", "文强", "嘉豪", "嘉伟", "嘉俊",
    "家豪", "家骏", "晨曦", "晨阳", "昊天", "昊然", "天宇", "天佑", "一鸣", "一凡",
    "思远", "睿泽", "睿轩", "梓豪", "梓轩", "梓睿", "少华", "少杰", "立新", "立国",
    "永强", "永刚", "永杰", "海涛", "海鹏", "海龙", "江涛", "春杰", "晓东", "晓峰",
    "晓明", "晓宇", "振华", "振宇", "振国", "兴华", "耀文", "泽涛", "智勇", "智明",
    "鑫磊", "鑫宇", "锦程", "锦涛", "逸凡", "逸飞", "博文", "博宇", "书豪", "子墨",
]

GIVEN_FEMALE_2 = [
    "秀英", "秀兰", "秀珍", "秀梅", "秀华", "桂英", "桂兰", "桂芳", "玉兰", "玉梅",
    "玉华", "玉珍", "玉芳", "玉娟", "丽娟", "丽华", "丽娜", "丽萍", "丽君", "丽芳",
    "丽霞", "丽敏", "美玲", "美华", "美芳", "美娟", "雅静", "雅琴", "雅雯", "雅婷",
    "雅琪", "雅涵", "雅琳", "雅茹", "静怡", "静雯", "静雅", "静茹", "静文", "梦洁",
    "梦琪", "梦瑶", "梦琳", "梦莹", "雨欣", "雨涵", "雨薇", "雨嘉", "雨萌", "雨萱",
    "诗涵", "诗雨", "诗琪", "诗雅", "诗雯", "思琪", "思雨", "思涵", "思颖", "思佳",
    "佳怡", "佳琪", "佳颖", "佳慧", "佳敏", "佳丽", "晓燕", "晓玲", "晓霞", "晓丽",
    "晓敏", "晓萍", "晓芳", "晓梅", "晓静", "晓雯", "春燕", "春梅", "春兰", "春霞",
    "冬梅", "雪梅", "雪莲", "雪莹", "雪琴", "雪婷", "海燕", "海霞", "月华", "月琴",
    "玉琴", "慧敏", "慧娟", "慧琳", "慧珍", "慧茹", "惠敏", "惠娟", "怡婷", "怡君",
    "可欣", "欣然", "欣怡", "欣妍", "欣悦", "舒婷", "舒雅", "淑芬", "淑华", "淑珍",
    "淑英", "婉婷", "婉清", "若彤", "若涵", "若曦", "语彤", "语嫣", "语桐", "语汐",
    "紫涵", "紫萱", "紫彤", "紫悦", "嘉怡", "嘉欣", "嘉琪", "依婷", "依琳", "依诺",
    "心怡", "心雨", "露莹", "婉如",
]

GIVEN_MALE_1 = list("伟强磊军洋勇杰涛明超鹏华建波辉刚健峰亮斌宇浩凯鑫龙飞俊帅昊宸轩睿泽航然博文武志国家安宁平成立德福永春海江松柏楠阳晨旭哲谦誉骏烨煜坤尧桓楷栋梁彬枫毅岩川洲淼")
GIVEN_FEMALE_1 = list("芳娜敏静丽娟艳燕霞秀英玉萍红玲芬梅兰菊荷莉薇蓉莲媛婷婉姝妍娅妮姗嫣娇怡悦欣涵沁溪汐滢潇湘雪冰清洁淑惠慧娴嘉佳倩依素雅韵蕾蕊菁芸茜茵茹芷萱茗若竹筠筱笛瑶琳瑛琦珊玥璐瑾璇秋冬月星云露霜霖雯霏彤彩纯真善美")


def make_name(rng, gender):
    """生成一个像真人的中文姓名（允许重名）"""
    if rng.random() < 0.012:
        surname = rng.choice(COMPOUND_SURNAMES)
    else:
        surname = rng.choice(SURNAMES)

    pool2 = GIVEN_MALE_2 if gender == "男" else GIVEN_FEMALE_2
    pool1 = GIVEN_MALE_1 if gender == "男" else GIVEN_FEMALE_1

    if rng.random() < 0.72:
        given = rng.choice(pool2)
    else:
        given = rng.choice(pool1)

    return surname + given


# ============================================================
# 5. 方案展开
# ============================================================

def print_plan():
    total = sum(size for _, _, size, _ in CLASS_PLAN)
    print("=" * 84)
    print("班级方案")
    print("=" * 84)
    print(f"{'班级':<10}{'选科组合':<30}{'层级':<8}{'人数':>6}")
    print("-" * 84)
    for name, combo, size, tier in CLASS_PLAN:
        print(f"{name:<10}{'+'.join(combo):<30}{tier:<8}{size:>6}")
    print("-" * 84)
    print(f"{'合计':<10}{len(CLASS_PLAN)} 个班{'':<19}{total:>6}")
    print()

    by_tier = defaultdict(int)
    for _, _, size, tier in CLASS_PLAN:
        by_tier[tier] += size
    print("按层级汇总: " + "  ".join(f"{k}={v} 人" for k, v in by_tier.items()))

    combos = {combo for _, combo, _, _ in CLASS_PLAN}
    print(f"覆盖组合数: {len(combos)}")
    for combo in sorted(combos):
        n = sum(s for _, c, s, _ in CLASS_PLAN if c == combo)
        print(f"  {'+'.join(combo):<30}{n:>6} 人")

    first = Counter()
    for _, combo, size, _ in CLASS_PLAN:
        first[combo[0]] += size
    print("首选科目: " + "  ".join(f"{k}={v} 人" for k, v in first.items()))
    return total


# ============================================================
# 6. 备份
# ============================================================

def backup(session, backup_dir: Path):
    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    data = {}
    for name, model in [
        ("class", Class), ("subject", Subject), ("student", Student),
        ("score", Score), ("score_warning", ScoreWarning),
    ]:
        rows = session.execute(text(f"SELECT * FROM `{name}`")).mappings().all()
        data[name] = [
            {k: (str(v) if v is not None else None) for k, v in dict(r).items()}
            for r in rows
        ]
    out = backup_dir / f"before_seed_{stamp}.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已备份原数据 -> {out}")
    print("  行数: " + ", ".join(f"{k}={len(v)}" for k, v in data.items()))
    return out


# ============================================================
# 7. 主流程
# ============================================================

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--yes", action="store_true", help="确认执行删除与写入")
    ap.add_argument("--dry-run", action="store_true", help="只打印方案")
    ap.add_argument("--seed", type=int, default=20260918)
    ap.add_argument("--backup-dir", default=str(Path(__file__).resolve().parent.parent / "backup"))
    args = ap.parse_args()

    rng = random.Random(args.seed)

    print(f"数据库: {engine.url.render_as_string(hide_password=True)}")
    print(f"随机种子: {args.seed}")
    print()
    total = print_plan()

    if args.dry_run:
        print("\n[dry-run] 未改动数据库。")
        return 0
    if not args.yes:
        print("\n这是破坏性操作（会删除全部学生/班级/科目/成绩/预警）。确认请加 --yes")
        return 1

    session = SessionLocal()
    try:
        print()
        backup(session, Path(args.backup_dir))

        print("\n清空旧数据（TRUNCATE，id 将从 1 重新开始）…")
        old_counts = {
            m.__tablename__: session.query(m).count()
            for m in (ScoreWarning, Score, Student, Class, Subject)
        }
        session.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        for model in (ScoreWarning, Score, Student, Class, Subject):
            t = model.__tablename__
            session.execute(text(f"TRUNCATE TABLE `{t}`"))
            print(f"  清空 {t:<16} 原 {old_counts[t]} 行")
        session.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        session.commit()

        # ---------- 科目 ----------
        subjects = {}
        for name in SUBJECTS:
            s = Subject(subject_name=name, full_score=full_score_of(name))
            session.add(s)
            subjects[name] = s
        session.flush()
        print(
            f"\n新增科目 {len(subjects)} 门: "
            + "、".join(f"{n}({full_score_of(n)})" for n in SUBJECTS)
        )

        # ---------- 班级 ----------
        classes = []
        for name, combo, size, tier in CLASS_PLAN:
            c = Class(
                class_name=name,
                grade=GRADE,
                teacher=make_name(rng, rng.choice(["男", "女"])),
            )
            session.add(c)
            classes.append((c, combo, size, tier))
        session.flush()
        print(f"新增班级 {len(classes)} 个: " + "、".join(n for n, _, _, _ in CLASS_PLAN[:4]) + " …")

        # ---------- 学生 ----------
        students = []          # (student, combo, tier, class_name)
        used_phones = set()
        for class_obj, combo, size, tier in classes:
            # 学号按班级序号编排：华武/华文用 91/92，其余用班号
            label = class_obj.class_name
            class_no = class_no_of(label)

            for seq in range(1, size + 1):
                gender = "男" if rng.random() < 0.52 else "女"
                while True:
                    phone = "1" + rng.choice("35789") + "".join(
                        rng.choice("0123456789") for _ in range(9)
                    )
                    if phone not in used_phones:
                        used_phones.add(phone)
                        break
                st = Student(
                    student_no=f"2026{class_no:02d}{seq:02d}",
                    name=make_name(rng, gender),
                    gender=gender,
                    class_id=class_obj.id,
                    phone=phone,
                )
                session.add(st)
                students.append((st, combo, tier, label))
        session.flush()
        print(f"新增学生 {len(students)} 名（学号 {students[0][0].student_no} ~ {students[-1][0].student_no}）")

        # ---------- 成绩 ----------
        now = datetime.now()
        subject_ids = {name: s.id for name, s in subjects.items()}
        rows = []
        for st, combo, tier, label in students:
            ability = rng.gauss(0, ABILITY_SD[tier])
            main_profile = MAIN_SCORE_OVERRIDE.get(label, MAIN_SCORE[tier])
            minor_shift, minor_sd = MINOR_ADJUST[tier]

            values = {}

            # 主三科
            for index, name in enumerate(COMPULSORY):
                mean, sd = main_profile[index]
                values[name] = ability + rng.gauss(mean, sd)

            # 首选 + 再选两门
            for name in combo:
                values[name] = ability + rng.gauss(
                    MINOR_BASE[name] + minor_shift,
                    minor_sd
                )

            for name, value in values.items():
                full = full_score_of(name)
                value = max(full * SCORE_FLOOR_RATIO, min(cap_of(name), value))
                rows.append({
                    "student_id": st.id,
                    "subject_id": subject_ids[name],
                    "score": round_half(value),
                    "created_at": now,
                    "updated_at": now,
                })

        for i in range(0, len(rows), 1000):
            session.execute(insert(Score.__table__), rows[i:i + 1000])
        print(f"新增成绩 {len(rows)} 条（每生 {len(rows) // len(students)} 科）")

        session.commit()
        print("\n已提交。")

    except Exception:
        session.rollback()
        print("\n!! 出错，已回滚")
        raise
    finally:
        session.close()

    with engine.begin() as conn:
        for t in ("subject", "class", "student", "score"):
            lo, hi = conn.execute(text(f"SELECT MIN(id), MAX(id) FROM `{t}`")).one()
            print(f"  {t:<10} id {lo} ~ {hi}")

    verify(len(classes), len(students))
    return 0


# ============================================================
# 8. 校验
# ============================================================

def verify(class_count, student_count):
    print("\n" + "=" * 84)
    print("校验")
    print("=" * 84)
    session = SessionLocal()
    try:
        counts = {
            m.__tablename__: session.query(m).count()
            for m in (Subject, Class, Student, Score, ScoreWarning)
        }
        print("行数: " + ", ".join(f"{k}={v}" for k, v in counts.items()))
        assert counts["subject"] == len(SUBJECTS), counts
        assert counts["class"] == class_count, counts
        assert counts["student"] == student_count, counts
        assert counts["score"] == student_count * 6, counts
        assert counts["score_warning"] == 0, counts

        print("\n科目满分: " + "、".join(
            f"{n}={full_score_of(n)}" for n in SUBJECTS
        ))

        # 分数格式：只能是整数或 .5，且不超满分、不低于 0
        bad_format = session.execute(text("""
            SELECT COUNT(*) FROM score WHERE ROUND(score * 2) <> score * 2
        """)).scalar()
        over = session.execute(text("""
            SELECT COUNT(*) FROM score sc JOIN subject b ON b.id = sc.subject_id
            WHERE sc.score > b.full_score OR sc.score < 0
        """)).scalar()
        print(f"分数格式异常(非 .0/.5)={bad_format}  越界={over}")
        assert bad_format == 0 and over == 0

        # 各科 min/max/avg
        print("\n各科成绩：")
        print(f"  {'科目':<8}{'条数':>6}{'最低':>8}{'最高':>8}{'平均':>9}")
        stats = {}
        for name, n, lo, hi, avg in session.execute(text("""
            SELECT b.subject_name, COUNT(*), MIN(sc.score), MAX(sc.score), ROUND(AVG(sc.score),2)
            FROM score sc JOIN subject b ON b.id = sc.subject_id
            GROUP BY b.id ORDER BY b.id
        """)).all():
            stats[name] = (float(lo), float(hi), float(avg))
            print(f"  {name:<8}{n:>6}{str(lo):>8}{str(hi):>8}{str(avg):>9}")

        # 最高分约束：语文 135 左右、数学 145-150、外语 145 左右
        print("\n最高分检查（语文≈135 / 数学 145-150 / 外语≈145）:")
        lo, hi, _ = stats["语文"]
        print(f"  语文最高 {hi:g}  {'OK' if 128 <= hi <= 140 else '!! 偏离'}")
        assert 128 <= hi <= 140, hi
        lo, hi, _ = stats["数学"]
        print(f"  数学最高 {hi:g}  {'OK' if 143 <= hi <= 150 else '!! 偏离'}")
        assert 143 <= hi <= 150, hi
        lo, hi, _ = stats["外语"]
        print(f"  外语最高 {hi:g}  {'OK' if 138 <= hi <= 148 else '!! 偏离'}")
        assert 138 <= hi <= 148, hi

        # 选科结构
        per_student = defaultdict(list)
        for sid, sname in session.execute(text("""
            SELECT st.id, b.subject_name
            FROM student st JOIN score sc ON sc.student_id = st.id
            JOIN subject b ON b.id = sc.subject_id
        """)).all():
            per_student[sid].append(sname)

        bad = Counter()
        for names in per_student.values():
            ns = set(names)
            if len(names) != 6:
                bad["科目数≠6"] += 1
            elif not set(COMPULSORY) <= ns:
                bad["缺语数外"] += 1
            elif len(ns & set(FIRST_CHOICE)) != 1:
                bad["首选≠1"] += 1
            elif len(ns & set(SECOND_POOL)) != 2:
                bad["再选≠2"] += 1
        print(f"\n选科结构异常: {sum(bad.values())} {dict(bad) if bad else ''}")
        assert sum(bad.values()) == 0

        # 班级层级均分（验证 h1/h2 > 实验/创新 > 普通）
        print("\n各班平均得分率（层级排序检查）：")
        rows = session.execute(text("""
            SELECT c.class_name, AVG(sc.score / b.full_score * 100) AS rate, COUNT(DISTINCT st.id) AS n
            FROM class c
            JOIN student st ON st.class_id = c.id
            JOIN score sc ON sc.student_id = st.id
            JOIN subject b ON b.id = sc.subject_id
            GROUP BY c.id ORDER BY rate DESC
        """)).all()
        tier_of = {name: tier for name, _, _, tier in CLASS_PLAN}
        rate_of = {}
        for name, rate, n in rows:
            rate_of[name] = float(rate)
            print(f"  {name:<10}{tier_of.get(name, '?'):<8}{n:>4} 人   平均得分率 {float(rate):5.1f}%")

        tiers = defaultdict(list)
        for name, rate in rate_of.items():
            tiers[tier_of[name]].append(rate)
        avg = {k: sum(v) / len(v) for k, v in tiers.items()}
        print("\n层级平均: " + "  ".join(f"{k}={v:.1f}%" for k, v in avg.items()))
        assert avg["顶尖"] > avg["实验"] > avg["普通"], avg
        assert avg["顶尖"] > avg["创新"] > avg["普通"], avg

        # 班额
        sizes = session.execute(text("""
            SELECT c.class_name, COUNT(s.id) FROM class c
            LEFT JOIN student s ON s.class_id = c.id GROUP BY c.id ORDER BY c.id
        """)).all()
        vals = [n for _, n in sizes]
        print(f"\n班额: 最大 {max(vals)}，最小 {min(vals)}，合计 {sum(vals)}")
        h_sizes = {
            name: n
            for name, n in sizes
            if re.search(r"h\d", name)
        }
        print(f"华武/华文班人数: {h_sizes}")

        names = session.execute(text("SELECT COUNT(DISTINCT name) FROM student")).scalar()
        print(f"不重复姓名 {names} / {student_count}")

        sample = session.execute(text("""
            SELECT st.student_no, st.name, st.gender, c.class_name,
                   GROUP_CONCAT(b.subject_name ORDER BY b.id) AS subs,
                   ROUND(AVG(sc.score),1) AS avg_score
            FROM student st JOIN class c ON c.id = st.class_id
            JOIN score sc ON sc.student_id = st.id JOIN subject b ON b.id = sc.subject_id
            GROUP BY st.id ORDER BY st.id LIMIT 8
        """)).all()
        print("\n学生样例：")
        for r in sample:
            print(f"  {r[0]}  {r[1]:<5}{r[2]}  {r[3]:<8} 均{r[5]:>6}  {r[4]}")

        print("\n全部校验通过 ✅")
    finally:
        session.close()


if __name__ == "__main__":
    sys.exit(main())
