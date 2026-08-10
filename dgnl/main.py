from fastapi import FastAPI, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

import database
import models
import crud
import schemas

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Restaurant Management API")

def create_response(status_code: int, message: str, data=None, error=None):
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "error": error,
            "message": message,
            "data": data,
        },
    )
@app.get("/dishes/", status_code=status.HTTP_200_OK)
def read_dishes(db: Session = Depends(database.get_db)):
    dishes = crud.get_all_dishes(db)

    dishes_data = [
        {
            "id": dish.id,
            "name": dish.name,
            "price": dish.price,
            "category": (
                {"id": dish.category.id, "name": dish.category.name}
                if dish.category
                else None
            ),
        }
        for dish in dishes
    ]

    return create_response(
        status_code=status.HTTP_200_OK,
        error=None,
        message="Lấy danh sách món ăn thành công",
        data=dishes_data,
    )
@app.put("/dishes/{dish_id}")
def update_dish(
    dish_id: int,
    dish_in: schemas.DishUpdate,
    db: Session = Depends(database.get_db),
):
    db_dish = crud.get_dish_by_id(db, dish_id)
    if not db_dish:
        return create_response(
            status_code=status.HTTP_404_NOT_FOUND,
            error="Not Found",
            message="Món ăn không tồn tại",
            data=None,
        )

    category = crud.get_category_by_id(db, dish_in.category_id)
    if not category:
        return create_response(
            status_code=status.HTTP_404_NOT_FOUND,
            error="Not Found",
            message="Danh mục không tồn tại",
            data=None,
        )

    existing_dish = crud.get_dish_by_name(db, dish_in.name)
    if existing_dish and existing_dish.id != dish_id:
        return create_response(
            status_code=status.HTTP_400_BAD_REQUEST,
            error="Bad Request",
            message="Tên món ăn đã tồn tại",
            data=None,
        )

    updated_dish = crud.update_dish(db, db_dish, dish_in)

    data_res = {
        "id": updated_dish.id,
        "name": updated_dish.name,
        "price": updated_dish.price,
        "category": (
            {
                "id": updated_dish.category.id,
                "name": updated_dish.category.name,
            }
            if updated_dish.category
            else None
        ),
    }

    return create_response(
        status_code=status.HTTP_200_OK,
        error=None,
        message="Cập nhật thông tin món ăn thành công",
        data=data_res,
    )

@app.delete("/dishes/{dish_id}")
def delete_dish(dish_id: int, db: Session = Depends(database.get_db)):
    db_dish = crud.get_dish_by_id(db, dish_id)
    if not db_dish:
        return create_response(
            status_code=status.HTTP_404_NOT_FOUND,
            error="Not Found",
            message="Món ăn không tồn tại",
            data=None,
        )
    crud.delete_dish(db, db_dish)

    return create_response(
        status_code=status.HTTP_200_OK,
        error=None,
        message="Xóa món ăn thành công",
        data=None,
    )