from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from collections import defaultdict

from database import get_db
from models.score_model import Score
from models.student_model import Student
from models.subject_model import Subject

router = APIRouter(
    prefix="/api/scores",
    tags=["成绩管理"]
)


# 每个学生固定 6 科：语数外 3 门 + 首选 1 门 + 再选 2 门。
MAX_SUBJECTS_PER_STUDENT = 6

# 语文/数学/外语是所有人必选的主三科
MAIN_SUBJECT_NAMES = ("语文", "数学", "外语")

# 用来区分「没传这个参数」和「传了 None（表示这个班还没定型）」
_UNSET = object()


def _subjects_of_student(db: Session, student_id: int):
    """这名学生已有的科目 id 列表"""
    return [
        row[0]
        for row in db.query(Score.subject_id).filter(
            Score.student_id == student_id
        ).all()
    ]


def _class_combo(db: Session, class_id: int):
    """这个班已经定型的选科组合。

    库里没有选科表，班级组合由成绩行推导：
    班里只要已经有人录满 6 科，这个班的组合就定死了，取那个人的 6 科。
    还没人录满（新建的班、正在录）时返回 None，表示组合尚未定型。

    返回 (科目 id 集合, 科目名列表) 或 None。
    """
    rows = db.query(
        Score.student_id,
        Score.subject_id
    ).join(
        Student,
        Score.student_id == Student.id
    ).filter(
        Student.class_id == class_id
    ).all()

    by_student = defaultdict(set)

    for student_id, subject_id in rows:
        by_student[student_id].add(subject_id)

    for subject_ids in by_student.values():

        if len(subject_ids) >= MAX_SUBJECTS_PER_STUDENT:

            names = [
                name
                for (name,) in db.query(Subject.subject_name)
                .filter(Subject.id.in_(subject_ids))
                .order_by(Subject.id)
                .all()
            ]

            return subject_ids, names

    return None


def _selection_rule_error(
    db: Session,
    student: Student,
    subject: Subject,
    own_ids=None,
    combo=_UNSET
):
    """选科规则校验，返回给用户看的说明；通过则返回 None。

    两条规则（就是现实里的做法）：
      1. 每个学生只能有 6 科成绩；
      2. 同一个班必须是同一套选科组合，要开新组合就新建班级。

    own_ids / combo 可以用批次内的「内存视图」传进来：
    批量录入时前面的成绩还没 commit，光看数据库会漏掉它们，
    那样一次提交 7 科就会条条都通过（每个学生的选科只算 6 科）。
    """
    if own_ids is None:
        own_ids = _subjects_of_student(db, student.id)

    # 这一科已经有了（比如改分数），不算新增，直接放行
    if subject.id in own_ids:
        return None

    if combo is _UNSET:
        combo = _class_combo(db, student.class_id)

    combo_ids, combo_names = combo if combo is not None else (None, None)

    subject_outside_combo = (
        combo_ids is not None and subject.id not in combo_ids
    )

    # 班级组合已定，而且这一科不在组合里 —— 不管是给某个学生加第 7 科，
    # 还是让他换成别的组合，都属于「同一个班里出现了不同选课」，一并拦掉。
    if subject_outside_combo:

        return (
            f"不能给 {student.name} 增加《{subject.subject_name}》："
            f"本班的选科组合已经确定为 {'、'.join(combo_names)}。"
            f"同一个班必须用同一套组合，不能只有个别学生多一科或少一科。"
            f"如果要开新的选科组合，请到「班级管理」新建一个班级"
            f"（选的人太少就不建议单独开班）。"
        )

    if len(own_ids) >= MAX_SUBJECTS_PER_STUDENT:

        return (
            f"不能给 {student.name} 增加《{subject.subject_name}》："
            f"他/她已经录满 {len(own_ids)} 科。"
            f"每个学生的选科固定为 6 科 —— "
            f"{'、'.join(MAIN_SUBJECT_NAMES)} 3 门必选，"
            f"物理/历史 2 选 1，其余再选科目（含新增课程）n 选 2。"
            f"如果要开新的选科组合，请到「班级管理」新建一个班级。"
        )

    return None


class ScoreCreate(BaseModel):
    student_id: int
    subject_id: int
    score: float


class ScoreUpdate(BaseModel):
    student_id: int
    subject_id: int
    score: float

class ScoreBatchCreate(BaseModel):
    scores: list[ScoreCreate]

class ScoreBatchUpdateItem(BaseModel):
    id: int
    score: float


class ScoreBatchUpdate(BaseModel):
    scores: list[ScoreBatchUpdateItem]

class ScoreBatchDelete(BaseModel):
    ids: list[int]


@router.get("")
def get_scores(
    student_id: int | None = None,
    subject_id: int | None = None,
    class_id: int | None = None,
    min_score: float | None = None,
    max_score: float | None = None,
    db: Session = Depends(get_db)
):
    # 一条 JOIN 把学生、科目信息一起取出来。
    # 原写法是先查成绩、再对每一行单独查 4 次（学号 / 姓名 / 班级 / 科目名），
    # 即 N+1 查询：6000 条成绩 = 24000 次查询，接口要 11 秒。
    query = db.query(
        Score.id,
        Score.student_id,
        Student.student_no,
        Student.name,
        Student.class_id,
        Score.subject_id,
        Subject.subject_name,
        Subject.full_score,
        Score.score
    ).join(
        Student,
        Score.student_id == Student.id
    ).join(
        Subject,
        Score.subject_id == Subject.id
    )

    if student_id is not None:
        query = query.filter(Student.id == student_id)

    if subject_id is not None:
        query = query.filter(Score.subject_id == subject_id)

    if class_id is not None:
        query = query.filter(Student.class_id == class_id)

    if min_score is not None:
        query = query.filter(Score.score >= min_score)

    if max_score is not None:
        query = query.filter(Score.score <= max_score)

    results = query.order_by(Score.score.desc()).all()

    return [
        {
            "rank": index + 1,
            "id": row.id,
            "student_id": row.student_id,
            "student_no": row.student_no,
            "student_name": row.name,
            "class_id": row.class_id,
            "subject_id": row.subject_id,
            "subject_name": row.subject_name,
            "full_score": (
                float(row.full_score)
                if row.full_score is not None
                else 100.0
            ),
            "score": float(row.score)
        }
        for index, row in enumerate(results)
    ]

@router.post("/batch")
def create_scores_batch(
    batch_data: ScoreBatchCreate,
    db: Session = Depends(get_db)
):
    success_count = 0
    fail_count = 0
    messages = []

    # ========================
    # 先把要用到的数据一次性查出来（原来每条成绩都要查 4 次库）
    # ========================

    student_ids = {
        item.student_id for item in batch_data.scores
    }
    subject_ids = {
        item.subject_id for item in batch_data.scores
    }

    students_by_id = {
        student.id: student
        for student in db.query(Student).filter(
            Student.id.in_(student_ids)
        ).all()
    }

    subjects_by_id = {
        subject.id: subject
        for subject in db.query(Subject).filter(
            Subject.id.in_(subject_ids)
        ).all()
    }

    # 这些学生现有的选科（student_id -> {subject_id}）
    own_by_student = defaultdict(set)
    existing_pairs = set()

    for student_id, subject_id in db.query(
        Score.student_id,
        Score.subject_id
    ).filter(
        Score.student_id.in_(student_ids)
    ).all():

        own_by_student[student_id].add(subject_id)
        existing_pairs.add((student_id, subject_id))

    # ========================
    # 批次内的「待写入」状态
    # ------------------------------------------------------------
    # 关键：不能只看数据库。同一个批次里前面几条还没 commit，
    # 后面的校验是看不到它们的 —— 那样一次提交 7 科，
    # 每条都以为这个学生还是 0 科，条条通过（真实踩过这个坑）。
    # ========================

    pending_by_student = defaultdict(set)

    # 班级组合缓存：同一个批次里有人录满 6 科，这个班的组合就当场定型，
    # 后面同班的其他学生要按定型后的组合校验。
    combo_cache = {}

    for score_data in batch_data.scores:

        student = students_by_id.get(score_data.student_id)

        if not student:
            fail_count += 1
            messages.append(
                f"学生ID {score_data.student_id} 不存在"
            )
            continue


        subject = subjects_by_id.get(score_data.subject_id)

        if not subject:
            fail_count += 1
            messages.append(
                f"科目ID {score_data.subject_id} 不存在"
            )
            continue


        if score_data.score < 0 or score_data.score > float(subject.full_score):
            fail_count += 1
            messages.append(
                f"{student.name} 的《{subject.subject_name}》"
                f"{score_data.score} 超出 0-{subject.full_score}"
            )
            continue


        # 数据库里已有，或同一个批次里重复提交
        if (
            (score_data.student_id, score_data.subject_id)
            in existing_pairs
            or score_data.subject_id in pending_by_student[score_data.student_id]
        ):
            fail_count += 1
            messages.append(
                f"{student.name} 的《{subject.subject_name}》成绩已存在"
            )
            continue


        # 现有选科 + 本批次已排入的选科
        own_ids = (
            own_by_student[score_data.student_id]
            | pending_by_student[score_data.student_id]
        )

        # 本班组合（第一次遇到这个班时查一次，之后用缓存）
        if student.class_id not in combo_cache:
            combo_cache[student.class_id] = _class_combo(
                db,
                student.class_id
            )


        # 选科规则：每生最多 6 科、同班同一组合
        rule_error = _selection_rule_error(
            db,
            student,
            subject,
            own_ids=own_ids,
            combo=combo_cache[student.class_id]
        )

        if rule_error:
            fail_count += 1
            messages.append(rule_error)
            continue


        db.add(
            Score(
                student_id=score_data.student_id,
                subject_id=score_data.subject_id,
                score=score_data.score
            )
        )

        pending_by_student[score_data.student_id].add(
            score_data.subject_id
        )

        success_count += 1


        # 加上这一条正好满 6 科 —— 这个班的选科组合在本批次里定型了
        combo_ids = own_ids | {score_data.subject_id}

        if (
            combo_cache[student.class_id] is None
            and len(combo_ids) >= MAX_SUBJECTS_PER_STUDENT
        ):

            combo_names = [
                name
                for (name,) in db.query(Subject.subject_name)
                .filter(Subject.id.in_(combo_ids))
                .order_by(Subject.id)
                .all()
            ]

            combo_cache[student.class_id] = (combo_ids, combo_names)


    db.commit()


    return {
        "success": True,
        "message": "批量成绩录入完成",
        "success_count": success_count,
        "fail_count": fail_count,
        "messages": messages
    }

@router.put("/batch")
def update_scores_batch(
    batch_data: ScoreBatchUpdate,
    db: Session = Depends(get_db)
):
    success_count = 0
    fail_count = 0
    messages = []


    for item in batch_data.scores:

        score = db.query(Score).filter(
            Score.id == item.id
        ).first()


        if not score:
            fail_count += 1
            messages.append(
                f"成绩ID {item.id} 不存在"
            )
            continue


        subject = db.query(Subject).filter(
            Subject.id == score.subject_id
        ).first()


        if not subject:
            fail_count += 1
            messages.append(
                f"成绩ID {item.id} 对应科目不存在"
            )
            continue


        if item.score < 0 or item.score > float(subject.full_score):
            fail_count += 1
            messages.append(
                f"成绩ID {item.id} 分数超出范围"
            )
            continue


        score.score = item.score

        success_count += 1


    db.commit()


    return {
        "success": True,
        "message": "批量修改成绩完成",
        "success_count": success_count,
        "fail_count": fail_count,
        "messages": messages
    }


@router.post("")
def create_score(
    score_data: ScoreCreate,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(
        Student.id == score_data.student_id
    ).first()

    if not student:
        return {
            "success": False,
            "message": "学生不存在"
        }

    subject = db.query(Subject).filter(
        Subject.id == score_data.subject_id
    ).first()

    if not subject:
        return {
            "success": False,
            "message": "科目不存在"
        }

    if score_data.score < 0 or score_data.score > float(subject.full_score):
        return {
            "success": False,
            "message": f"成绩必须在 0 到 {subject.full_score} 之间"
        }

    existing_score = db.query(Score).filter(
        Score.student_id == score_data.student_id,
        Score.subject_id == score_data.subject_id
    ).first()

    if existing_score:
        return {
            "success": False,
            "message": "该学生该科目成绩已经存在"
        }

    # 选科规则：每生最多 6 科、同班同一组合
    rule_error = _selection_rule_error(db, student, subject)

    if rule_error:
        return {
            "success": False,
            "message": rule_error
        }

    score = Score(
        student_id=score_data.student_id,
        subject_id=score_data.subject_id,
        score=score_data.score
    )

    db.add(score)
    db.commit()
    db.refresh(score)

    return {
        "success": True,
        "message": "成绩添加成功",
        "data": {
            "id": score.id,
            "student_id": score.student_id,
            "subject_id": score.subject_id,
            "score": float(score.score)
        }
    }


@router.put("/{score_id}")
def update_score(
    score_id: int,
    score_data: ScoreUpdate,
    db: Session = Depends(get_db)
):
    score = db.query(Score).filter(
        Score.id == score_id
    ).first()

    if not score:
        return {
            "success": False,
            "message": "成绩不存在"
        }

    subject = db.query(Subject).filter(
        Subject.id == score_data.subject_id
    ).first()

    if not subject:
        return {
            "success": False,
            "message": "科目不存在"
        }

    if score_data.score < 0 or score_data.score > float(subject.full_score):
        return {
            "success": False,
            "message": f"成绩必须在 0 到 {subject.full_score} 之间"
        }

    student = db.query(Student).filter(
        Student.id == score_data.student_id
    ).first()

    if not student:
        return {
            "success": False,
            "message": "学生不存在"
        }

    # 选科规则：改科目/改学生之后同样不能出现第 7 科或跨组合
    rule_error = _selection_rule_error(db, student, subject)

    if rule_error:
        return {
            "success": False,
            "message": rule_error
        }

    score.student_id = score_data.student_id
    score.subject_id = score_data.subject_id
    score.score = score_data.score

    db.commit()
    db.refresh(score)

    return {
        "success": True,
        "message": "成绩修改成功",
        "data": {
            "id": score.id,
            "student_id": score.student_id,
            "subject_id": score.subject_id,
            "score": float(score.score)
        }
    }

@router.delete("/batch")
def delete_scores_batch(
    batch_data: ScoreBatchDelete,
    db: Session = Depends(get_db)
):
    success_count = 0
    fail_count = 0
    messages = []

    for score_id in batch_data.ids:
        score = db.query(Score).filter(
            Score.id == score_id
        ).first()

        if not score:
            fail_count += 1
            messages.append(
                f"成绩ID {score_id} 不存在"
            )
            continue

        db.delete(score)
        success_count += 1

    db.commit()

    return {
        "success": True,
        "message": "批量删除成绩完成",
        "success_count": success_count,
        "fail_count": fail_count,
        "messages": messages
    }

@router.delete("/{score_id}")
def delete_score(
    score_id: int,
    db: Session = Depends(get_db)
):
    score = db.query(Score).filter(
        Score.id == score_id
    ).first()

    if not score:
        return {
            "success": False,
            "message": "成绩不存在"
        }

    db.delete(score)
    db.commit()

    return {
        "success": True,
        "message": "成绩删除成功"
    }