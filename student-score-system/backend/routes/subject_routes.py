from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel

from database import get_db
from models.score_model import Score
from models.subject_model import Subject


router = APIRouter(
    prefix="/api/subjects",
    tags=["科目管理"]
)


# 创建科目的数据格式
class SubjectCreate(BaseModel):
    subject_name: str
    full_score: float = 100


# 修改科目的数据格式
class SubjectUpdate(BaseModel):
    subject_name: str
    full_score: float = 100


# 查询所有科目
@router.get("")
def get_subjects(
    db: Session = Depends(get_db)
):
    subjects = db.query(Subject).all()

    return subjects


# 新增科目
@router.post("")
def create_subject(
    subject_data: SubjectCreate,
    db: Session = Depends(get_db)
):
    subject = Subject(
        subject_name=subject_data.subject_name,
        full_score=subject_data.full_score
    )

    db.add(subject)
    db.commit()
    db.refresh(subject)

    return {
        "success": True,
        "message": "科目创建成功",
        "data": subject
    }


# 修改科目
@router.put("/{subject_id}")
def update_subject(
    subject_id: int,
    subject_data: SubjectUpdate,
    db: Session = Depends(get_db)
):
    subject = db.query(Subject).filter(
        Subject.id == subject_id
    ).first()

    if not subject:
        return {
            "success": False,
            "message": "科目不存在"
        }

    subject.subject_name = subject_data.subject_name
    subject.full_score = subject_data.full_score

    db.commit()
    db.refresh(subject)

    return {
        "success": True,
        "message": "科目修改成功",
        "data": subject
    }


# 删除科目
@router.delete("/{subject_id}")
def delete_subject(
    subject_id: int,
    db: Session = Depends(get_db)
):
    subject = db.query(Subject).filter(
        Subject.id == subject_id
    ).first()

    if not subject:
        return {
            "success": False,
            "message": "科目不存在"
        }

    # 还有成绩挂在下面时不能删：
    # 数据库外键会直接报错（500），这里提前拦下来并说清原因。
    score_count = db.query(
        func.count(Score.id)
    ).filter(
        Score.subject_id == subject_id
    ).scalar()

    if score_count:

        return {
            "success": False,
            "message": (
                f"《{subject.subject_name}》下还有 {int(score_count)} 条成绩，"
                f"不能删除。请先到「成绩管理」筛出这一科并删掉这些成绩，"
                f"再回来删除科目。"
            )
        }

    db.delete(subject)
    db.commit()

    return {
        "success": True,
        "message": "科目删除成功"
    }