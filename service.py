"""
[EN]    CMS signature validation service — calls POST /solidsign/dsig/validation/verify-cms.
        Supports DETACHED CAdES validation by pairing each .p7s/.p7b/.p7m file with an
        original (unsigned) file loaded from SOLIDSIGN_BATCH_ORIGINAL_PATH.
[PT-BR] Serviço de validação de assinatura CMS — chama POST /solidsign/dsig/validation/verify-cms.
        Suporta validação CAdES DETACHED pareando cada arquivo .p7s/.p7b/.p7m com o
        arquivo original carregado de SOLIDSIGN_BATCH_ORIGINAL_PATH.
"""
import json, logging, os, time
from pathlib import Path
from typing import List, Optional, Tuple
import requests
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

# [EN]    Extensions considered as CMS signature containers
# [PT-BR] Extensões consideradas como contêineres de assinatura CMS
CMS_EXTENSIONS = ("*.p7s", "*.p7b", "*.p7m")


class ValidationService:
    def __init__(self):
        self.base_url = os.getenv("SOLIDSIGN_API_BASE_URL", "").rstrip("/")
        self.authorization = os.getenv("SOLIDSIGN_API_AUTHORIZATION", "")
        self.original_path = os.getenv("SOLIDSIGN_BATCH_ORIGINAL_PATH", "").strip()

    def validate_batch(self, input_path: str, output_path: str) -> Optional[str]:
        """
        [EN]    Validates all CMS files (.p7s, .p7b, .p7m) in input_path and saves the
                JSON report to output_path.
                If SOLIDSIGN_BATCH_ORIGINAL_PATH is set, attempts to attach the matching
                original file as originalFile[i] for each CMS document (DETACHED CAdES).
        [PT-BR] Valida todos os arquivos CMS (.p7s, .p7b, .p7m) em input_path e salva
                o relatório JSON em output_path.
                Se SOLIDSIGN_BATCH_ORIGINAL_PATH estiver definido, tenta anexar o arquivo
                original correspondente como originalFile[i] para cada documento (CAdES DETACHED).
        """
        folder = Path(input_path)
        files_list: List[Path] = []
        for pattern in CMS_EXTENSIONS:
            files_list.extend(folder.glob(pattern))

        if not files_list:
            logger.warning("No .p7s/.p7b/.p7m files found in %s", input_path)
            return None

        logger.info("Validating %d file(s).", len(files_list))
        api_url = self.base_url + "/solidsign/dsig/validation/verify-cms"
        headers = {"Authorization": self.authorization}

        original_folder = Path(self.original_path) if self.original_path else None

        opened = []
        files_dict: dict = {}
        try:
            for i, f in enumerate(files_list):
                fh = open(f, "rb")
                opened.append(fh)
                files_dict[f"document[{i}]"] = (f.name, fh, "application/octet-stream")

                # [EN]    Attach original file for DETACHED CAdES if the folder is configured
                # [PT-BR] Anexa arquivo original para CAdES DETACHED se a pasta estiver configurada
                if original_folder and original_folder.is_dir():
                    # [EN]    Strip the CMS extension to find the original file name
                    # [PT-BR] Remove a extensão CMS para encontrar o nome do arquivo original
                    stem = f.stem
                    matches = list(original_folder.glob(stem + ".*"))
                    # [EN]    Exclude any CMS files that might also exist in the original folder
                    # [PT-BR] Exclui arquivos CMS que possam existir também na pasta de originais
                    matches = [m for m in matches if m.suffix.lower() not in (".p7s", ".p7b", ".p7m")]
                    if matches:
                        orig_fh = open(matches[0], "rb")
                        opened.append(orig_fh)
                        files_dict[f"originalFile[{i}]"] = (matches[0].name, orig_fh, "application/octet-stream")
                        logger.info("Attached original file for document[%d]: %s", i, matches[0].name)
                    else:
                        logger.warning("No original file found for document[%d] (%s) in %s", i, f.name, original_folder)

            resp = requests.post(api_url, headers=headers, files=files_dict, timeout=120)
            resp.raise_for_status()

            report = resp.json()
            Path(output_path).mkdir(parents=True, exist_ok=True)
            out_path = str(Path(output_path) / f"validation_report_{int(time.time() * 1000)}.json")
            with open(out_path, "w", encoding="utf-8") as out:
                json.dump(report, out, ensure_ascii=False, indent=2)

            logger.info("Validation complete. Report saved to %s", out_path)
            return out_path
        except requests.HTTPError as e:
            logger.error("SolidSign API error %s: %s", e.response.status_code, e.response.text)
        except Exception as e:
            logger.error("Unexpected error: %s", e)
        finally:
            for fh in opened:
                fh.close()
        return None

    def validate_form(
        self,
        documents: List[Tuple[bytes, str]],
        authorization: str,
        base_url: str,
        original_files: Optional[List[Tuple[bytes, str]]] = None,
    ) -> Optional[dict]:
        """
        [EN]    Validates CMS bytes received from a form upload. Returns the report dict.
                Pass original_files to enable DETACHED CAdES validation — each entry is
                paired by index with the corresponding document entry.
                Response shape: { documentCount, documentValidations: [...] }
        [PT-BR] Valida bytes de CMS recebidos via upload. Retorna o dict do relatório.
                Passe original_files para habilitar validação CAdES DETACHED — cada entrada
                é pareada por índice com o documento correspondente.
                Estrutura da resposta: { documentCount, documentValidations: [...] }
        """
        api_url = base_url.rstrip("/") + "/solidsign/dsig/validation/verify-cms"
        headers = {"Authorization": authorization}
        files_dict: dict = {}

        for i, (content, name) in enumerate(documents):
            files_dict[f"document[{i}]"] = (name, content, "application/octet-stream")

        if original_files:
            for i, (content, name) in enumerate(original_files):
                files_dict[f"originalFile[{i}]"] = (name, content, "application/octet-stream")

        try:
            resp = requests.post(api_url, headers=headers, files=files_dict, timeout=120)
            resp.raise_for_status()
            return resp.json()
        except requests.HTTPError as e:
            logger.error("SolidSign API error %s: %s", e.response.status_code, e.response.text)
        except Exception as e:
            logger.error("Unexpected error: %s", e)
        return None
