from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models.score_warning_model import ScoreWarning
from models.score_model import Score
from models.student_model import Student
from models.subject_model import Subject


router = APIRouter(
    prefix="/api/warnings",
    tags=["成绩预警"]
)


# =========================
# 获取所有预警
# =========================

@router.get("")
def get_warnings(
    class_id: int | None = None,
    subject_id: int | None = None,
    db: Session = Depends(get_db)
):

    # 一条 JOIN 取齐学生 / 科目 / 成绩。
    # 原写法对每条预警再单独查 3 次（学生、科目、成绩），预警上千条时是 3N 次查询。
    # 三张关联表都有外键约束，所以内连接不会丢行。
    query = db.query(
        ScoreWarning.id,
        ScoreWarning.student_id,
        Student.student_no,
        Student.name,
        Student.class_id,
        ScoreWarning.subject_id,
        Subject.subject_name,
        Score.score,
        ScoreWarning.warning_type,
        ScoreWarning.warning_message,
        ScoreWarning.created_at
    ).join(
        Student,
        ScoreWarning.student_id == Student.id
    ).join(
        Subject,
        ScoreWarning.subject_id == Subject.id
    ).join(
        Score,
        ScoreWarning.score_id == Score.id
    )


    if class_id is not None:

        query = query.filter(
            Student.class_id == class_id
        )


    if subject_id is not None:

        query = query.filter(
            ScoreWarning.subject_id == subject_id
        )


    rows = query.order_by(
        ScoreWarning.created_at.desc()
    ).all()


    return [

        {

            "id":
                row.id,

            "student_id":
                row.student_id,

            "student_no":
                row.student_no,

            "student_name":
                row.name,

            "class_id":
                row.class_id,

            "subject_id":
                row.subject_id,

            "subject_name":
                row.subject_name,

            "score":
                float(row.score),

            "warning_type":
                row.warning_type,

            "warning_message":
                row.warning_message,

            "created_at":
                row.created_at

        }

        for row in rows

    ]


# =========================
# 根据成绩生成预警
# =========================

def create_warning_if_needed(
    score: Score,
    db: Session
):

    # 查询学生
    student = db.query(Student).filter(
        Student.id == score.student_id
    ).first()


    # 查询科目
    subject = db.query(Subject).filter(
        Subject.id == score.subject_id
    ).first()


    if not student or not subject:

        return


    score_value = float(score.score)


    warning_type = None

    warning_message = None


    # 满分：语文/数学/外语 150，其余 100。
    # 阈值统一按「占满分百分比」算，否则 150 分制的 80 分会被误判成不及格。
    full_score = (
        float(subject.full_score)
        if subject.full_score is not None
        else 100.0
    )

    rate = score_value / full_score * 100


    # =========================
    # 判断成绩
    # =========================

    if rate < 50:

        warning_type = "低分预警"

        warning_message = (
            f"{student.name} 的 "
            f"{subject.subject_name} 成绩为 "
            f"{score_value} 分（满分{full_score:g}），"
            f"低于满分的50%"
        )


    elif rate < 60:

        warning_type = "不及格预警"

        warning_message = (
            f"{student.name} 的 "
            f"{subject.subject_name} 成绩为 "
            f"{score_value} 分（满分{full_score:g}），不及格"
        )


    # 正常成绩直接返回

    if warning_type is None:

        return


    # =========================
    # 删除这个成绩之前的旧预警
    # =========================

    db.query(ScoreWarning).filter(
        ScoreWarning.score_id == score.id
    ).delete(
        synchronize_session=False
    )


    # =========================
    # 创建新的预警
    # =========================

    warning = ScoreWarning(
        student_id=score.student_id,
        subject_id=score.subject_id,
        score_id=score.id,
        warning_type=warning_type,
        warning_message=warning_message,
    )


    db.add(warning)


# =========================
# 手动重新生成所有预警
# =========================

@router.post("/generate")
def generate_warnings(
    db: Session = Depends(get_db)
):

    # 清空旧预警

    db.query(ScoreWarning).delete()


    scores = db.query(Score).all()


    # 学生和科目一次性取出来做成字典，
    # 否则每条成绩都要再查 2 次（6000 条 = 12000 次查询）。
    student_map = {
        item.id: item
        for item in db.query(Student).all()
    }

    subject_map = {
        item.id: item
        for item in db.query(Subject).all()
    }


    warning_count = 0


    for score in scores:

        student = student_map.get(score.student_id)

        subject = subject_map.get(score.subject_id)


        if not student or not subject:

            continue


        score_value = float(score.score)


        # 满分与阈值口径同 create_warning_if_needed：按占满分百分比判断
        full_score = (
            float(subject.full_score)
            if subject.full_score is not None
            else 100.0
        )

        rate = score_value / full_score * 100


        warning_type = None

        warning_message = None


        if rate < 50:

            warning_type = "低分预警"

            warning_message = (
                f"{student.name} 的 "
                f"{subject.subject_name} 成绩为 "
                f"{score_value} 分（满分{full_score:g}），"
                f"低于满分的50%"
            )


        elif rate < 60:

            warning_type = "不及格预警"

            warning_message = (
                f"{student.name} 的 "
                f"{subject.subject_name} 成绩为 "
                f"{score_value} 分（满分{full_score:g}），不及格"
            )


        if warning_type:

            warning = ScoreWarning(

                student_id=score.student_id,
                subject_id=score.subject_id,
                score_id=score.id,
                warning_type=warning_type,
                warning_message=warning_message,            )


            db.add(warning)

            warning_count += 1


    db.commit()


    return {

        "success": True,

        "message":
            "成绩预警生成完成",

        "warning_count":
            warning_count

    }

