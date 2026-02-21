import smtplib
from email.message import EmailMessage
from pypdf import PdfReader
import io

def extract_text_from_pdf(pdf_file) -> str:
    """Extracts text from an uploaded PDF file-like object."""
    try:
        reader = PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text.strip()
    except Exception as e:
        return f"Error extracting text from PDF: {str(e)}"

def send_email(to_email: str, subject: str, body: str, pdf_file_bytes: bytes, pdf_name: str, smtp_user: str, smtp_pass: str) -> dict:
    """Sends an email via SMTP with graceful error handling. 
    Includes custom fallback for SMTPAuthenticationError."""
    try:
        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = smtp_user
        msg['To'] = to_email
        msg.set_content(body)

        if pdf_file_bytes:
            msg.add_attachment(pdf_file_bytes, maintype='application', subtype='pdf', filename=pdf_name)

        # Using Gmail SMTP settings by default
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
            
        return {"success": True, "message": "Email sent successfully."}
        
    except smtplib.SMTPAuthenticationError:
        return {
            "success": False, 
            "error": "SMTPAuthenticationError", 
            "message": "Authentication failed. App Password may be missing or incorrect."
        }
    except Exception as e:
        return {
            "success": False, 
            "error": str(e), 
            "message": f"Transport failed: {str(e)}"
        }
