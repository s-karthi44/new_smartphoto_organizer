import shutil
import os
import logging
from pathlib import Path
from app.core.database import log_operation

logger = logging.getLogger(__name__)

class Organizer:
    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run

    def organize_file(self, source_path: str, category: str, destination_root: str, ocr_text: str = "", embedding: list = None):
        """
        Moves or Copies the file to destination_root/category/filename
        """
        if not os.path.exists(source_path):
            logger.error(f"Source not found: {source_path}")
            return False

        file_name = os.path.basename(source_path)
        dest_dir = os.path.join(destination_root, category)
        dest_path = os.path.join(dest_dir, file_name)

        # Handle duplicate filenames in destination
        if os.path.exists(dest_path):
            base, ext = os.path.splitext(file_name)
            counter = 1
            while os.path.exists(dest_path):
                dest_path = os.path.join(dest_dir, f"{base}_{counter}{ext}")
                counter += 1

        try:
            if not self.dry_run:
                os.makedirs(dest_dir, exist_ok=True)
                shutil.move(source_path, dest_path)
                logger.info(f"Moved {source_path} -> {dest_path}")
                log_operation(source_path, dest_path, category, status="moved", ocr_text=ocr_text, embedding=embedding)
            else:
                logger.info(f"[DRY RUN] Would move {source_path} -> {dest_path}")
                log_operation(source_path, dest_path, category, status="dry_run", ocr_text=ocr_text, embedding=embedding)
            return True
        except Exception as e:
            logger.error(f"Failed to move file: {e}")
            log_operation(source_path, dest_path, category, status=f"error: {str(e)}")
            return False
