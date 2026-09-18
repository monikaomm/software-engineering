from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from collections import defaultdict

from database import get_db
from models.class_model import Class
from models.score_model import Score
from models.student_model import Student
from models.subject_model import Subject


router = APIRouter(
    prefix="/api/statistics",
    tags=["成绩统计"]
)


def _full_score(subject):
    """科目满分，空值兜底 100。"""
    return float(subject.full_score) if subject.full_score is not None else 100.0


# 分数段按「占满分百分比」划分。
# 这样 100 分制仍然得到 60分以下 / 60-69 / 70-79 / 80-89 / 90-100 这五段，
# 而 150 分制自动变成 90分以下 / 90-104 / 105-119 / 120-134 / 135-150。
BAND_RATIOS = [
    (0.00, 0.60),
    (0.60, 0.70),
    (0.70, 0.80),
    (0.80, 0.90),
    (0.90, 1.01),
]


def _band_labels(full_score):
    """按满分算出一套分数段标签。"""
    labels = []
    for index, (low, high) in enumerate(BAND_RATIOS):

        if index == 0:
            labels.append(f"{round(full_score * high)}分以下")
            continue

        if index == len(BAND_RATIOS) - 1:
            labels.append(
                f"{round(full_score * low)}-{round(full_score)}"
            )
            continue

        labels.append(
            f"{round(full_score * low)}-{round(full_score * high) - 1}"
        )

    return labels

@router.get("/class-average")
def class_average(
    class_id: int,
    db: Session = Depends(get_db)
):

    result = db.query(
        func.avg(Score.score)
    ).join(
        Student,
        Score.student_id == Student.id
    ).filter(
        Student.class_id == class_id
    ).scalar()


    # 班级人数（在册学生数，和有没有成绩无关）
    student_count = db.query(
        func.count(Student.id)
    ).filter(
        Student.class_id == class_id
    ).scalar()


    if result is None:
        return {
            "success": False,
            "message": "该班级暂无成绩",
            "class_id": class_id,
            "student_count": int(student_count or 0)
        }


    return {
        "success": True,
        "class_id": class_id,
        "average_score": round(float(result), 2),
        "student_count": int(student_count or 0)
    }

@router.get("/subject-average")
def subject_average(
    class_id: int,
    db: Session = Depends(get_db)
):

    # 按科目表的完整清单返回，包括还没录成绩的科目，平均分用 null 表示「暂无成绩」。
    # 这样前端「各科平均分」的科目和科目管理里的科目始终一致，
    # 新增科目后图表里会立刻多出一根柱子（空着），不会整科消失。
    subjects = db.query(Subject).order_by(Subject.id).all()

    # 全校（本系统只有一个年级）各科均分。
    # 没选这门课的学生在 score 表里没有对应行，所以天然不计入分母 ——
    # 正是「副科按选了这门课的学生算平均」的口径。
    grade_rows = db.query(
        Score.subject_id,
        func.avg(Score.score)
    ).group_by(
        Score.subject_id
    ).all()

    grade_average = {
        subject_id: average
        for subject_id, average in grade_rows
    }

    # 本班各科均分（一次分组查询，不再按科目逐个查）
    class_rows = db.query(
        Score.subject_id,
        func.avg(Score.score)
    ).join(
        Student,
        Score.student_id == Student.id
    ).filter(
        Student.class_id == class_id
    ).group_by(
        Score.subject_id
    ).all()

    class_average = {
        subject_id: average
        for subject_id, average in class_rows
    }

    result = []

    for subject in subjects:

        average = class_average.get(subject.id)
        grade_avg = grade_average.get(subject.id)

        result.append({

            "subject_id": subject.id,

            "subject_name": subject.subject_name,

            "full_score": _full_score(subject),

            "average_score": (
                round(float(average), 2)
                if average is not None
                else None
            ),

            "grade_average": (
                round(float(grade_avg), 2)
                if grade_avg is not None
                else None
            )

        })

    return result

@router.get("/score-distribution")
def score_distribution(
    class_id: int,
    db: Session = Depends(get_db)
):
    """按学科返回该班的成绩分布，供「一班六图」的分布雷达图使用。

    每个学科一段 5 档人数分布；分数段按占满分的百分比划分，
    所以 150 分的语文段落是 90分以下/90-104/105-119/120-134/135-150，
    100 分的物理仍然是 60分以下/60-69/70-79/80-89/90-100。
    该班没有参加考试的科目直接不返回。
    """

    subjects = db.query(Subject).order_by(Subject.id).all()

    rows = db.query(
        Score.subject_id,
        Score.score
    ).join(
        Student,
        Score.student_id == Student.id
    ).filter(
        Student.class_id == class_id
    ).all()

    scores_by_subject = defaultdict(list)

    for subject_id, score in rows:

        scores_by_subject[subject_id].append(float(score))

    result = []

    for subject in subjects:

        values = scores_by_subject.get(subject.id)

        if not values:
            continue

        full_score = _full_score(subject)
        labels = _band_labels(full_score)

        counts = [0] * len(BAND_RATIOS)

        for value in values:

            ratio = value / full_score

            for index, (low, high) in enumerate(BAND_RATIOS):

                if low <= ratio < high:

                    counts[index] += 1
                    break

        result.append({

            "subject_id": subject.id,

            "subject_name": subject.subject_name,

            "full_score": full_score,

            "count": len(values),

            "bands": [
                {
                    "range": label,
                    "count": count
                }
                for label, count in zip(labels, counts)
            ]

        })

    return result

@router.get("/student/{student_id}")
def student_statistics(
    student_id: int,
    db: Session = Depends(get_db)
):
    # 查询学生
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        return {
            "success": False,
            "message": "学生不存在"
        }

    # 查询所有科目
    all_subjects = db.query(Subject).order_by(Subject.id).all()

    # 查询该学生已有成绩
    existing_scores = db.query(Score).filter(
        Score.student_id == student_id
    ).all()

    # 建立：
    # subject_id -> score
    score_map = {
        item.subject_id: float(item.score)
        for item in existing_scores
    }

    # 全校各科均分。
    # 没选这门课的学生在 score 表里没有行，天然不进分母 ——
    # 即「语数外按全体学生算，副科按选了这门课的学生算」。
    grade_average = {
        subject_id: float(average)
        for subject_id, average in db.query(
            Score.subject_id,
            func.avg(Score.score)
        ).group_by(Score.subject_id).all()
    }

    # 本班各科均分
    class_average = {
        subject_id: float(average)
        for subject_id, average in db.query(
            Score.subject_id,
            func.avg(Score.score)
        ).join(
            Student,
            Score.student_id == Student.id
        ).filter(
            Student.class_id == student.class_id
        ).group_by(Score.subject_id).all()
    }

    # ========================
    # 生成所有科目的成绩
    # 每科带上自己的满分和两个对比基准，供雷达图使用
    # ========================

    scores = []

    for subject in all_subjects:

        scores.append({

            "subject_id": subject.id,

            "subject_name": subject.subject_name,

            "full_score": _full_score(subject),

            "score": score_map.get(subject.id),

            "grade_average": (
                round(grade_average[subject.id], 2)
                if subject.id in grade_average
                else None
            ),

            "class_average": (
                round(class_average[subject.id], 2)
                if subject.id in class_average
                else None
            )

        })

    # ========================
    # 只使用已经录入的成绩计算统计
    # ========================

    recorded = [
        item
        for item in scores
        if item["score"] is not None
    ]

    if recorded:

        recorded_scores = [
            item["score"]
            for item in recorded
        ]

        average_score = (
            sum(recorded_scores)
            / len(recorded_scores)
        )

        highest_score = max(recorded_scores)
        lowest_score = min(recorded_scores)

        # 总分 = 各科成绩之和，同时给出这几科的满分合计，
        # 前端才能显示「568.5 / 750」这种口径
        total_score = round(sum(recorded_scores), 1)

        total_full_score = sum(
            item["full_score"]
            for item in recorded
        )

        # 平均得分率。
        # 主三科 150 分、副科 100 分，原始分不能直接横向比，
        # 折算成「占满分的百分比」才能和及格线、和别的科目对齐。
        average_rate = (
            sum(
                item["score"] / item["full_score"] * 100
                for item in recorded
            )
            / len(recorded)
        )

    else:

        average_score = 0
        highest_score = 0
        lowest_score = 0
        average_rate = 0
        total_score = 0
        total_full_score = 0

    # ========================
    # 计算班级排名
    # 一次分组查询取全班每人的平均分，不再按学生逐个查
    # ========================

    class_rows = db.query(
        Score.student_id,
        func.avg(Score.score)
    ).join(
        Student,
        Score.student_id == Student.id
    ).filter(
        Student.class_id == student.class_id
    ).group_by(
        Score.student_id
    ).all()

    # 平均分从高到低
    student_averages = sorted(
        (
            {
                "student_id": class_student_id,
                "average": float(average)
            }
            for class_student_id, average in class_rows
        ),
        key=lambda item: item["average"],
        reverse=True
    )

    class_rank = None

    for index, item in enumerate(student_averages):
        if item["student_id"] == student_id:
            class_rank = index + 1
            break

    return {
        "success": True,

        "student": {
            "id": student.id,
            "student_no": student.student_no,
            "name": student.name,
            "class_id": student.class_id
        },

        "scores": scores,

        "average_score": round(
            average_score,
            2
        ),

        "average_rate": round(
            average_rate,
            2
        ),

        # 总分 / 总分满分（各科满分之和，主三科 150 + 副科 100）
        "total_score": total_score,

        "total_full_score": total_full_score,

        "highest_score": highest_score,

        "lowest_score": lowest_score,

        "subject_count": len(recorded),

        "class_rank": class_rank,

        "class_student_count": len(
            student_averages
        )
    }


@router.get("/ranking")
def ranking(
    class_id: int | None = None,
    subject_id: int | None = None,
    min_score: float | None = None,
    max_score: float | None = None,
    db: Session = Depends(get_db)
):
    """成绩排名。

    不传 subject_id：按 **总分** 排名（每名学生各科成绩之和）。
    传 subject_id  ：按这一科的分数排名。

    min_score / max_score 是分数段筛选：
      总分排名时筛总分，单科排名时筛该科分数。

    名次并列时同名次（1、2、2、4）。
    """

    query = db.query(
        Score.student_id,
        Score.subject_id,
        Score.score,
        Student.student_no,
        Student.name,
        Student.class_id,
        Class.class_name,
        Subject.subject_name,
        Subject.full_score
    ).join(
        Student,
        Score.student_id == Student.id
    ).join(
        Class,
        Student.class_id == Class.id
    ).join(
        Subject,
        Score.subject_id == Subject.id
    )

    if class_id is not None:
        query = query.filter(Student.class_id == class_id)

    if subject_id is not None:
        query = query.filter(Score.subject_id == subject_id)

    rows = query.all()

    items = []

    if subject_id is not None:

        # ---------- 单科排名 ----------
        for row in rows:

            value = float(row.score)

            if min_score is not None and value < min_score:
                continue

            if max_score is not None and value > max_score:
                continue

            items.append({
                "student_id": row.student_id,
                "student_no": row.student_no,
                "student_name": row.name,
                "class_id": row.class_id,
                "class_name": row.class_name,
                "subject_id": row.subject_id,
                "subject_name": row.subject_name,
                "score": value,
                "full_score": float(row.full_score or 100),
                "total_score": None,
                "total_full_score": None,
                "subject_count": None,
                "average_rate": None,
                "_sort": value
            })

        mode = "subject"

    else:

        # ---------- 总分排名 ----------
        grouped = defaultdict(
            lambda: {"total": 0.0, "full": 0.0, "count": 0}
        )

        base = {}

        for row in rows:

            item = grouped[row.student_id]
            item["total"] += float(row.score)
            item["full"] += float(row.full_score or 100)
            item["count"] += 1

            base.setdefault(row.student_id, row)

        for student_id, agg in grouped.items():

            info = base[student_id]
            total = round(agg["total"], 1)

            if min_score is not None and total < min_score:
                continue

            if max_score is not None and total > max_score:
                continue

            items.append({
                "student_id": student_id,
                "student_no": info.student_no,
                "student_name": info.name,
                "class_id": info.class_id,
                "class_name": info.class_name,
                "subject_id": None,
                "subject_name": None,
                "score": None,
                "full_score": None,
                "total_score": total,
                "total_full_score": agg["full"],
                "subject_count": agg["count"],
                "average_rate": (
                    round(agg["total"] / agg["full"] * 100, 2)
                    if agg["full"]
                    else 0
                ),
                "_sort": total
            })

        mode = "total"

    # 从高到低
    items.sort(key=lambda item: item["_sort"], reverse=True)

    # 并列同名次
    rank = 0
    last_value = None

    for index, item in enumerate(items):

        if item["_sort"] != last_value:
            rank = index + 1
            last_value = item["_sort"]

        item["rank"] = rank
        item.pop("_sort", None)

    return {
        "success": True,
        "mode": mode,
        "class_id": class_id,
        "subject_id": subject_id,
        "count": len(items),
        "rows": items
    }