from datetime import datetime
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import Boolean, Column, Integer, String, create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

DATABASE_URL = "mysql+pymysql://root:12345@localhost:3306/connect_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class ParkingSlotModel(Base):
    __tablename__ = "parking_slots"
    id = Column(Integer, primary_key=True, autoincrement=True)
    slot_code = Column(String(50), unique=True, nullable=False)
    zone_name = Column(String(255), nullable=False)
    max_weight = Column(Integer, nullable=False)
    is_available = Column(Boolean, default=True)
    
app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ParkingSlotCreate(BaseModel):
    slot_code: str
    zone_name: str = Field(..., min_length=3)
    max_weight: int = Field(..., gt=0)

@app.post("/parking-slots")
def create_parking_slot(slot: ParkingSlotCreate, db: Session = Depends(get_db)):
    exist_slot = (db.query(ParkingSlotModel).filter(ParkingSlotModel.slot_code == slot.slot_code).first())
    if exist_slot:
        raise HTTPException(
            status_code=400,
            detail={
                "statusCode": 400,
                "message": "Mã vị trí đỗ xe đã tồn tại trên hệ thống",
                "error": "Bad Request",
                "data": None,
                "path": "/parking-slots",
                "timestamp": datetime.now()
            },
        )

    new_slot = ParkingSlotModel(
        slot_code=slot.slot_code,
        zone_name=slot.zone_name,
        max_weight=slot.max_weight
    )

    try:
        db.add(new_slot)
        db.commit()
        db.refresh(new_slot)
        return {
            "statusCode": 201,
            "message": "Thêm vị trí đỗ xe thành công",
            "error": None,
            "data": {
                "id": new_slot.id,
                "slot_code": new_slot.slot_code,
                "zone_name": new_slot.zone_name,
                "max_weight": new_slot.max_weight,
                "is_available": new_slot.is_available,
            },
            "path": "/parking-slots",
            "timestamp": datetime.now()
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail={
                "statusCode": 500,
                "message": "Lỗi cơ sở dữ liệu",
                "error": str(e),
                "data": None,
                "path": "/parking-slots",
                "timestamp": datetime.now()
            },
        )


@app.get("/parking-slots")
def get_all_parking_slots(db: Session = Depends(get_db)):
    slots = db.query(ParkingSlotModel).all()
    data_list = [
        {
            "id": slot.id,
            "slot_code": slot.slot_code,
            "zone_name": slot.zone_name,
            "max_weight": slot.max_weight,
            "is_available": slot.is_available,
        }
        for slot in slots
    ]
    return {
        "statusCode": 200,
        "message": "Lấy danh sách vị trí đỗ xe thành công",
        "error": None,
        "data": data_list,
        "path": "/parking-slots",
        "timestamp": datetime.now()
    }


@app.get("/parking-slots/{slot_id}")
def get_parking_slot_detail(slot_id: int, db: Session = Depends(get_db)):
    slot = (
        db.query(ParkingSlotModel).filter(ParkingSlotModel.id == slot_id).first()
    )
    if not slot:
        raise HTTPException(
            status_code=404,
            detail={
                "statusCode": 404,
                "message": "Parking slot not found",
                "error": "Not Found",
                "data": None,
                "path": f"/parking-slots/{slot_id}",
                "timestamp": datetime.now()
            },
        )
    return {
        "statusCode": 200,
        "message": "Lấy chi tiết vị trí đỗ xe thành công",
        "error": None,
        "data": {
            "id": slot.id,
            "slot_code": slot.slot_code,
            "zone_name": slot.zone_name,
            "max_weight": slot.max_weight,
            "is_available": slot.is_available,
        },
        "path": f"/parking-slots/{slot_id}",
        "timestamp": datetime.now()
    }