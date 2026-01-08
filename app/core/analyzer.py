import torch
from PIL import Image
import easyocr
import numpy as np
import logging
import os
import time
from transformers import CLIPProcessor, CLIPModel

# ... existing imports ...
from app.core.doc_classifier import DocumentClassifier

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SmartAnalyzer:
    def __init__(self):
        self.device = torch.device("cpu") # Force CPU for offline/low-resource compliance
        
        logger.info("Loading High-Performance CLIP model (Large)...")
        # UPGRADE: Using Large model for better accuracy as requested
        self.model_name = "openai/clip-vit-large-patch14"
        try:
            self.processor = CLIPProcessor.from_pretrained(self.model_name)
            self.model = CLIPModel.from_pretrained(self.model_name)
        except Exception as e:
            logger.error(f"Failed to load CLIP model: {e}")
            raise e
            
        self.ocr_reader = self._load_ocr()
        self.doc_classifier = DocumentClassifier()
        
        # LEVEL 1: Broad Classification
        self.l1_prompts = ["a digital screenshot or computer screen", "a real world camera photo"]
        self.l1_categories = ["Screenshot", "Photo"]
        
        # LEVEL 2A: Screenshot Sub-types
        self.l2_screen_prompts = ["a text heavy document or pdf", "a gui interface or application or chat"]
        
        # LEVEL 2B: Real Photo Sub-types
        self.l2_photo_prompts = ["a paper document or letter", "a person or selfie", "nature scenery or landscape"]
        self.l2_photo_categories = ["Documents", "Human", "Scenery"]

    def _load_ocr(self):
        logger.info("Loading EasyOCR...")
        # Reduce memory usage if possible, but 'quantize' option is for detection usually.
        # We stick to standard CPU.
        return easyocr.Reader(['en'], gpu=False)

    def _get_clip_features(self, img, text_prompts):
        inputs = self.processor(text=text_prompts, images=img, return_tensors="pt", padding=True)
        with torch.no_grad():
            outputs = self.model(**inputs)
        
        # PROBS from Logits
        logits_per_image = outputs.logits_per_image 
        probs = logits_per_image.softmax(dim=1)
        
        # EMBEDDING (Normalized)
        image_embeds = outputs.image_embeds
        image_embeds = image_embeds / image_embeds.norm(p=2, dim=-1, keepdim=True)
        
        return probs.detach().numpy()[0], image_embeds.detach().numpy()[0].tolist()

    def get_text_embedding(self, text):
        inputs = self.processor(text=[text], return_tensors="pt", padding=True)
        with torch.no_grad():
            text_embeds = self.model.get_text_features(**inputs)
        
        # Normalize
        text_embeds = text_embeds / text_embeds.norm(p=2, dim=-1, keepdim=True)
        return text_embeds.detach().numpy()[0].tolist()

    def _extract_text(self, img):
        try:
            # detail=0 returns a list of strings
            result = self.ocr_reader.readtext(np.array(img), detail=0)
            return " ".join(result)
        except Exception as e:
            logger.warning(f"OCR failed: {e}")
            return ""

    def analyze_image(self, img_path):
        result = {
            "category": "Unclassified",
            "confidence": 0.0,
            "ocr_text": "",
            "embedding": None
        }

        try:
            img = Image.open(img_path).convert('RGB')
        except Exception as e:
            logger.error(f"Failed to open {img_path}: {e}")
            result["category"] = "Corrupted"
            return result

        # --- STEP 1: Screenshot vs Photo ---
        l1_probs, embedding = self._get_clip_features(img, self.l1_prompts)
        result["embedding"] = embedding
        
        l1_idx = l1_probs.argmax()
        base_type = self.l1_categories[l1_idx] # "Screenshot" or "Photo"
        
        final_category = base_type
        ocr_text = ""

        # --- STEP 2: Drill Down ---
        if base_type == "Screenshot":
            # Check: Document Screenshot vs General UI
            ocr_text = self._extract_text(img)
            result["ocr_text"] = ocr_text
            
            l2_probs, _ = self._get_clip_features(img, self.l2_screen_prompts)
            is_clip_doc = (l2_probs.argmax() == 0) # 0 = text document
            is_ocr_doc = (len(ocr_text) > 50)      # Has significant text
            
            if is_clip_doc or is_ocr_doc:
                # Document Screenshot -> Classify Content
                doc_type = self.doc_classifier.classify(ocr_text)
                final_category = f"Screenshots/Documents/{doc_type}"
            else:
                final_category = "Screenshots/General"

        else: # Real Photo
            l2_probs, _ = self._get_clip_features(img, self.l2_photo_prompts)
            l2_idx = l2_probs.argmax()
            subtype = self.l2_photo_categories[l2_idx] # Documents, Human, Scenery
            
            if subtype == "Documents":
                ocr_text = self._extract_text(img)
                result["ocr_text"] = ocr_text
                doc_type = self.doc_classifier.classify(ocr_text)
                final_category = f"Documents/{doc_type}"
            else:
                final_category = subtype

        # Confidence (using L1 for simplicity)
        result["confidence"] = float(l1_probs[l1_idx])
        result["category"] = final_category
        
        logger.info(f"File: {os.path.basename(img_path)} | Classified as: {final_category}")
        return result

# Singleton instance
analyzer = SmartAnalyzer()
