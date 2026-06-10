"""
Tests for PDFService — mocks subprocess so tectonic isn't needed.
"""
import uuid
import shutil
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock
import pytest

from app.services.pdf import PDFService
from app.models.resume import GeneratedResume


def make_gen(content=None):
    """Build a minimal GeneratedResume-like object without a DB."""
    gen = MagicMock(spec=GeneratedResume)
    gen.id = uuid.uuid4()
    gen.generated_content = content or {"personal": {"name": "Test User"}}
    return gen


def make_success_result():
    r = MagicMock()
    r.returncode = 0
    r.stderr = ""
    return r


def make_failure_result(stderr="LaTeX error"):
    r = MagicMock()
    r.returncode = 1
    r.stderr = stderr
    return r


@pytest.fixture
def pdf_service(tmp_path, monkeypatch):
    """PDFService with output_dir redirected to a temp directory."""
    monkeypatch.setattr("app.config.settings.PDF_OUTPUT_DIR", str(tmp_path))
    svc = PDFService()
    return svc


class TestPDFServiceRender:
    @pytest.mark.asyncio
    async def test_render_success(self, pdf_service, tmp_path):
        gen = make_gen()

        def fake_run(cmd, **kwargs):
            # Create the expected output file that tectonic would produce
            tex_path = Path(cmd[1])
            pdf_path = tex_path.parent / "resume.pdf"
            pdf_path.write_bytes(b"%PDF-1.4 fake pdf content")
            return make_success_result()

        with patch("subprocess.run", side_effect=fake_run):
            result = await pdf_service.render(gen)

        assert result.endswith(".pdf")
        assert Path(result).exists()

    @pytest.mark.asyncio
    async def test_render_tectonic_failure_raises(self, pdf_service):
        gen = make_gen()

        with patch("subprocess.run", return_value=make_failure_result("! Undefined control sequence")):
            with pytest.raises(RuntimeError, match="tectonic compilation failed"):
                await pdf_service.render(gen)

    @pytest.mark.asyncio
    async def test_render_no_output_file_raises(self, pdf_service):
        gen = make_gen()
        # tectonic returns 0 but produces no PDF
        with patch("subprocess.run", return_value=make_success_result()):
            with pytest.raises(RuntimeError, match="no resume.pdf was produced"):
                await pdf_service.render(gen)

    @pytest.mark.asyncio
    async def test_render_uses_gen_id_for_filename(self, pdf_service, tmp_path):
        gen = make_gen()

        def fake_run(cmd, **kwargs):
            tex_path = Path(cmd[1])
            (tex_path.parent / "resume.pdf").write_bytes(b"%PDF fake")
            return make_success_result()

        with patch("subprocess.run", side_effect=fake_run):
            result = await pdf_service.render(gen)

        assert str(gen.id) in result


class TestPDFServiceCleanup:
    def test_cleanup_removes_old_files(self, pdf_service, tmp_path):
        import time
        old_pdf = tmp_path / "old.pdf"
        old_pdf.write_bytes(b"%PDF old")
        # Set mtime to 40 days ago
        old_mtime = time.time() - 40 * 86400
        import os
        os.utime(old_pdf, (old_mtime, old_mtime))

        count = pdf_service.cleanup_old_pdfs(days=30)
        assert count == 1
        assert not old_pdf.exists()

    def test_cleanup_keeps_recent_files(self, pdf_service, tmp_path):
        new_pdf = tmp_path / "new.pdf"
        new_pdf.write_bytes(b"%PDF new")

        count = pdf_service.cleanup_old_pdfs(days=30)
        assert count == 0
        assert new_pdf.exists()

    def test_cleanup_returns_zero_when_empty(self, pdf_service):
        count = pdf_service.cleanup_old_pdfs(days=30)
        assert count == 0
