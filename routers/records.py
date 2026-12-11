from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from auth import verify_token
from schemas import RecordCreate, RecordResponse
import database

router = APIRouter(
    prefix="/records",
    tags=["Records"],
    dependencies=[Depends(verify_token)],
)


@router.post("", response_model=RecordResponse, status_code=status.HTTP_201_CREATED)
async def create_record(record: RecordCreate) -> dict[str, Any]:
    return await database.insert_record(record)


@router.get("", response_model=list[RecordResponse], status_code=status.HTTP_200_OK)
async def list_records() -> list[dict[str, Any]]:
    return await database.fetch_all_records()


@router.get("/{record_id}", response_model=RecordResponse, status_code=status.HTTP_200_OK)
async def get_record(record_id: int) -> dict[str, Any]:
    record = await database.fetch_record_by_id(record_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Record with id {record_id} not found",
        )
    return record


@router.delete("/{record_id}", status_code=status.HTTP_200_OK)
async def delete_record(record_id: int) -> dict[str, str]:
    deleted = await database.delete_record_by_id(record_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Record with id {record_id} not found",
        )
    return {"detail": f"Record {record_id} deleted successfully"}