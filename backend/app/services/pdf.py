"""
PDF generation service using WeasyPrint (HTML → PDF).
Replaces the tectonic/LaTeX approach for easier styling and better Unicode support.
"""
import logging
import shutil
import tempfile
from pathlib import Path

from app.config import settings
from app.models.resume import GeneratedResume

logger = logging.getLogger(__name__)


class PDFService:
    """Renders a GeneratedResume to a PDF file using WeasyPrint."""

    def __init__(self) -> None:
        self.output_dir = Path(settings.PDF_OUTPUT_DIR)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    async def render(self, gen: GeneratedResume) -> str:
        """
        Convert generated_content → HTML → PDF via WeasyPrint.

        Args:
            gen: GeneratedResume with status='done' and non-empty generated_content

        Returns:
            Absolute path to the rendered PDF file

        Raises:
            RuntimeError: If WeasyPrint fails
        """
        from app.services.html_template import render_html
        import weasyprint

        html = render_html(gen.generated_content or {})
        pdf_path = self.output_dir / f"{gen.id}.pdf"

        try:
            doc = weasyprint.HTML(string=html).write_pdf()
        except Exception as exc:
            logger.error("WeasyPrint failed for generation %s: %s", gen.id, exc)
            raise RuntimeError(f"PDF rendering failed: {exc}") from exc

        pdf_path.write_bytes(doc)
        logger.info("PDF rendered: %s (%d bytes)", pdf_path, pdf_path.stat().st_size)
        return str(pdf_path)

    def cleanup_old_pdfs(self, days: int = 30) -> int:
        """Remove PDF files older than `days` days. Returns count deleted."""
        from datetime import datetime, timedelta
        cutoff = datetime.utcnow() - timedelta(days=days)
        count = 0
        for pdf in self.output_dir.glob("*.pdf"):
            mtime = datetime.utcfromtimestamp(pdf.stat().st_mtime)
            if mtime < cutoff:
                pdf.unlink()
                count += 1
        return count
