from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from models.class_model import Class


router = APIRouter(
    prefix="/api/classes",
    tags=["班级管理"]
)


class ClassCreate(BaseModel):
    class_name: str
    grade: str | None = None
    teacher: str | None = None


@router.get("")
def get_classes(db: Session = Depends(get_db)):
    classes = db.query(Class).all()

    return classes


@router.post("")
def create_class(
    class_data: ClassCreate,
    db: Session = Depends(get_db)
):
    new_class = Class(
        class_name=class_data.class_name,
        grade=class_data.grade,
        teacher=class_data.teacher
    )

    db.add(new_class)
    db.commit()
    db.refresh(new_class)

    return new_class

@router.put("/{class_id}")
def update_class(
    class_id: int,
    class_data: ClassCreate,
    db: Session = Depends(get_db)
):
    # 根据 ID 查询班级
    class_item = db.query(Class).filter(Class.id == class_id).first()

    # 如果不存在
    if not class_item:
        return {
            "success": False,
            "message": "班级不存在"
        }

    # 修改数据
    class_item.class_name = class_data.class_name
    class_item.grade = class_data.grade
    class_item.teacher = class_data.teacher

    # 保存到数据库
    db.commit()
    db.refresh(class_item)

    return class_item

@router.delete("/{class_id}")
def delete_class(
    class_id: int,
    db: Session = Depends(get_db)
):
    # 根据 ID 查询班级
    class_item = db.query(Class).filter(Class.id == class_id).first()

    # 如果不存在
    if not class_item:
        return {
            "success": False,
            "message": "班级不存在"
        }

    # 删除班级
    db.delete(class_item)
    db.commit()

    return {
        "success": True,
        "message": "班级删除成功"
    }