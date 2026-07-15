from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import Session, sessionmaker, declarative_base

app = FastAPI()

DATABASE_URL = "mysql+pymysql://root:12345@localhost:3306/connect_db"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ShipmentModel(Base):
    __tablename__ = "shipments"
    id = Column(Integer, primary_key=True, index=True)
    shipment_code = Column(String(50), unique=True, nullable=False)
    status = Column(String(50), nullable=False)

@app.get("/shipments/{shipment_id}")
def get_shipment_by_id(shipment_id: int, db: Session = Depends(get_db)):
    shipment = db.query(ShipmentModel).filter(ShipmentModel.id == shipment_id).first()
    
    if not shipment:
        raise HTTPException(status_code=404,detail="Mã vận đơn không tồn tại")
        
    return {
        "message" : "Lấy thông tin thành công",
        "data" : shipment
    }
    
# Dữ liệu đầu vào:
# shipment_id: ID của vận đơn

# Dữ liệu đầu ra:
# Thành công: Trả về một JSON Object chứa thông tin chi tiết của vận đơn vừa tìm thấy
# Thất bại: Trả về mã lỗi 404 sạch sẽ kèm thông điệp thông báo

