"""
Phần 1: Phân tích và thiết kế giải pháp

1. Phân tích bài toán

- Input API:
    code: str (path parameter)

- Output khi thành công:
    - Trả về thông tin mã giảm giá hợp lệ.
    - HTTP Status Code 200 OK.
    - Chỉ trả về:
        + code
        + discount_rate

- Output khi thất bại:
    - HTTP 404 Not Found nếu code không tồn tại.
    - HTTP 400 Bad Request nếu mã giảm giá đã hết hạn (is_active = False).

2. Đề xuất giải pháp

- Tìm mã giảm giá trong promo_codes_db theo code.
- Nếu không tồn tại → raise HTTPException 404.
- Nếu tồn tại nhưng is_active = False → raise HTTPException 400.
- Nếu hợp lệ → trả về dữ liệu và để response_model lọc dữ liệu theo PromoPublic.
- Sử dụng exception_handler để chuẩn hóa toàn bộ lỗi theo envelope thống nhất.
"""

from fastapi import FastAPI, status, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from datetime import datetime

app = FastAPI()

promo_codes_db = {
    "SUMMER25": {
        "code": "SUMMER25",
        "discount_rate": 0.15,
        "max_budget": 50000000,
        "is_active": True
    },
    "WELCOME50": {
        "code": "WELCOME50",
        "discount_rate": 0.50,
        "max_budget": 10000000,
        "is_active": False
    }
}


# Schema Public (chỉ trả về dữ liệu an toàn)
class PromoPublic(BaseModel):
    code: str
    discount_rate: float

# Envelope chuẩn hóa response lỗi
def build_error(status_code, message, path):
    return {
        "statusCode": status_code,
        "data": None,
        "erroer": True,
        "message": message,
        "timestamp": datetime.utcnow().isoformat(),
        "path": path
    }

# Exception handler global cho HTTPException
@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=build_error(
            status_code=exc.status_code,
            message=exc.detail,
            path=request.url.path
        )
    )

@app.get("/promos/{code}", response_model=PromoPublic)
def get_promo(code: str):
    promo = promo_codes_db.get(code)

    if promo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mã giảm giá không tồn tại"
        )

    if promo["is_active"] is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã giảm giá đã hết hạn sử dụng"
        )

    return promo