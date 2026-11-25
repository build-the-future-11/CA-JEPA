import importlib.util
from pathlib import Path

from pypdf import PdfWriter


SCRIPT = Path(__file__).parents[1] / "scripts" / "record_manuscript_build.py"
SPEC = importlib.util.spec_from_file_location("record_manuscript_build", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_build_receipt_requires_clean_log_page_match_and_visual_review(tmp_path: Path):
    pdf = tmp_path / "paper.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=100, height=100)
    with pdf.open("wb") as handle:
        writer.write(handle)
    log = tmp_path / "paper.log"
    log.write_text("clean build\n")
    source = tmp_path / "main.tex"
    source.write_text("paper")
    receipt = MODULE.build_receipt(tmp_path, pdf, log, [source], 1, 1, True, "inspected")
    assert receipt["status"] == "passed"
    log.write_text(r"Overfull \hbox")
    failed = MODULE.build_receipt(tmp_path, pdf, log, [source], 1, 1, True, "inspected")
    assert failed["status"] == "failed"
