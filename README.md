

\# Aegis Knowledge Ingestion System



A Python-based document ingestion and evidence retrieval system for the Aegis Series-7 Hydraulic Control System.



\## Project Overview



The Aegis Knowledge Ingestion System helps users retrieve technical information from multiple engineering documents.



The system processes different document formats, extracts their content, stores searchable text in SQLite, and provides a Streamlit interface for querying the ingested information.



\## Key Features



\- Supports multiple document formats.

\- Extracts text from PDF, Word, Excel, PowerPoint, HTML, JSON and images.

\- Uses OCR for scanned documents and images.

\- Splits extracted text into overlapping chunks.

\- Stores extracted content and source metadata in SQLite.

\- Supports keyword-based document retrieval.

\- Displays source document and page evidence.

\- Includes basic component identifier normalization.

\- Includes basic fact comparison for revision differences.

\- Provides a 23-question evaluation workflow.



\## Technology Stack



\- Python

\- Streamlit

\- SQLite

\- Pandas

\- PyPDF

\- PyMuPDF

\- Tesseract OCR

\- python-docx

\- python-pptx

\- BeautifulSoup

\- OpenPyXL



\## Project Structure



```text

aegis-knowledge-ingestion-system/

│

├── app.py

├── ingest.py

├── requirements.txt

├── README.md

├── .gitignore

│

├── src/

│   ├── answering.py

│   ├── database.py

│   ├── retrieval.py

│   ├── extractors.py

│   ├── chunking.py

│   ├── entities.py

│   ├── evaluation.py

│   └── conflict\_resolution.py

│

└── data/

&#x20;   ├── raw/

&#x20;   └── database/

```



\## Installation



\### 1. Clone the repository



```bash

git clone https://github.com/YOUR\_USERNAME/aegis-knowledge-ingestion-system.git

cd aegis-knowledge-ingestion-system

```



\### 2. Create a virtual environment



```bash

python -m venv venv

```



\### 3. Activate the virtual environment



Windows PowerShell:



```powershell

venv\\Scripts\\activate

```



\### 4. Install dependencies



```bash

python -m pip install -r requirements.txt

```



\### 5. Add the dataset



Place the permitted Aegis dataset inside the expected data directory.



Do not commit confidential source documents.



\### 6. Run document ingestion



```bash

python ingest.py

```



\### 7. Start the application



```bash

python -m streamlit run app.py

```



\## Retrieval Workflow



1\. User supplies technical documents.

2\. The ingestion pipeline identifies supported file types.

3\. Document extractors extract text.

4\. OCR is used for scanned content when required.

5\. Text is cleaned and divided into overlapping chunks.

6\. Extracted chunks and provenance information are stored in SQLite.

7\. The user enters a question through Streamlit.

8\. The retrieval module searches and ranks matching passages.

9\. The interface displays the retrieved evidence.



\## Current Implementation and Limitations



The current retrieval implementation uses keyword-based matching and SQLite queries.



It does not currently implement embedding-based semantic search or LLM-based answer generation.



Further improvements may include:



\- Semantic and hybrid retrieval.

\- Structured fact extraction.

\- More complete entity resolution.

\- Revision-aware retrieval.

\- Grounded LLM answer generation.

\- Automated benchmark evaluation using verified reference answers.



\## Evaluation



The project includes a benchmark of 23 technical questions to support review of retrieval and evidence quality.



\## Author



Add your name here.



