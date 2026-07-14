"""
[EN]    CMS signature validation example — SolidSign API.
        Supports DETACHED CAdES validation by providing original files alongside
        the CMS signature containers.
        Start : uvicorn main:app --port 9095 --reload
        Batch : POST http://localhost:9095/api/cms/validate/batch
        Form  : POST http://localhost:9095/api/cms/validate/form

[PT-BR] Exemplo de validação de assinatura CMS — API SolidSign.
        Suporta validação CAdES DETACHED fornecendo arquivos originais junto
        aos contêineres de assinatura CMS.
        Iniciar : uvicorn main:app --port 9095 --reload
        Batch   : POST http://localhost:9095/api/cms/validate/batch
        Form    : POST http://localhost:9095/api/cms/validate/form
"""
import logging, os
from pathlib import Path
from typing import List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import JSONResponse

from service import ValidationService

load_dotenv()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title="SolidSign — CMS Validation Example")
service = ValidationService()


@app.post("/api/cms/validate/batch")
async def validate_batch():
    """
    [EN]    Scans the configured input folder for CMS files (.p7s, .p7b, .p7m) and
            validates them. If SOLIDSIGN_BATCH_ORIGINAL_PATH is set, pairs each CMS
            file with its original counterpart for DETACHED CAdES validation.
            Reads SOLIDSIGN_BATCH_INPUT_PATH, SOLIDSIGN_BATCH_OUTPUT_PATH, and
            SOLIDSIGN_BATCH_ORIGINAL_PATH from .env.
    [PT-BR] Escaneia a pasta configurada por arquivos CMS (.p7s, .p7b, .p7m) e os
            valida. Se SOLIDSIGN_BATCH_ORIGINAL_PATH estiver definido, pareia cada
            arquivo CMS com seu original para validação CAdES DETACHED.
            Lê SOLIDSIGN_BATCH_INPUT_PATH, SOLIDSIGN_BATCH_OUTPUT_PATH e
            SOLIDSIGN_BATCH_ORIGINAL_PATH do .env.
    """
    input_path = os.getenv("SOLIDSIGN_BATCH_INPUT_PATH", "")
    output_path = os.getenv("SOLIDSIGN_BATCH_OUTPUT_PATH", "")
    if not Path(input_path).is_dir():
        return JSONResponse({"error": f"Invalid input path: {input_path}"}, status_code=400)
    result_path = service.validate_batch(input_path, output_path)
    if result_path:
        return {"message": f"Validation complete! Report saved to: {result_path}"}
    return JSONResponse({"error": "Validation failed. Check logs."}, status_code=500)


@app.post("/api/cms/validate/form")
async def validate_form(
    document: List[UploadFile] = File(...),
    authorization: str = Form(...),
    baseUrl: str = Form(...),
    original_file: Optional[List[UploadFile]] = File(default=None),
):
    """
    [EN]    Validates CMS files sent as multipart form data.
            Returns the JSON validation report directly.
            Form fields:
              - document      : one or more CMS files (.p7s, .p7b, .p7m)
              - authorization : Bearer token (e.g. "Bearer eyJ...")
              - baseUrl       : SolidSign API base URL (e.g. "http://localhost:8080")
              - original_file : (optional) original files for DETACHED CAdES validation,
                                paired by index with each document entry
    [PT-BR] Valida arquivos CMS enviados via multipart form.
            Retorna o relatório JSON de validação diretamente.
            Campos do formulário:
              - document      : um ou mais arquivos CMS (.p7s, .p7b, .p7m)
              - authorization : token Bearer (ex: "Bearer eyJ...")
              - baseUrl       : URL base da API SolidSign (ex: "http://localhost:8080")
              - original_file : (opcional) arquivos originais para validação CAdES DETACHED,
                                pareados por índice com cada entrada de documento
    """
    docs = [(await d.read(), d.filename) for d in document]
    originals = None
    if original_file:
        originals = [(await f.read(), f.filename) for f in original_file]

    report = service.validate_form(docs, authorization, baseUrl, original_files=originals)
    if report is not None:
        return report
    return JSONResponse({"error": "Validation failed. Check logs."}, status_code=500)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9095)
