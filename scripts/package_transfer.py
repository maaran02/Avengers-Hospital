"""Create a beginner-friendly Word (.docx) setup guide and a clean portable ZIP archive
of the Avengers Hospital - Patient Assistance SLM project for transferring to another laptop.
"""

from __future__ import annotations

import zipfile
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT_DIR = Path(__file__).resolve().parent.parent
DOCX_PATH = ROOT_DIR / "docs" / "Avengers_Hospital_New_Laptop_Setup_Guide.docx"
ZIP_PATH = ROOT_DIR / "dist_transfer" / "Asgard-Project-Transfer.zip"

EXCLUDE_DIRS = {
    ".venv",
    "venv",
    "node_modules",
    "dist",
    "dist_transfer",
    "checkpoints",
    "__pycache__",
    ".pytest_cache",
    ".git",
}


def _set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _add_code_block(doc: Document, code: str) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.autofit = True
    cell = table.cell(0, 0)
    _set_cell_shading(cell, "0F172A")
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "6")
        b.set(qn("w:color"), "1E40AF")
        borders.append(b)
    tc_pr.append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(code.strip())
    run.font.name = "Consolas"
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor(226, 232, 240)
    doc.add_paragraph()


def _add_callout(doc: Document, title: str, body: str, fill_hex: str = "EFF6FF") -> None:
    table = doc.add_table(rows=1, cols=1)
    table.autofit = True
    cell = table.cell(0, 0)
    _set_cell_shading(cell, fill_hex)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r_title = p.add_run(f"{title}\n")
    r_title.bold = True
    r_title.font.size = Pt(10.5)
    r_title.font.color.rgb = RGBColor(11, 29, 58)
    r_body = p.add_run(body)
    r_body.font.size = Pt(10)
    doc.add_paragraph()


def _add_heading(doc: Document, text: str, level: int = 1) -> None:
    h = doc.add_heading(text, level=level)
    for r in h.runs:
        r.font.color.rgb = RGBColor(11, 29, 58) if level == 1 else RGBColor(30, 64, 175)


def build_word_guide() -> None:
    doc = Document()
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(11)

    # Title Banner
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rt = title.add_run("AVENGERS HOSPITAL – PATIENT ASSISTANCE SLM\n")
    rt.bold = True
    rt.font.size = Pt(20)
    rt.font.color.rgb = RGBColor(11, 29, 58)
    rs = title.add_run("Beginner-Friendly New Laptop Setup & PowerShell Guide\n")
    rs.bold = True
    rs.font.size = Pt(13)
    rs.font.color.rgb = RGBColor(2, 132, 199)
    rm = title.add_run('"Protecting Health. Serving Humanity."')
    rm.italic = True
    rm.font.size = Pt(11)

    _add_callout(
        doc,
        "IMPORTANT DEMONSTRATION NOTICE",
        "All hospital information, doctors, timings, insurance partners, and phone numbers (+91-000-555-01xx) "
        "in this project are SAMPLE DATA – NOT VERIFIED REAL HOSPITAL INFORMATION. "
        "This software is a demonstration platform only and is not a certified medical system.",
        fill_hex="FEF3C7",
    )

    # Section 1: What is in the ZIP
    _add_heading(doc, "1. What Is Included in the Transfer ZIP File", level=1)
    doc.add_paragraph(
        "The file Asgard-Project-Transfer.zip contains a complete, ready-to-set-up copy of the Avengers Hospital "
        "project, including the fine-tuned LoRA AI model adapter (so you do NOT have to retrain from scratch):"
    )
    items = [
        ("backend/", "FastAPI Python server, hospital knowledge base JSONs, RAG retriever, and deterministic safety layer."),
        ("frontend/", "React + Tailwind CSS + Lucide website (Patient Dashboard, Doctor Portal, Chatbot, Accessibility Panel)."),
        ("dataset/", "576 validated English & Tamil training/validation/test examples (zero data leakage)."),
        ("model/", "The already fine-tuned PEFT LoRA adapter weights, tokenizer, Hugging Face model card, and inference script."),
        ("training/", "Dataset analyzer, hardware/dataset-aware auto-configuration, training & evaluation scripts, and reports."),
        ("tests/", "24 Python automated pytest checks + evaluation & final validation reports."),
        ("scripts/", "PowerShell scripts (setup.ps1, train.ps1, test.ps1, run.ps1, publish.ps1) that automate everything."),
        ("docs/", "Technical documentation and this Word setup guide."),
    ]
    tbl = doc.add_table(rows=1, cols=2)
    tbl.style = "Table Grid"
    hdr = tbl.rows[0].cells
    hdr[0].text = "Folder"
    hdr[1].text = "What It Contains"
    for c in hdr:
        _set_cell_shading(c, "0B1D3A")
        for p in c.paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.color.rgb = RGBColor(255, 255, 255)
    for folder, desc in items:
        row = tbl.add_row().cells
        row[0].text = folder
        row[1].text = desc
    doc.add_paragraph()

    doc.add_paragraph(
        "Note: Machine-specific temporary folders (.venv and frontend\\node_modules) are intentionally excluded "
        "from the ZIP so the archive stays small (~8 MB) and installs cleanly for your new laptop's exact hardware."
    )

    # Section 2: Prerequisites
    _add_heading(doc, "2. What to Install on the New Laptop (Prerequisites)", level=1)
    doc.add_paragraph(
        "Before running the project on a new Windows 10 or Windows 11 laptop, make sure you have:"
    )
    prereqs = [
        "At least 4 GB of free disk space (for Python packages, Node packages, and the base model cache).",
        "Internet connection during initial setup (to install packages and download the HuggingFaceTB/SmolLM2-135M-Instruct base model weights once).",
        "Python 3.11 (64-bit) — recommended version used to build and test this project.",
        "Node.js LTS (v20 or v24) — includes npm for running the React frontend.",
    ]
    for p in prereqs:
        doc.add_paragraph(p, style="List Bullet")

    doc.add_paragraph("How to check if Python and Node.js are already installed (open PowerShell and run):")
    _add_code_block(
        doc,
        'node --version\n'
        'cmd /c "npm --version"\n'
        'Test-Path "$env:LocalAppData\\Programs\\Python\\Python311\\python.exe"\n'
        'py --version',
    )

    doc.add_paragraph(
        "If Python 3.11 or Node.js is missing, run these commands in PowerShell to install them automatically "
        "(no administrator popups required for Python user-scope install):"
    )
    _add_code_block(
        doc,
        '# Option A: Install Python 3.11 directly without admin elevation\n'
        '$installer = "$env:TEMP\\python-3.11.9-amd64.exe"\n'
        'Invoke-WebRequest -Uri "https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe" -OutFile $installer\n'
        'Start-Process -FilePath $installer -ArgumentList "/quiet","InstallAllUsers=0","InstallLauncherAllUsers=0","PrependPath=1","Include_test=0" -Wait\n\n'
        '# Option B: Install Node.js LTS via winget (if node --version failed)\n'
        'winget install --id OpenJS.NodeJS.LTS --source winget --accept-source-agreements --accept-package-agreements',
    )
    _add_callout(
        doc,
        "TIP: Close and Reopen PowerShell After Installing Python or Node.js",
        "Windows updates your PATH environment variable only in new PowerShell windows. After installing Python or Node.js, "
        "close PowerShell and open a fresh PowerShell window before continuing.",
    )

    # Section 3: Step-by-step Setup
    _add_heading(doc, "3. Step 1 – Extract the ZIP File", level=1)
    doc.add_paragraph(
        "Copy Asgard-Project-Transfer.zip onto the new laptop (for example into your Downloads folder). "
        "You can right-click the ZIP -> Extract All... -> choose a folder such as C:\\Users\\YourName\\Asgard "
        "(or C:\\Asgard if allowed), OR run this PowerShell command:"
    )
    _add_code_block(
        doc,
        '$dest = "$env:USERPROFILE\\Asgard"\n'
        'Expand-Archive -Path "$env:USERPROFILE\\Downloads\\Asgard-Project-Transfer.zip" -DestinationPath $dest -Force\n'
        'Set-Location $dest\n'
        'Get-ChildItem',
    )
    doc.add_paragraph(
        "Tip: Replace C:\\Asgard in the commands below with your extracted folder path (for example $env:USERPROFILE\\Asgard). "
        "Confirm that you see folders named backend, dataset, docs, frontend, model, scripts, tests, and training."
    )

    _add_heading(doc, "4. Step 2 – Create the Environment Configuration File (.env)", level=1)
    doc.add_paragraph(
        "Copy the template .env.example to .env. The default settings already work out of the box for local demonstration:"
    )
    _add_code_block(
        doc,
        'cd C:\\Asgard\n'
        'Copy-Item .env.example .env',
    )

    _add_heading(doc, "5. Step 3 – Install Dependencies & Validate Dataset (One Command)", level=1)
    doc.add_paragraph(
        "Run the setup script using -ExecutionPolicy Bypass (this prevents Windows PowerShell from blocking local .ps1 scripts). "
        "This step creates the Python virtual environment (.venv), installs CPU PyTorch + FastAPI + Transformers + PEFT, "
        "installs React frontend packages, and validates all 576 dataset records. Expect this to take 5–10 minutes on first run."
    )
    _add_code_block(
        doc,
        'cd C:\\Asgard\n'
        'powershell -ExecutionPolicy Bypass -File .\\scripts\\setup.ps1',
    )
    doc.add_paragraph("Wait until you see: 'Setup complete!' in green text.")

    _add_heading(doc, "6. Step 4 – Verify the Pre-Trained LoRA AI Model", level=1)
    doc.add_paragraph(
        "Because the trained LoRA adapter (model\\adapter\\) is already included inside your ZIP, you do NOT need to wait "
        "for training again! Run this quick smoke check to download the base model cache once and confirm inference works:"
    )
    _add_code_block(
        doc,
        'cd C:\\Asgard\n'
        'powershell -ExecutionPolicy Bypass -File .\\scripts\\publish.ps1',
    )
    doc.add_paragraph(
        "You should see 'LoRA adapter loaded: True' followed by sample English, Tamil, and Emergency safety responses."
    )

    _add_heading(doc, "7. Step 5 – Run All Automated Tests (Optional Recommended Check)", level=1)
    doc.add_paragraph(
        "To verify that all 24 Python backend/AI/safety tests, 6 React frontend tests, production Vite build, "
        "and 15 final validation checks pass on the new laptop:"
    )
    _add_code_block(
        doc,
        'cd C:\\Asgard\n'
        'powershell -ExecutionPolicy Bypass -File .\\scripts\\test.ps1',
    )

    _add_heading(doc, "8. Step 6 – Start and Use the Avengers Hospital Website", level=1)
    doc.add_paragraph(
        "Run the launch script to start both the FastAPI backend (port 8000) and the React Vite frontend (port 5173):"
    )
    _add_code_block(
        doc,
        'cd C:\\Asgard\n'
        'powershell -ExecutionPolicy Bypass -File .\\scripts\\run.ps1',
    )
    doc.add_paragraph("Once started, open your web browser (Chrome or Edge) and visit:")
    doc.add_paragraph("Main Website & Chatbot: http://localhost:5173", style="List Bullet")
    doc.add_paragraph("Backend API Swagger Docs: http://127.0.0.1:8000/docs", style="List Bullet")
    doc.add_paragraph("Press Ctrl + C in the PowerShell window whenever you want to stop the servers.")

    _add_callout(
        doc,
        "Demonstration Doctor Portal Sign-In Credentials (Synthetic Sample Only)",
        "Username: aarav.stark   |   Passcode: AVENGERS-DEMO-DOC1   (Cardiology)\n"
        "Username: natasha.menon |   Passcode: AVENGERS-DEMO-DOC3   (Neurology)\n"
        "Username: rajesh.banner |   Passcode: AVENGERS-DEMO-DOC7   (General Medicine)\n"
        "Or simply click any 'Use Sample Doctor Account' quick-fill button inside the Doctor Portal!",
    )

    # Optional retraining & HF publishing
    _add_heading(doc, "9. Optional: Retrain the Model or Publish to Hugging Face", level=1)
    doc.add_paragraph(
        "Only run train.ps1 if you modify dataset files or want to re-run LoRA fine-tuning on the new laptop's hardware "
        "(auto_config.py will automatically detect the new laptop's CPU/GPU and RAM):"
    )
    _add_code_block(
        doc,
        '# Optional: Re-analyze dataset, auto-configure hyperparameters, retrain & evaluate\n'
        'powershell -ExecutionPolicy Bypass -File .\\scripts\\train.ps1\n\n'
        '# Optional: Upload model/ adapter package to Hugging Face Hub\n'
        '$env:HF_TOKEN = "hf_your_write_token_here"\n'
        '$user = .\\.venv\\Scripts\\python.exe -c "from huggingface_hub import HfApi; print(HfApi().whoami()[\'name\'])"\n'
        'powershell -ExecutionPolicy Bypass -File .\\scripts\\publish.ps1 -Upload -RepoId "$user/avengers-hospital-patient-slm-lora"',
    )

    # Troubleshooting
    _add_heading(doc, "10. Beginner Troubleshooting Quick Reference", level=1)
    trouble = [
        (
            "Error: 'running scripts is disabled on this system' (PSSecurityException)",
            "Always launch .ps1 files with: powershell -ExecutionPolicy Bypass -File .\\scripts\\... "
            "And use npm.cmd instead of npm in PowerShell.",
        ),
        (
            "Error: 'The argument .\\scripts\\setup.ps1 does not exist'",
            "Check your PowerShell prompt path! Run 'cd C:\\Asgard' first so you are inside the extracted project folder.",
        ),
        (
            "Error: 'Python was not found; run without arguments to install from Microsoft Store'",
            "Install real Python 3.11 from python.org (or use the Invoke-WebRequest command in Section 2) and restart PowerShell.",
        ),
        (
            "Error: Port 8000 or 5173 is already in use",
            "Close any old PowerShell terminal running the app, or run: Get-NetTCPConnection -LocalPort 8000,5173 -ErrorAction SilentlyContinue",
        ),
        (
            "First AI chat reply takes 10–25 seconds",
            "On CPU-only laptops, loading SmolLM2-135M-Instruct on the very first chat request takes a few seconds; subsequent replies are faster. Emergency alerts respond in < 5 ms.",
        ),
    ]
    t_tbl = doc.add_table(rows=1, cols=2)
    t_tbl.style = "Table Grid"
    th = t_tbl.rows[0].cells
    th[0].text = "Problem"
    th[1].text = "Solution"
    for c in th:
        _set_cell_shading(c, "0B1D3A")
        for p in c.paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.color.rgb = RGBColor(255, 255, 255)
    for prob, sol in trouble:
        r = t_tbl.add_row().cells
        r[0].text = prob
        r[1].text = sol

    DOCX_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(DOCX_PATH))
    print(f"Created Word guide: {DOCX_PATH}")


def build_zip_archive() -> None:
    ZIP_PATH.parent.mkdir(parents=True, exist_ok=True)
    file_count = 0
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path in sorted(ROOT_DIR.rglob("*")):
            rel = path.relative_to(ROOT_DIR)
            if any(part in EXCLUDE_DIRS for part in rel.parts):
                continue
            if path.is_file():
                # Skip .env (secrets) if present, keep .env.example
                if rel.name == ".env":
                    continue
                zf.write(path, arcname=str(rel))
                file_count += 1
    size_mb = round(ZIP_PATH.stat().st_size / (1024 * 1024), 2)
    print(f"Created ZIP archive: {ZIP_PATH} ({file_count} files, {size_mb} MB)")


if __name__ == "__main__":
    build_word_guide()
    build_zip_archive()
