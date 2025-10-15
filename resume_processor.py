import os
import re
import base64
import logging
from pathlib import Path
from typing import Dict, Optional, Tuple
from openai import OpenAI
from tqdm import tqdm
from database import ResumeDatabase
from pdf2image import convert_from_path
from PIL import Image
import io

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("processing.log"), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


class ResumeProcessor:
    def __init__(
        self,
        resume_folder: str = "resume",
        output_folder: str = "extracted_text",
        images_folder: str = "pdf_images",
    ):
        self.resume_folder = Path(resume_folder)
        self.output_folder = Path(output_folder)
        self.images_folder = Path(images_folder)
        self.db = ResumeDatabase()

        # Initialize OpenAI client for Qwen3
        try:
            import httpx

            # Create a custom HTTP client with longer timeout for Qwen3 processing
            http_client = httpx.Client(
                base_url="http://127.0.0.1:1234/v1",
                timeout=httpx.Timeout(120.0),  # 2 minutes timeout
            )
            self.client = OpenAI(
                base_url="http://127.0.0.1:1234/v1",
                api_key="dummy-key",  # Qwen3 doesn't require real API key
                http_client=http_client,
            )
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI client: {e}")
            # Fallback: create a mock client for testing
            self.client = None

        # Create output folders if they don't exist
        self.output_folder.mkdir(exist_ok=True)
        self.images_folder.mkdir(exist_ok=True)

    def extract_text_from_pdf(self, pdf_path: Path) -> str:
        """Extract text from PDF file using OpenAI API with Qwen3 by converting PDF to images first"""
        try:
            if self.client is None:
                raise Exception("OpenAI client not initialized")

            # Convert PDF to images
            logger.info(f"Converting PDF to images: {pdf_path}")
            images = convert_from_path(pdf_path, dpi=200)

            if not images:
                raise Exception("No images could be extracted from PDF")

            # Process each page
            all_text = []
            pdf_name = pdf_path.stem  # Get PDF filename without extension

            for i, image in enumerate(images):
                logger.info(f"Processing page {i+1}/{len(images)}")

                # Save image to file for debugging/reference
                image_filename = f"{pdf_name}_page_{i+1}.png"
                image_path = self.images_folder / image_filename
                image.save(image_path, "PNG")
                logger.info(f"Saved image: {image_path}")

                # Convert image to base64
                img_buffer = io.BytesIO()
                image.save(img_buffer, format="PNG")
                img_base64 = base64.b64encode(img_buffer.getvalue()).decode("utf-8")

                # Create message for this page
                messages = [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": f"Please extract all text content from this resume page {i+1}. Return only the extracted text without any additional formatting or commentary.",
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{img_base64}"
                                },
                            },
                        ],
                    }
                ]

                # Call OpenAI API for this page
                response = self.client.chat.completions.create(
                    model="qwen-vl-plus",  # Use Qwen3 vision model
                    messages=messages,
                    max_tokens=4000,
                    temperature=0.1,
                    timeout=120.0,  # 2 minutes timeout for processing
                )

                page_text = response.choices[0].message.content.strip()
                if page_text:
                    all_text.append(f"--- Page {i+1} ---\n{page_text}")

            # Combine all pages
            extracted_text = "\n\n".join(all_text)
            return extracted_text

        except Exception as e:
            logger.error(f"Error extracting text from {pdf_path}: {str(e)}")
            raise

    def save_text_to_file(self, filename: str, text: str) -> Path:
        """Save extracted text to a .txt file"""
        txt_filename = Path(filename).stem + ".txt"
        txt_path = self.output_folder / txt_filename

        try:
            with open(txt_path, "w", encoding="utf-8") as f:
                f.write(text)
            logger.info(f"Saved text to {txt_path}")
            return txt_path
        except Exception as e:
            logger.error(f"Error saving text to {txt_path}: {str(e)}")
            raise

    def extract_structured_data(self, text: str) -> Dict[str, Optional[str]]:
        """Extract structured data from resume text using regex patterns"""
        data = {
            "name": None,
            "email": None,
            "phone": None,
            "skills": None,
            "experience": None,
            "education": None,
        }

        # Extract email
        email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
        email_match = re.search(email_pattern, text)
        if email_match:
            data["email"] = email_match.group()

        # Extract phone number (various formats)
        phone_patterns = [
            r"\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}",  # (123) 456-7890 or 123-456-7890
            r"\+\d{1,3}[-.\s]?\d{1,4}[-.\s]?\d{1,4}[-.\s]?\d{1,9}",  # International format
            r"\d{3}[-.\s]?\d{3}[-.\s]?\d{4}",  # 123-456-7890
        ]

        for pattern in phone_patterns:
            phone_match = re.search(pattern, text)
            if phone_match:
                data["phone"] = phone_match.group()
                break

        # Extract name (first line that looks like a name)
        lines = text.split("\n")
        for line in lines[:5]:  # Check first 5 lines
            line = line.strip()
            if len(line) > 2 and len(line) < 50:
                # Check if line contains mostly letters and spaces
                if re.match(r"^[A-Za-z\s\.]+$", line) and not re.search(
                    r"@|http|www|\.com|\.org", line
                ):
                    data["name"] = line
                    break

        # Extract skills (look for common skill keywords)
        skill_keywords = [
            "python",
            "java",
            "javascript",
            "react",
            "angular",
            "vue",
            "node.js",
            "sql",
            "mysql",
            "postgresql",
            "mongodb",
            "aws",
            "azure",
            "docker",
            "kubernetes",
            "git",
            "linux",
            "windows",
            "machine learning",
            "ai",
            "data analysis",
            "excel",
            "power bi",
            "tableau",
            "agile",
            "scrum",
        ]

        found_skills = []
        text_lower = text.lower()
        for skill in skill_keywords:
            if skill in text_lower:
                found_skills.append(skill.title())

        if found_skills:
            data["skills"] = ", ".join(found_skills[:10])  # Limit to 10 skills

        # Extract experience (look for work experience section)
        experience_patterns = [
            r"(?:experience|work history|employment|professional experience)[:\s]*(.*?)(?=\n\n|\n[A-Z][a-z]+:|$)",
            r"(?:employment|work experience)[:\s]*(.*?)(?=\n\n|\n[A-Z][a-z]+:|$)",
        ]

        for pattern in experience_patterns:
            exp_match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if exp_match:
                experience_text = exp_match.group(1).strip()
                if len(experience_text) > 50:  # Only if substantial content
                    data["experience"] = experience_text[:500]  # Limit length
                    break

        # Extract education
        education_patterns = [
            r"(?:education|academic background|qualifications)[:\s]*(.*?)(?=\n\n|\n[A-Z][a-z]+:|$)",
            r"(?:degree|bachelor|master|phd|university|college)[:\s]*(.*?)(?=\n\n|\n[A-Z][a-z]+:|$)",
        ]

        for pattern in education_patterns:
            edu_match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if edu_match:
                education_text = edu_match.group(1).strip()
                if len(education_text) > 20:  # Only if substantial content
                    data["education"] = education_text[:300]  # Limit length
                    break

        return data

    def process_single_pdf(self, pdf_path: Path) -> Tuple[bool, str]:
        """Process a single PDF file"""
        filename = pdf_path.name

        try:
            logger.info(f"Processing {filename}")

            # Extract text
            raw_text = self.extract_text_from_pdf(pdf_path)

            if not raw_text.strip():
                error_msg = "No text extracted from PDF"
                logger.warning(f"{filename}: {error_msg}")
                self.db.insert_resume(filename, status="error", error_message=error_msg)
                return False, error_msg

            # Save text to file
            self.save_text_to_file(filename, raw_text)

            # Extract structured data
            structured_data = self.extract_structured_data(raw_text)

            # Save to database
            resume_id = self.db.insert_resume(
                filename=filename,
                raw_text=raw_text,
                name=structured_data["name"],
                email=structured_data["email"],
                phone=structured_data["phone"],
                skills=structured_data["skills"],
                experience=structured_data["experience"],
                education=structured_data["education"],
                status="success",
            )

            logger.info(f"Successfully processed {filename} (ID: {resume_id})")
            return True, "Success"

        except Exception as e:
            error_msg = f"Error processing {filename}: {str(e)}"
            logger.error(error_msg)
            self.db.insert_resume(filename, status="error", error_message=error_msg)
            return False, error_msg

    def process_all_pdfs(self) -> Dict[str, int]:
        """Process all PDF files in the resume folder"""
        if not self.resume_folder.exists():
            logger.error(f"Resume folder {self.resume_folder} does not exist")
            return {"success": 0, "error": 0, "total": 0}

        pdf_files = list(self.resume_folder.glob("*.pdf"))

        if not pdf_files:
            logger.warning(f"No PDF files found in {self.resume_folder}")
            return {"success": 0, "error": 0, "total": 0}

        logger.info(f"Found {len(pdf_files)} PDF files to process")

        success_count = 0
        error_count = 0

        # Process files with progress bar
        for pdf_path in tqdm(pdf_files, desc="Processing PDFs"):
            success, message = self.process_single_pdf(pdf_path)
            if success:
                success_count += 1
            else:
                error_count += 1

        results = {
            "success": success_count,
            "error": error_count,
            "total": len(pdf_files),
        }

        logger.info(
            f"Processing complete: {success_count} successful, {error_count} errors"
        )
        return results


def main():
    """Main function to run the resume processor"""
    processor = ResumeProcessor()
    results = processor.process_all_pdfs()

    print(f"\nProcessing Results:")
    print(f"Total files: {results['total']}")
    print(f"Successful: {results['success']}")
    print(f"Errors: {results['error']}")

    # Show database stats
    stats = processor.db.get_stats()
    print(f"\nDatabase Statistics:")
    for status, count in stats.items():
        print(f"{status.title()}: {count}")


if __name__ == "__main__":
    main()
