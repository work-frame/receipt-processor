import os
import shutil
import time
import logging
from datetime import datetime
import fitz
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from extractor import extract_receipt_data
from excel_writer import write_receipt

# ── Logging setup ──────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s — %(message)s",
    handlers=[
        logging.FileHandler("logs/activity.log"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

# ── Folder paths ───────────────────────────────────────────
INBOX     = "inbox"
PROCESSED = "processed"
FAILED    = "failed"


def read_pdf(path):
    """Extract raw text from a PDF file."""
    try:
        doc = fitz.open(path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text.strip()
    except Exception as e:
        log.error(f"Failed to read PDF: {e}")
        return None


def process_file(path):
    """Full pipeline for a single receipt PDF."""
    filename = os.path.basename(path)
    log.info(f"📄 New receipt detected: {filename}")

    # Step 1 — Read the PDF
    text = read_pdf(path)
    if not text:
        log.error(f"❌ Could not read text from {filename}")
        shutil.move(path, os.path.join(FAILED, filename))
        return

    # Step 2 — Extract data with AI
    log.info(f"🤖 Sending to AI for extraction...")
    data = extract_receipt_data(text)
    if not data:
        log.error(f"❌ Extraction failed for {filename}")
        shutil.move(path, os.path.join(FAILED, filename))
        return

    # Step 3 — Write to Excel
    processed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    success = write_receipt(data, processed_at)
    if not success:
        log.error(f"❌ Excel write failed for {filename}")
        shutil.move(path, os.path.join(FAILED, filename))
        return

    # Step 4 — Move to processed
    shutil.move(path, os.path.join(PROCESSED, filename))
    log.info(f"✅ Done: {filename} → processed/")


class ReceiptHandler(FileSystemEventHandler):
    """Watchdog event handler — fires when a new file lands in inbox."""

    def on_created(self, event):
        # Ignore folders, only handle PDF files
        if event.is_directory:
            return
        if not event.src_path.endswith(".pdf"):
            return

        # Small delay — give the file time to finish copying
        time.sleep(1)
        process_file(event.src_path)


def main():
    log.info("🚀 Receipt processor started — watching inbox/")
    log.info("Drop a PDF into the inbox folder to begin\n")

    observer = Observer()
    observer.schedule(ReceiptHandler(), path=INBOX, recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        log.info("⛔ Processor stopped")
        observer.stop()

    observer.join()


if __name__ == "__main__":
    main()