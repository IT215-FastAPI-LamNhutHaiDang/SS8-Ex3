from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

desks = [
    {"id": 1, "desk_number": "DSK-A-01", "zone": "Zone A - Quiet Space", "price_per_day": 150000.0, "status": "AVAILABLE"},
    {"id": 2, "desk_number": "DSK-B-02", "zone": "Zone B - Creative", "price_per_day": 200000.0, "status": "AVAILABLE"},
    {"id": 3, "desk_number": "DSK-C-03", "zone": "Zone C - Panoramic", "price_per_day": 250000.0, "status": "MAINTENANCE"}
]

bookings = [
    {
        "id": 1,
        "desk_id": 1,
        "customer_name": "Nguyen Van A",
        "booking_date": "2026-07-01",
        "payment_status": "PAID"
    }
]

class DeskInput(BaseModel):
    desk_number: str
    zone: str
    price_per_day: float
    status: str

class BookingInput(BaseModel):
    desk_id: int
    customer_name: str
    booking_date: str
    payment_status: str

@app.post("/desks", status_code=201)
def add_desk(data: DeskInput):
    if any(d['desk_number'] == data.desk_number for d in desks):
        raise HTTPException(status_code=400, detail="Desk number đã tồn tại")
    if data.price_per_day <= 0:
        raise HTTPException(status_code=400, detail="Giá thuê phải lớn hơn 0")
    if data.status not in ["AVAILABLE", "UNAVAILABLE", "MAINTENANCE"]:
        raise HTTPException(status_code=400, detail="Trạng thái không hợp lệ")

    new_desk = {
        "id": max([d["id"] for d in desks], default=0) + 1,
        "desk_number": data.desk_number,
        "zone": data.zone,
        "price_per_day": data.price_per_day,
        "status": data.status
    }
    desks.append(new_desk)
    return new_desk

@app.get("/desks")
def get_desks(zone_keyword: str = "", max_price: Optional[float] = None, status: Optional[str] = None):
    result = desks
    
    if zone_keyword:
        result = [d for d in result if zone_keyword.lower() in d['zone'].lower()]
    if max_price is not None:
        result = [d for d in result if d['price_per_day'] <= max_price]
    if status:
        result = [d for d in result if d['status'] == status]
        
    return result

@app.get("/desks/{desk_id}")
def get_desk_by_id(desk_id: int):
    desk = next((d for d in desks if d['id'] == desk_id), None)
    if not desk:
        raise HTTPException(status_code=404, detail="Desk not found")
    return desk

@app.put("/desks/{desk_id}")
def update_desk(desk_id: int, data: DeskInput):
    desk = next((d for d in desks if d['id'] == desk_id), None)
    if not desk:
        raise HTTPException(status_code=404, detail="Desk not found")

    if data.desk_number != desk['desk_number'] and any(d['desk_number'] == data.desk_number for d in desks):
        raise HTTPException(status_code=400, detail="Desk number đã tồn tại")
    if data.price_per_day <= 0:
        raise HTTPException(status_code=400, detail="Giá thuê phải lớn hơn 0")
    if data.status not in ["AVAILABLE", "UNAVAILABLE", "MAINTENANCE"]:
        raise HTTPException(status_code=400, detail="Trạng thái không hợp lệ")

    desk.update({
        "desk_number": data.desk_number,
        "zone": data.zone,
        "price_per_day": data.price_per_day,
        "status": data.status
    })
    return desk

@app.delete("/desks/{desk_id}")
def delete_desk(desk_id: int):
    global desks
    desk = next((d for d in desks if d['id'] == desk_id), None)
    if not desk:
        raise HTTPException(status_code=404, detail="Desk not found")

    desks = [d for d in desks if d['id'] != desk_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@app.post("/bookings", status_code=201)
def add_booking(data: BookingInput):
    desk = next((d for d in desks if d['id'] == data.desk_id), None)
    
    if not desk:
        raise HTTPException(status_code=400, detail="Desk ID không tồn tại")
    if desk['status'] != "AVAILABLE":
        raise HTTPException(status_code=400, detail="Bàn làm việc không ở trạng thái AVAILABLE")
    
    if any(b['desk_id'] == data.desk_id and b['booking_date'] == data.booking_date for b in bookings):
        raise HTTPException(status_code=400, detail="Vị trí này đã có người đặt trong ngày")
    
    if data.payment_status not in ["PENDING", "PAID", "CANCELLED"]:
        raise HTTPException(status_code=400, detail="Trạng thái thanh toán không hợp lệ")

    new_booking = {
        "id": max([b["id"] for b in bookings], default=0) + 1,
        "desk_id": data.desk_id,
        "customer_name": data.customer_name,
        "booking_date": data.booking_date,
        "payment_status": data.payment_status
    }
    bookings.append(new_booking)
    return new_booking

@app.get("/bookings")
def get_bookings():
    return bookings