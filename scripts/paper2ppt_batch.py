#!/usr/bin/env python3
# paper2ppt_batch.py
# Basic batch runner for codex nature-paper2ppt prompt
import os
import subprocess
import pathlib

# ========== 配置区，你按需改 ==========
BASE_DIR = pathlib.Path(__file__).parent.parent
PROMPT_FILE = BASE_DIR / "prompts" / "nature-paper2ppt-prompt.txt"
PDF_FOLDER = BASE_DIR / "papers"
OUTPUT_FOLDER = BASE_DIR / "outputs"
# =====================================

def load_prompt() -> str:
    """读取固定prompt文本"""
    if not PROMPT_FILE.exists():
        raise FileNotFoundError(f"Prompt file not found: {PROMPT_FILE}")
    with open(PROMPT_FILE, "r", encoding="utf-8") as f:
        return f.read()

def run_codex_for_pdf(pdf_path: pathlib.Path, prompt: str):
    """对单个pdf执行codex指令"""
    pdf_name = pdf_path.name
    print(f"\n===== Processing: {pdf_name} =====")
    # 构造codex调用指令
    cmd = [
        "codex",
        "--no-daemon",
        "<<EOF\n" + prompt + f'\nUse this PDF: "{pdf_name}"\nEOF'
    ]
    # 切换到pdf所在目录执行
    cwd = PDF_FOLDER
    proc = subprocess.Popen(
        " ".join(cmd),
        shell=True,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    stdout, stderr = proc.communicate()

    # 保存返回结果
    out_log = OUTPUT_FOLDER / f"{pdf_path.stem}.log"
    with open(out_log, "w", encoding="utf-8") as f:
        f.write("==== STDOUT ====\n")
        f.write(stdout)
        f.write("\n==== STDERR ====\n")
        f.write(stderr)

    if proc.returncode == 0:
        print(f"✅ {pdf_name} finished, log saved to {out_log}")
    else:
        print(f"❌ {pdf_name} failed, check log {out_log}")

def main():
    # 创建文件夹
    PDF_FOLDER.mkdir(exist_ok=True)
    OUTPUT_FOLDER.mkdir(exist_ok=True)
    prompt = load_prompt()

    # 遍历所有pdf
    pdf_list = sorted(list(PDF_FOLDER.glob("*.pdf")))
    if not pdf_list:
        print("⚠️ No PDF files found in papers/ folder")
        return

    print(f"📄 Found {len(pdf_list)} PDFs to process")
    for pdf in pdf_list:
        run_codex_for_pdf(pdf, prompt)

if __name__ == "__main__":
    main()
