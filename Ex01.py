
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import Session, sessionmaker,declarative_base

app = FastAPI()

DATABASE_URL = "mysql+pymysql://root:12345@localhost:3306/connect_db"

engine = create_engine(DATABASE_URL)

SessionLocal =sessionmaker(bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class InventoryModel(Base):
    __tablename__ = "inventories"
    id = Column(Integer, primary_key=True)
    warehouse_code = Column(String(50), unique=True, nullable=False)
    location = Column(String(100), nullable=False)    
    
class InventoryCreate(BaseModel):
    warehouse_code: str
    location: str

@app.post("/inventories")
def create_inventory(inventory: InventoryCreate, db: Session = Depends(get_db)):
    exist_item = db.query(InventoryModel).filter(InventoryModel.warehouse_code == inventory.warehouse_code).first()
    
    if exist_item:
        raise HTTPException(status_code=400,detail="Không thể trùng mã vận đơn")
    
    new_item = InventoryModel(
        warehouse_code= inventory.warehouse_code, 
        location= inventory.location
    )
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    
    return {
        "message" : "Thêm thành công",
        "data" : new_item
    }
    
# Dữ liệu đầu vào:
# warehouse_code (str) 
# location (str) 
# Dữ liệu đầu ra:
# Thành công: Trả về object chứa id tự sinh, warehouse_code, và location
# Thất bại : Trả về mã lỗi 400 và thông báo