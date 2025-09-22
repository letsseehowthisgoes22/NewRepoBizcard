import os
import pytesseract
from google.cloud import vision
import google.auth
import cv2
import numpy as np

def _vision_client():
    # Relies on GOOGLE_APPLICATION_CREDENTIALS env var or default creds
    try:
        client = vision.ImageAnnotatorClient()
        return client
    except Exception as e:
        return None

def ocr_with_vision_then_tesseract(img):
    """
    img: OpenCV image (np.ndarray), preprocessed binary or grayscale
    Returns: (text, field_confidence_float_or_None)
    """
    text = ""
    conf = None

    # Try Vision first
    client = _vision_client()
    if client is not None:
        try:
            # encode image
            ok, buf = cv2.imencode(".png", img)
            content = buf.tobytes()
            image = vision.Image(content=content)
            response = client.document_text_detection(image=image)
            if response and response.full_text_annotation and response.full_text_annotation.text:
                text = response.full_text_annotation.text
                # crude confidence estimation from symbols
                total = 0.0; count = 0
                for page in response.full_text_annotation.pages:
                    for block in page.blocks:
                        for par in block.paragraphs:
                            for word in par.words:
                                for symbol in word.symbols:
                                    if symbol.confidence is not None:
                                        total += symbol.confidence; count += 1
                if count > 0:
                    conf = total / count
        except Exception as e:
            pass

    # Fallback or supplement with Tesseract
    if not text or (conf is not None and conf < 0.5):
        try:
            # If mac brew path differs, set: pytesseract.pytesseract.tesseract_cmd = "/opt/homebrew/bin/tesseract"
            t = pytesseract.image_to_string(img)
            if t and len(t) > len(text):
                text = t
                conf = None  # tess doesn't give a simple global conf here
        except Exception as e:
            pass

    return text, conf
