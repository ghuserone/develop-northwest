# This Python script processes PDF files in a specified directory `cnbksy-pdfs`,
# extracts the main text from each page using the Google Gemini API,
# and saves the extracted text as .txt files in the same directory.
# It reads the API key from an environment variable in `.env` file,
# logs the processing status, and records any failed files.


import google.generativeai as genai
import os
from dotenv import load_dotenv
import time
import signal
import logging
from requests.exceptions import RequestException
from typing import List

load_dotenv()

# Multiple API keys can be set in the .env file as GOOGLE_API_KEY_1, GOOGLE_API_KEY_2, etc.
def get_api_keys() -> List[str]:
    """Get all available API keys from environment variables."""
    keys = []
    i = 1
    while True:
        key = os.getenv(f"GOOGLE_API_KEY_{i}")
        if not key:
            # Try the default key name for the first key
            if i == 1:
                key = os.getenv("GOOGLE_API_KEY")
            if not key:
                break
        keys.append(key)
        i += 1
    
    if not keys:
        raise ValueError("No API keys found. Please set at least one API key in the .env file.")
    return keys

class APIKeyManager:
    def __init__(self, keys: List[str]):
        self.keys = keys
        self.current_key_index = 0

    def get_next_key(self) -> str:
        """Rotate to the next available API key."""
        self.current_key_index = (self.current_key_index + 1) % len(self.keys)
        return self.keys[self.current_key_index]

    def get_current_key(self) -> str:
        return self.keys[self.current_key_index]

# Initialize the key manager
api_key_manager = APIKeyManager(get_api_keys())
genai.configure(api_key=api_key_manager.get_current_key())

# Set up logging
logging.basicConfig(filename='ocr_process.log', level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')

# Timeout handler
def timeout_handler(signum, frame):
    raise TimeoutError("The operation timed out.")


def extract_text_from_pdf(file_path: str) -> str:
    """Extract main text from all pages of a PDF file."""
    while True:
        try:
            file_source = genai.upload_file(file_path)
            model = genai.GenerativeModel(model_name="gemini-2.0-flash-exp")

            prompt = """
            You are an expert OCR system specialized in extracting text from scanned Traditional Chinese periodicals and newspapers in the Republic of China (1911-1949).
            Your task is to accurately extract the main body text from all pages of the provided PDF file, while intelligently handling unclear or ambiguous characters.

            Key instructions:
            1. Layout: The text is vertical, read from right to left (a few articles are horizontal). Many articles use a vertical two or more column layout in the vertical direction.
            2. Language: The text is in Traditional Chinese. Maintain all original characters, including punctuation.
            3. Focus: Extract only the main article content. Ignore any partial content from other articles that may appear on the edges.
            4. Exclusions: Ignore headers, footers, page numbers (possibly in all four corners), watermarks, large tables (especially with numbers), and any non-text elements (e.g., images, maps, advertisements). Also ignore publication name, volume, issue, date, and author name(s) as they are saved in the metadata.
            5. Formatting: Preserve the original paragraph structure. Insert a blank line between paragraphs.
            6. Accuracy and Intelligibility:
               - Extract the text as accurately as possible.
               - For unclear or ambiguous characters, use your understanding of Chinese language and context to infer the most likely correct character. If certain characters are really hard to identify, just skip them and add a note in a double square bracket, then continue.
               - Ensure the extracted text is semantically coherent and makes sense in context.
            7. Order: Ensure the extracted text follows the correct reading order of the original document.
            8. Special characters: Avoid using special characters or symbols. If any variant Chinese characters are used, convert them to the form in contemporary Simplified Chinese.
            9. Footnotes: If there are footnotes, include them at the end of the relevant paragraph, enclosed in square brackets.

            Process:
            - Analyze the entire PDF document.
            - Extract the main article text, following the instructions above.
            - Format the extracted text as plain text.
            - When encountering unclear characters, use context and your knowledge to infer the most likely character, marking inferences as described.
            - If you encounter any significant ambiguities or difficulties, make a note of them in curly braces at the relevant point in the text.

            Output:
            - Provide the extracted text as a continuous stream, with proper paragraph breaks.
            - End your response with the phrase 'Gemini Work Done' on a new line when you've finished processing all pages.
            - If you haven't finished, stop at a natural breakpoint, and I will prompt you to continue.

            Remember, your work will be reviewed by a human evaluator. Strive for a balance between accuracy and intelligibility, and the former is the priority.
            """

            extracted_text = ""
            chat = model.start_chat(history=[])

            response = chat.send_message([prompt, file_source])
            extracted_text += response.text

            while not extracted_text.strip().endswith("Gemini Work Done"):
                time.sleep(1)
                response = chat.send_message(
                    "Please continue the extraction, maintaining the same formatting."
                )
                extracted_text += "\n" + response.text

            return extracted_text.replace("Gemini Work Done", "").strip()

        except Exception as e:
            if "quota" in str(e).lower():
                logging.warning(f"API key quota exceeded, trying next key...")
                genai.configure(api_key=api_key_manager.get_next_key())
                continue
            raise


def save_to_text(content: str, output_path: str):
    """
    Save the content to a text file.

    Args:
    content (str): The content to save
    output_path (str): The path where to save the text file
    """
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Output saved to {output_path}")


def process_pdf(pdf_file, input_folder):
    """
    Process a single PDF file and save extracted text as a .txt file in the same folder.
    Timeout after specified period.
    """
    pdf_path = os.path.join(input_folder, pdf_file)
    txt_file = os.path.splitext(pdf_file)[0] + '.txt'
    txt_path = os.path.join(input_folder, txt_file)

    logging.info(f"Processing: {pdf_file}")
    try:
        # Set up the signal handler for timeout
        signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(1800)  # 30 minutes timeout

        extracted_text = extract_text_from_pdf(pdf_path)
        save_to_text(extracted_text, txt_path)
        logging.info(f"Successfully processed {pdf_file}")
        return None  # Indicates success
    except TimeoutError:
        logging.warning(f"Timeout processing {pdf_file}: Operation timedout")
        return pdf_file  # Return the filename if there was a timeout
    except Exception as e:
        logging.warning(f"Error processing {pdf_file}: {str(e)}")
        return pdf_file  # Return the filename if there was an error
    finally:
        signal.alarm(0)  # Cancel the alarm


def get_processed_files():
    """
    Extract the list of successfully processed files from the log.
    """
    processed_files = set()
    try:
        with open('ocr_process.log', 'r') as log_file:
            for line in log_file:
                if "Successfully processed" in line:
                    processed_files.add(line.split("Successfully processed ")[-1].strip())
    except FileNotFoundError:
        pass
    return processed_files


def process_pdfs_in_folder():
    """
    Process all PDF files in the cnbksy-pdfs directory and save extracted text as .txt files.
    Skip files that already have corresponding txt files.
    """
    current_folder = os.getcwd()
    input_folder = os.path.join(current_folder, "cnbksy-pdfs")

    pdf_files = [f for f in os.listdir(input_folder) if f.lower().endswith('.pdf')]
    if not pdf_files:
        logging.info("No PDF files found in the cnbksy-pdfs directory.")
        return

    failed_files = []

    for pdf_file in pdf_files:
        # Check for existing txt file
        txt_file = os.path.splitext(pdf_file)[0] + '.txt'
        txt_path = os.path.join(input_folder, txt_file)
        
        if os.path.exists(txt_path):
            continue

        result = process_pdf(pdf_file, input_folder)
        if result:  # If the result is not None, it's a failed file
            failed_files.append(result)
        time.sleep(1)  # Add a small delay between processing files

    if failed_files:
        with open(os.path.join(current_folder, 'failed_files.txt'), 'w') as f:
            for file in failed_files:
                f.write(f"{file}\n")
        logging.warning(f"Some files failed to process. See failed_files.txt for details.")
    else:
        logging.info("All PDF files processed successfully.")

if __name__ == "__main__":
    try:
        process_pdfs_in_folder()
        logging.info("All PDF files processed. Check ocr_process.log for details.")
    except KeyboardInterrupt:
        logging.info("Process interrupted by user. You can resume later to continue processing remaining files.")
        print("Process interrupted. You can resume later to continue processing remaining files.")
