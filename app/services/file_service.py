import hashlib
import os
import uuid
from fastapi import UploadFile
from app.config import config


class FileService:
    ALLOWED_EXTENSIONS = {"pdf", "doc", "docx", "txt", "zip", "png", "jpg"}

    @staticmethod
    def _normalize_extension(file_name: str) -> str:
        _, ext = os.path.splitext(file_name)
        return ext.lower()

    @staticmethod
    def is_allowed_file(file_name: str) -> bool:
        ext = FileService._normalize_extension(file_name).lstrip(".")
        return ext in FileService.ALLOWED_EXTENSIONS

    @staticmethod
    def validate_upload(file: UploadFile) -> int:
        if not FileService.is_allowed_file(file.filename):
            raise ValueError(
                f"Unsupported file extension. Allowed extensions: {', '.join(sorted(FileService.ALLOWED_EXTENSIONS))}"
            )

        file.file.seek(0, os.SEEK_END)
        file_size = file.file.tell()
        file.file.seek(0)

        if file_size > config.MAX_UPLOAD_SIZE:
            raise ValueError(
                f"File size exceeds maximum allowed size of {config.MAX_UPLOAD_SIZE} bytes"
            )

        return file_size

    @staticmethod
    def save_upload_file(file: UploadFile, student_id: int):
        if not FileService.is_allowed_file(file.filename):
            raise ValueError(
                f"Unsupported file extension. Allowed extensions: {', '.join(sorted(FileService.ALLOWED_EXTENSIONS))}"
            )

        original_filename = file.filename
        extension = FileService._normalize_extension(original_filename)
        unique_filename = f"{uuid.uuid4().hex}{extension}"
        student_folder = os.path.join(config.UPLOAD_FOLDER, str(student_id))
        os.makedirs(student_folder, exist_ok=True)

        saved_path = os.path.join(student_folder, unique_filename)
        sha256 = hashlib.sha256()

        with open(saved_path, "wb") as buffer:
            while chunk := file.file.read(8192):
                buffer.write(chunk)
                sha256.update(chunk)

        file.file.seek(0)
        file_size = os.path.getsize(saved_path)
        file_hash = sha256.hexdigest()

        return original_filename, saved_path, file_hash, file_size

    @staticmethod
    def delete_file(file_path: str) -> bool:
        if os.path.exists(file_path) and os.path.isfile(file_path):
            os.remove(file_path)
            return True
        return False
