from doctr.models import ocr_predictor

# Load Doctr OCR model only once, and force it to CPU
doctr_model = ocr_predictor(pretrained=True)
doctr_model = doctr_model.to("cpu")
