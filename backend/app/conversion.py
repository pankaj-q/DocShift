import os
import uuid
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from docx import Document
from docx.shared import Inches, Pt
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PIL import Image
import io

from app.models import Conversion
from app.formats import is_conversion_supported


class ConversionService:
    def __init__(self, db: AsyncSession, upload_dir: str):
        self.db = db
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    async def create_conversion(
        self,
        filename: str,
        file_content: bytes,
        original_format: str,
        target_format: str
    ) -> Conversion:
        file_id = str(uuid.uuid4())
        date_path = datetime.now().strftime("%Y/%m/%d")
        file_dir = self.upload_dir / date_path
        file_dir.mkdir(parents=True, exist_ok=True)
        
        original_ext = original_format.lower()
        source_path = file_dir / f"{file_id}_original.{original_ext}"
        source_path.write_bytes(file_content)
        
        conversion = Conversion(
            id=file_id,
            filename=filename,
            original_format=original_ext,
            target_format=target_format.lower(),
            file_path=str(source_path),
            file_size=len(file_content),
            status="queued",
            progress=0
        )
        
        self.db.add(conversion)
        await self.db.commit()
        await self.db.refresh(conversion)
        
        return conversion

    async def process_conversion(self, conversion_id: str) -> Conversion:
        result = await self.db.execute(
            select(Conversion).where(Conversion.id == conversion_id)
        )
        conversion = result.scalar_one_or_none()
        
        if not conversion:
            raise ValueError(f"Conversion {conversion_id} not found")
        
        try:
            await self._update_status(conversion, "processing", 10)
            
            if not is_conversion_supported(conversion.original_format, conversion.target_format):
                raise ValueError(
                    f"Conversion from {conversion.original_format} to {conversion.target_format} not supported"
                )
            
            await self._update_progress(conversion, 30)
            
            output_path = await self._convert_file(conversion)
            
            await self._update_progress(conversion, 90)
            
            conversion.converted_path = str(output_path)
            conversion.status = "completed"
            conversion.progress = 100
            conversion.completed_at = datetime.utcnow()
            
            await self.db.commit()
            await self.db.refresh(conversion)
            
            return conversion
            
        except Exception as e:
            conversion.status = "error"
            conversion.error_message = str(e)
            await self.db.commit()
            await self.db.refresh(conversion)
            return conversion

    async def _convert_file(self, conversion: Conversion) -> Path:
        source_path = Path(conversion.file_path)
        date_path = datetime.now().strftime("%Y/%m/%d")
        output_dir = self.upload_dir / date_path
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_ext = conversion.target_format
        output_path = output_dir / f"{conversion.id}_converted.{output_ext}"
        
        source_format = conversion.original_format.lower()
        target_format = conversion.target_format.lower()
        
        if target_format == "pdf":
            await self._convert_to_pdf(source_path, output_path, source_format)
        elif target_format in ["png", "jpg", "jpeg"]:
            await self._convert_to_image(source_path, output_path, target_format, conversion)
        elif target_format == "docx":
            await self._convert_to_docx(source_path, output_path, source_format)
        elif target_format == "txt":
            await self._convert_to_txt(source_path, output_path, source_format)
        elif target_format == "rtf":
            await self._convert_to_rtf(source_path, output_path, source_format)
        else:
            raise ValueError(f"Target format {target_format} not implemented")
        
        return output_path

    async def _convert_to_pdf(self, source: Path, output: Path, source_format: str):
        if source_format == "txt":
            text = source.read_text(encoding='utf-8')
            c = canvas.Canvas(str(output), pagesize=letter)
            width, height = letter
            
            font_size = 12
            line_height = font_size * 1.5
            margin = 50
            
            y = height - margin
            for line in text.split('\n'):
                if y < margin:
                    c.showPage()
                    y = height - margin
                c.setFont("Helvetica", font_size)
                c.drawString(margin, y, line[:100])
                y -= line_height
            
            c.save()
        
        elif source_format in ["docx", "doc"]:
            doc = Document(str(source))
            c = canvas.Canvas(str(output), pagesize=letter)
            width, height = letter
            margin = 72
            
            y = height - margin
            
            for para in doc.paragraphs:
                if y < margin:
                    c.showPage()
                    y = height - margin
                
                text = para.text[:150] if para.text else ""
                if text:
                    c.setFont("Helvetica", 12)
                    c.drawString(margin, y, text)
                    y -= 18
            
            c.save()
        
        elif source_format in ["png", "jpg", "jpeg"]:
            img = Image.open(source)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            img_width, img_height = img.size
            aspect = img_height / img_width
            
            pdf_width, pdf_height = letter
            img_margin = 50
            if img_width > pdf_width - 2 * img_margin:
                img_width = pdf_width - 2 * img_margin
                img_height = img_width * aspect
            
            c = canvas.Canvas(str(output), pagesize=letter)
            c.drawImage(str(source), img_margin, pdf_height - img_margin - img_height, 
                       width=img_width, height=img_height)
            c.save()
        
        else:
            text = source.read_text(encoding='utf-8', errors='ignore')
            c = canvas.Canvas(str(output), pagesize=letter)
            width, height = letter
            margin = 72
            y = height - margin
            
            for line in text.split('\n')[:100]:
                if y < margin:
                    c.showPage()
                    y = height - margin
                c.setFont("Helvetica", 12)
                c.drawString(margin, y, line[:100])
                y -= 18
            
            c.save()

    async def _convert_to_image(self, source: Path, output: Path, target_format: str, conversion: Conversion):
        await self._update_progress(conversion, 50)
        
        if source.suffix.lower() == ".pdf":
            reader = PdfReader(str(source))
            page = reader.pages[0]
            
            pix = page.extract_text()
            
            img = Image.new('RGB', (800, 1000), color='white')
            from PIL import ImageDraw, ImageFont
            
            draw = ImageDraw.Draw(img)
            y = 50
            for line in pix.split('\n')[:50]:
                draw.text((50, y), line[:80], fill='black')
                y += 20
                if y > 950:
                    break
            
            img.save(str(output), format=target_format.upper().replace('JPG', 'JPEG'))
        else:
            doc = Document(str(source))
            text = '\n'.join([p.text for p in doc.paragraphs])
            
            img = Image.new('RGB', (800, 1000), color='white')
            from PIL import ImageDraw
            draw = ImageDraw.Draw(img)
            y = 50
            for line in text.split('\n')[:50]:
                draw.text((50, y), line[:80], fill='black')
                y += 20
                if y > 950:
                    break
            
            img.save(str(output), format=target_format.upper().replace('JPG', 'JPEG'))

    async def _convert_to_docx(self, source: Path, output: Path, source_format: str):
        doc = Document()
        
        if source_format == "txt":
            text = source.read_text(encoding='utf-8')
            for para in text.split('\n\n'):
                if para.strip():
                    doc.add_paragraph(para.strip())
        else:
            doc.add_heading(Path(source).stem, 0)
            if source_format == "pdf":
                try:
                    reader = PdfReader(str(source))
                    for page in reader.pages[:10]:
                        text = page.extract_text()
                        if text:
                            doc.add_paragraph(text)
                except:
                    doc.add_paragraph("Content could not be extracted")
            else:
                doc.add_paragraph(f"Converted from {source_format} format")
        
        doc.save(str(output))

    async def _convert_to_txt(self, source: Path, output: Path, source_format: str):
        text = ""
        
        if source_format == "pdf":
            reader = PdfReader(str(source))
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n\n"
        elif source_format in ["docx", "doc"]:
            doc = Document(str(source))
            for para in doc.paragraphs:
                text += para.text + "\n"
        else:
            text = source.read_text(encoding='utf-8', errors='ignore')
        
        output.write_text(text, encoding='utf-8')

    async def _convert_to_rtf(self, source: Path, output: Path, source_format: str):
        text = ""
        
        if source_format == "txt":
            text = source.read_text(encoding='utf-8')
        elif source_format == "pdf":
            reader = PdfReader(str(source))
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n\n"
        elif source_format in ["docx", "doc"]:
            doc = Document(str(source))
            for para in doc.paragraphs:
                text += para.text + "\n"
        else:
            text = source.read_text(encoding='utf-8', errors='ignore')
        
        rtf_content = "{\\rtf1\\ansi\\deff0 {\\fonttbl{\\f0 Arial;}}\n\\f0\\fs24 "
        rtf_content += text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")
        rtf_content += "}"
        
        output.write_bytes(rtf_content.encode('utf-8'))

    async def _update_status(self, conversion: Conversion, status: str, progress: int):
        conversion.status = status
        conversion.progress = progress
        await self.db.commit()

    async def _update_progress(self, conversion: Conversion, progress: int):
        conversion.progress = progress
        await self.db.commit()
