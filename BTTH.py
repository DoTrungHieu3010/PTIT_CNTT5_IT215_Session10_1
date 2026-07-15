from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/connect_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class ShipmentModel(Base):
    __tablename__ = "shipments"
    id = Column(Integer, primary_key=True, autoincrement=True) 
    tracking_number = Column(String(50), unique=True, nullable=False)
    status = Column(String(50), default="PREPARING")

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ShipmentCreate(BaseModel):
    tracking_number: str

@app.post("/shipments")
def create_shipment(shipment: ShipmentCreate, db: Session = Depends(get_db)):
    exist_shipment = db.query(ShipmentModel).filter(ShipmentModel.tracking_number == shipment.tracking_number).first()
    
    if exist_shipment:
        raise HTTPException(status_code=400,detail="Mã vận đơn này đã được khởi tạo trước đó")
    
    new_shipment = ShipmentModel(tracking_number=shipment.tracking_number)
    db.add(new_shipment)
    db.commit()
    db.refresh(new_shipment)
    
    return {
        "message" : "Thêm thông tin thành công",
        "data" : new_shipment
    }

@app.get("/shipments")
def get_all_shipments(db: Session = Depends(get_db)):
    shipments = db.query(ShipmentModel).all()
    return {
        "message" : "Lấy thông tin thành công",
        "data" : shipments
    }