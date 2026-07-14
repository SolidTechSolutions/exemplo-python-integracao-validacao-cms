# 🇧🇷 SolidSign API - Exemplo de Validação de Assinatura CMS (CAdES)

Este projeto demonstra a integração com a **SolidSign API** para validar assinaturas digitais CAdES (CMS — `.p7s`, `.p7b`, `.p7m`), retornando um relatório de validação detalhado. Suporta dois modos: **batch** (pasta local) e **form** (upload HTTP), além de assinaturas **DETACHED** (com o arquivo original separado).

## Estrutura do Projeto

* **main.py:** Aplicação FastAPI que expõe `/batch` e `/form`. No `/form`, aceita o campo opcional `original_file` para validação DETACHED.
* **service.py:** Orquestra `POST /solidsign/dsig/validation/verify-cms`, montando `document[i]` e, quando aplicável, `originalFile[i]` alinhado por índice.

## Configuração (.env)

| Atributo | Descrição | Exemplo / Valor |
| :--- | :--- | :--- |
| `SOLIDSIGN_API_BASE_URL` | URL base da SolidSign API (sem o caminho). | `https://solidsign.com.br` |
| `SOLIDSIGN_API_AUTHORIZATION` | Token JWT de autorização (Bearer). | `Bearer eyJhbGciOiJIUzI1...` |
| `SOLIDSIGN_BATCH_INPUT_PATH` | Pasta local com os arquivos CMS a validar (modo batch). | `C:/signed_cms` |
| `SOLIDSIGN_BATCH_ORIGINAL_PATH` *(opcional)* | Pasta com os arquivos originais para validação **DETACHED** (mesmo nome-base). | `C:/original_files` |
| `SOLIDSIGN_BATCH_OUTPUT_PATH` | Pasta onde o relatório JSON de validação será salvo. | `C:/validation_results` |

## Endpoints

| Método | Rota | Descrição |
| :--- | :--- | :--- |
| `POST` | `/api/cms/validate/batch` | Valida os CMS da pasta de entrada; anexa originais de `ORIGINAL_PATH` se configurado. |
| `POST` | `/api/cms/validate/form` | Valida CMS via `multipart` (campo `document`; `original_file` opcional para DETACHED). |

## Stack
1. Python 3.9+
2. FastAPI + Uvicorn
3. requests (cliente HTTP)
4. python-dotenv + python-multipart

## Como Executar

1. **Configurar:** `cp .env.example .env` e ajuste as variáveis.
2. **Instalar:** `pip install -r requirements.txt`
3. **Iniciar:** `uvicorn main:app --port 9095 --reload`
4. **Testar (batch):** `curl -X POST http://localhost:9095/api/cms/validate/batch`
5. **Testar (form, DETACHED):** `curl -X POST http://localhost:9095/api/cms/validate/form -F "document=@/caminho/assinatura.p7s" -F "original_file=@/caminho/original.pdf" -F "authorization=Bearer eyJ..." -F "baseUrl=https://solidsign.com.br"`

## Resposta

O relatório contém `documentCount` e `documentValidations[]` com `globalIndication`, quantidade de assinaturas e detalhes de cada uma (tipo, padrão, perfil, integridade, validade do certificado, carimbos de tempo).

## Tratamento de Erros
O serviço captura erros **HTTP** da SolidSign e registra o corpo detalhado via `logging`. Para CAdES DETACHED, cada `original_file` deve corresponder ao `document` de mesmo índice.

---

# 🇬🇧 SolidSign API - CMS Signature Validation Example (CAdES)

This project demonstrates the integration with the **SolidSign API** to validate CAdES digital signatures (CMS — `.p7s`, `.p7b`, `.p7m`), returning a detailed validation report. It supports two modes: **batch** (local folder) and **form** (HTTP upload), plus **DETACHED** signatures (with the original file separate).

## Project Structure

* **main.py:** FastAPI application exposing `/batch` and `/form`. The `/form` endpoint accepts the optional `original_file` field for DETACHED validation.
* **service.py:** Orchestrates `POST /solidsign/dsig/validation/verify-cms`, building `document[i]` and, when applicable, `originalFile[i]` aligned by index.

## Configuration (.env)

| Attribute | Description | Example / Value |
| :--- | :--- | :--- |
| `SOLIDSIGN_API_BASE_URL` | Base URL of the SolidSign API (without path). | `https://solidsign.com.br` |
| `SOLIDSIGN_API_AUTHORIZATION` | Authorization JWT Token (Bearer). | `Bearer eyJhbGciOiJIUzI1...` |
| `SOLIDSIGN_BATCH_INPUT_PATH` | Local folder with CMS files to validate (batch mode). | `C:/signed_cms` |
| `SOLIDSIGN_BATCH_ORIGINAL_PATH` *(optional)* | Folder with the original files for **DETACHED** validation (same base name). | `C:/original_files` |
| `SOLIDSIGN_BATCH_OUTPUT_PATH` | Local folder where the JSON validation report will be saved. | `C:/validation_results` |

## Endpoints

| Method | Route | Description |
| :--- | :--- | :--- |
| `POST` | `/api/cms/validate/batch` | Validates CMS files in the input folder; attaches originals from `ORIGINAL_PATH` if configured. |
| `POST` | `/api/cms/validate/form` | Validates CMS via `multipart` (field `document`; optional `original_file` for DETACHED). |

## Stack
1. Python 3.9+
2. FastAPI + Uvicorn
3. requests (HTTP client)
4. python-dotenv + python-multipart

## How to Run

1. **Configure:** `cp .env.example .env` and set the variables.
2. **Install:** `pip install -r requirements.txt`
3. **Start:** `uvicorn main:app --port 9095 --reload`
4. **Test (batch):** `curl -X POST http://localhost:9095/api/cms/validate/batch`
5. **Test (form, DETACHED):** `curl -X POST http://localhost:9095/api/cms/validate/form -F "document=@/path/signature.p7s" -F "original_file=@/path/original.pdf" -F "authorization=Bearer eyJ..." -F "baseUrl=https://solidsign.com.br"`

## Response

The report contains `documentCount` and `documentValidations[]` with `globalIndication`, the signature count, and the details of each one (type, standard, profile, integrity, certificate validity, timestamps).

## Error Handling
The service catches SolidSign **HTTP** errors and logs the detailed body via `logging`. For DETACHED CAdES, each `original_file` must match the `document` at the same index.

---

# 🇪🇸 SolidSign API - Ejemplo de Validación de Firma CMS (CAdES)

Este proyecto demuestra la integración con la **SolidSign API** para validar firmas digitales CAdES (CMS — `.p7s`, `.p7b`, `.p7m`), devolviendo un informe de validación detallado. Admite dos modos: **batch** (carpeta local) y **form** (carga HTTP), además de firmas **DETACHED** (con el archivo original por separado).

## Estructura del Proyecto

* **main.py:** Aplicación FastAPI que expone `/batch` y `/form`. El endpoint `/form` acepta el campo opcional `original_file` para validación DETACHED.
* **service.py:** Orquesta `POST /solidsign/dsig/validation/verify-cms`, armando `document[i]` y, cuando aplica, `originalFile[i]` alineado por índice.

## Configuración (.env)

| Atributo | Descripción | Ejemplo / Valor |
| :--- | :--- | :--- |
| `SOLIDSIGN_API_BASE_URL` | URL base de la SolidSign API (sin la ruta). | `https://solidsign.com.br` |
| `SOLIDSIGN_API_AUTHORIZATION` | Token JWT de autorización (Bearer). | `Bearer eyJhbGciOiJIUzI1...` |
| `SOLIDSIGN_BATCH_INPUT_PATH` | Carpeta local con los archivos CMS a validar (modo batch). | `C:/signed_cms` |
| `SOLIDSIGN_BATCH_ORIGINAL_PATH` *(opcional)* | Carpeta con los archivos originales para validación **DETACHED** (mismo nombre base). | `C:/original_files` |
| `SOLIDSIGN_BATCH_OUTPUT_PATH` | Carpeta donde se guardará el informe JSON de validación. | `C:/validation_results` |

## Endpoints

| Método | Ruta | Descripción |
| :--- | :--- | :--- |
| `POST` | `/api/cms/validate/batch` | Valida los CMS de la carpeta de entrada; adjunta originales de `ORIGINAL_PATH` si está configurado. |
| `POST` | `/api/cms/validate/form` | Valida CMS vía `multipart` (campo `document`; `original_file` opcional para DETACHED). |

## Stack
1. Python 3.9+
2. FastAPI + Uvicorn
3. requests (cliente HTTP)
4. python-dotenv + python-multipart

## Cómo Ejecutar

1. **Configurar:** `cp .env.example .env` y ajuste las variables.
2. **Instalar:** `pip install -r requirements.txt`
3. **Iniciar:** `uvicorn main:app --port 9095 --reload`
4. **Probar (batch):** `curl -X POST http://localhost:9095/api/cms/validate/batch`
5. **Probar (form, DETACHED):** `curl -X POST http://localhost:9095/api/cms/validate/form -F "document=@/ruta/firma.p7s" -F "original_file=@/ruta/original.pdf" -F "authorization=Bearer eyJ..." -F "baseUrl=https://solidsign.com.br"`

## Respuesta

El informe contiene `documentCount` y `documentValidations[]` con `globalIndication`, la cantidad de firmas y los detalles de cada una (tipo, estándar, perfil, integridad, validez del certificado, sellos de tiempo).

## Gestión de Errores
El servicio captura errores **HTTP** de SolidSign y registra el cuerpo detallado vía `logging`. Para CAdES DETACHED, cada `original_file` debe corresponder al `document` del mismo índice.
