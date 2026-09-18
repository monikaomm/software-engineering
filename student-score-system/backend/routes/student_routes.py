from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db
from models.student_model import Student


router = APIRouter(
    prefix="/api/students",
    tags=["学生管理"]
)


@router.get("")
def get_students(
    class_id: int | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Student)

    # 如果传了班级，就按照班级筛选
    if class_id is not None:
        query = query.filter(Student.class_id == class_id)

    students = query.all()

    return students


class StudentCreate(BaseModel):
    student_no: str
    name: str
    gender: str | None = None
    class_id: int
    phone: str | None = None


@router.post("")
def create_student(
    student_data: StudentCreate,
    db: Session = Depends(get_db)
):
    # 检查学号是否已经存在
    existing_student = db.query(Student).filter(
        Student.student_no == student_data.student_no
    ).first()

    if existing_student:
        return {
            "success": False,
            "message": "该学号已经存在"
        }

    # 创建学生
    student = Student(
        student_no=student_data.student_no,
        name=student_data.name,
        gender=student_data.gender,
        class_id=student_data.class_id,
        phone=student_data.phone
    )

    # 保存到数据库
    db.add(student)
    db.commit()
    db.refresh(student)

    return {
        "success": True,
        "message": "学生添加成功",
        "data": {
            "id": student.id,
            "student_no": student.student_no,
            "name": student.name,
            "gender": student.gender,
            "class_id": student.class_id,
            "phone": student.phone
        }
    }
class StudentUpdate(BaseModel):
    student_no: str
    name: str
    gender: str | None = None
    class_id: int
    phone: str | None = None

@router.put("/{student_id}")
def update_student(
    student_id: int,
    student_data: StudentUpdate,
    db: Session = Depends(get_db)
):
    # 查询学生
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    # 学生不存在
    if not student:
        return {
            "success": False,
            "message": "学生不存在"
        }

    # 修改学生信息
    student.student_no = student_data.student_no
    student.name = student_data.name
    student.gender = student_data.gender
    student.class_id = student_data.class_id
    student.phone = student_data.phone

    # 保存修改
    db.commit()
    db.refresh(student)

    return {
        "success": True,
        "message": "学生修改成功",
        "data": {
            "id": student.id,
            "student_no": student.student_no,
            "name": student.name,
            "gender": student.gender,
            "class_id": student.class_id,
            "phone": student.phone
        }
    }

@router.delete("/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    # 查询学生
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    # 学生不存在
    if not student:
        return {
            "success": False,
            "message": "学生不存在"
        }

    # 删除学生
    db.delete(student)
    db.commit()

    return {
        "success": True,
        "message": "学生删除成功"
    }