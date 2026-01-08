import torch
from PIL import Image
import easyocr
import numpy as np
import logging
import os
import time
from transformers import CLIPProcessor, CLIPModel

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SmartAnalyzer:
    def __init__(self):
        self.device = torch.device("cpu") # Force CPU for offline/low-resource compliance
        
        logger.info("Loading CLIP model (this may take a while on first run)...")
        # We use the standard OpenAI CLIP model. 
        # On first run, this will download ~600MB model to cache.
        self.model_name = "openai/clip-vit-base-patch32"
        try:
            self.processor = CLIPProcessor.from_pretrained(self.model_name)
            self.model = CLIPModel.from_pretrained(self.model_name)
        except Exception as e:
            logger.error(f"Failed to load CLIP model: {e}")
            logger.error("Ensure internet connection is available for first run or models are cached.")
            # Fallback or re-raise
            raise e
            
        self.ocr_reader = self._load_ocr()
        
        # Classification prompts
        self.prompts = ["a photo of a human person", "a photo of scenery or nature", "a document or paper with text", "a digital screenshot"]
        self.categories = ["Human", "Scenery", "Documents", "Screenshots"]
        
        # Sub-classification prompts for screenshots
        self.screenshot_prompts = ["a screenshot of a text document", "a screenshot of an application or game or interface"]
        self.screenshot_categories = ["Documents", "General"]

    def _load_ocr(self):
        logger.info("Loading EasyOCR...")
        return easyocr.Reader(['en'], gpu=False)

    def _get_clip_probs(self, img, text_prompts):
        inputs = self.processor(text=text_prompts, images=img, return_tensors="pt", padding=True)
        with torch.no_grad():
            outputs = self.model(**inputs)
        logits_per_image = outputs.logits_per_image 
        probs = logits_per_image.softmax(dim=1)
        return probs.detach().numpy()[0]

    def analyze_image(self, img_path):
        try:
            img = Image.open(img_path).convert('RGB')
        except Exception as e:
            logger.error(f"Failed to open {img_path}: {e}")
            return "Corrupted"

        # 1. Primary Classification
        probs = self._get_clip_probs(img, self.prompts)
        top_idx = probs.argmax()
        category = self.categories[top_idx]
        conf = probs[top_idx]
        
        logger.info(f"File: {os.path.basename(img_path)} | Classified as: {category} ({conf:.2f})")

        # 2. Refinement
        if category == "Screenshots":
            # Sub-classify: Document Screenshot vs General
            # Combination of CLIP + OCR
            
            # check OCR text density
            text_len = 0
            try:
                # Fast OCR check (detail=0 returns list of strings)
                result = self.ocr_reader.readtext(np.array(img), detail=0)
                text_content = " ".join(result)
                text_len = len(text_content)
            except Exception as e:
                logger.warning(f"OCR failed during refinement: {e}")
            
            # Check CLIP sub-prompts
            sub_probs = self._get_clip_probs(img, self.screenshot_prompts)
            sub_idx = sub_probs.argmax() # 0 = Doc, 1 = General
            
            # Logic: If CLIP says document OR (OCR finds a lot of text) -> Document Screenshot
            is_clip_doc = (sub_idx == 0)
            is_ocr_doc = (text_len > 100) # Threshold for "document-like" text
            
            if is_clip_doc or is_ocr_doc:
                # User wants "separate screenshots like documents and screenshots"
                # We will put them in Screenshots/Documents
                return "Screenshots/Documents"
            else:
                return "Screenshots/General"
                
        return category

# Singleton instance
analyzer = SmartAnalyzer()
