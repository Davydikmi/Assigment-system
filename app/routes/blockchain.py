import json
import hashlib
from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.config import config
from app.database import get_db
from app.dependencies import get_current_user, get_blockchain_service
from app.services import BlockchainService

router = APIRouter(tags=["blockchain"])
templates = Jinja2Templates(directory=config.TEMPLATES_FOLDER)


@router.get("/blockchain/explorer", response_class=HTMLResponse)
def blockchain_explorer(
    request: Request,
    current_user=Depends(get_current_user),
    blockchain_service: BlockchainService = Depends(get_blockchain_service),
):
    """Display blockchain explorer with all blocks"""
    blocks = blockchain_service.blockchain.get_all_blocks()
    block_list = []
    
    for block in blocks:
        action = block.data.get("action", "unknown") if isinstance(block.data, dict) else "unknown"
        block_list.append({
            "index": block.index,
            "timestamp": block.timestamp,
            "action": action,
            "hash": block.hash,
            "previous_hash": block.previous_hash,
        })
    
    return templates.TemplateResponse("blockchain/explorer.html", {
        "request": request,
        "blocks": block_list,
        "user": current_user,
    })


@router.get("/blockchain/blocks/{block_index}", response_class=HTMLResponse)
def block_details(
    request: Request,
    block_index: int,
    current_user=Depends(get_current_user),
    blockchain_service: BlockchainService = Depends(get_blockchain_service),
):
    """Display detailed view of a specific block"""
    block = blockchain_service.blockchain.get_block(block_index)
    if not block:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Block not found")
    
    block_data = block.to_dict()
    
    return templates.TemplateResponse("blockchain/block_details.html", {
        "request": request,
        "block": block_data,
        "block_json": json.dumps(block_data, indent=2),
        "user": current_user,
    })


@router.get("/blockchain/verify-chain", response_class=HTMLResponse)
def verify_chain_page(
    request: Request,
    current_user=Depends(get_current_user),
    blockchain_service: BlockchainService = Depends(get_blockchain_service),
):
    """Display blockchain verification page"""
    is_valid = blockchain_service.blockchain.is_chain_valid()
    block_count = len(blockchain_service.blockchain.get_all_blocks())
    
    return templates.TemplateResponse("blockchain/verify_chain.html", {
        "request": request,
        "is_valid": is_valid,
        "block_count": block_count,
        "user": current_user,
    })


@router.get("/blockchain/verify-file", response_class=HTMLResponse)
def verify_file_page(
    request: Request,
    current_user=Depends(get_current_user),
):
    """Display file verification page"""
    return templates.TemplateResponse("blockchain/verify_file.html", {
        "request": request,
        "user": current_user,
    })


@router.post("/blockchain/verify-file", response_class=HTMLResponse)
def verify_file_upload(
    request: Request,
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
    blockchain_service: BlockchainService = Depends(get_blockchain_service),
):
    """Verify uploaded file against blockchain"""
    try:
        # Read file and compute SHA256 hash
        file_content = file.file.read()
        file_hash = hashlib.sha256(file_content).hexdigest()
        
        # Search for matching blockchain records
        blocks = blockchain_service.blockchain.get_all_blocks()
        matching_records = []
        
        for block in blocks:
            if isinstance(block.data, dict):
                block_file_hash = block.data.get("file_hash")
                if block_file_hash and block_file_hash == file_hash:
                    matching_records.append({
                        "index": block.index,
                        "timestamp": block.timestamp,
                        "action": block.data.get("action", "unknown"),
                        "submission_id": block.data.get("submission_id"),
                        "student_id": block.data.get("student_id"),
                        "assignment_id": block.data.get("assignment_id"),
                        "version": block.data.get("version"),
                        "hash": block.hash,
                    })
        
        result = {
            "file_name": file.filename,
            "file_hash": file_hash,
            "found": len(matching_records) > 0,
            "matching_records": matching_records,
        }
        
        return templates.TemplateResponse("blockchain/verify_file.html", {
            "request": request,
            "result": result,
            "user": current_user,
        })
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
