# app/ocr_utils.py
import easyocr
import re
from .schemas import PanDetails
from pdf2image import convert_from_path
from pathlib import Path
import tempfile


# Initialize once (important)
reader = easyocr.Reader(['en'], gpu=False)


def ocr_image_to_text(image_path: str) -> str:
    results = reader.readtext(image_path, detail=0)
    return "\n".join(results)


# def extract_pan_number(text: str):
#     text = text.replace(" ", "").upper()

#     # Replace common OCR mistakes
#     text = text.replace("O", "0")

#     import re
#     pattern = r"[A-Z]{5}[0-9]{4}[A-Z]"
#     match = re.search(pattern, text)
#     return match.group(0) if match else None

def pdf_to_images(pdf_path: str):
    """
    Convert PDF pages to temporary image files.
    Returns list of image paths.
    """
    images = convert_from_path(pdf_path, dpi=300)

    temp_paths = []
    for i, img in enumerate(images):
        temp_file = tempfile.NamedTemporaryFile(
            delete=False, suffix=f"_page_{i}.png"
        )
        img.save(temp_file.name, "PNG")
        temp_paths.append(temp_file.name)

    return temp_paths


def extract_pan_number(text: str):
    lines = [l.strip().upper().replace(" ", "") for l in text.split("\n") if l.strip()]

    # OCR correction maps
    letter_to_digit = {
        "O": "0",
        "G": "6",
        "B": "8",
        "I": "1",
        "Z": "2",
        "S": "5"
    }

    digit_to_letter = {
        "0": "O",
        "1": "I",
        "2": "Z",
        "5": "S",
        "6": "G",
        "8": "B"
    }

    for line in lines:
        if len(line) != 10:
            continue

        chars = list(line)

        # First 5 must be letters
        for i in range(5):
            if chars[i].isdigit():
                chars[i] = digit_to_letter.get(chars[i], chars[i])

        # Middle 4 must be digits
        for i in range(5, 9):
            if chars[i].isalpha():
                chars[i] = letter_to_digit.get(chars[i], chars[i])

        # Last must be letter
        if chars[9].isdigit():
            chars[9] = digit_to_letter.get(chars[9], chars[9])

        pan = "".join(chars)

        # FINAL validation
        if re.fullmatch(r"[A-Z]{5}[0-9]{4}[A-Z]", pan):
            return pan

    return None



# def extract_name_and_father(text: str):
#     lines = [l.strip() for l in text.split("\n") if l.strip()]

#     name = None
#     father_name = None

#     for i in range(len(lines)):
#         label = (
#             lines[i]
#             .lower()
#             .replace("'", "")
#             .replace(" ", "")
#         )

#         if label == "name" and i + 1 < len(lines):
#             name = lines[i + 1]

#         if label == "fathersname" and i + 1 < len(lines):
#             father_name = lines[i + 1]

#     return name, father_name
# def extract_name_and_father(text: str):
#     """
#     Robust extraction of Name and Father's Name from noisy OCR text.
#     Works for PAN images and PAN PDFs.
#     """
#     lines = [l.strip() for l in text.split("\n") if l.strip()]

#     name = None
#     father_name = None

#     # Helper to check if a line looks like a person's name
#     def looks_like_name(line):
#         words = line.split()
#         return (
#             len(words) >= 2
#             and all(word.isalpha() for word in words)
#             and line.upper() == line
#         )

#     i = 0
#     while i < len(lines):
#         current = lines[i].lower()

#         # -------- NAME --------
#         if name is None and ("name" in current or "hame" in current):
#             j = i + 1
#             collected = []

#             while j < len(lines) and looks_like_name(lines[j]):
#                 collected.append(lines[j])
#                 j += 1

#             if collected:
#                 name = " ".join(collected)

#             i = j
#             continue

#         # -------- FATHER NAME --------
#         if father_name is None and (
#             "father" in current
#             or "fathti" in current
#             or "fathe" in current
#         ):
#             j = i + 1
#             collected = []

#             while j < len(lines) and looks_like_name(lines[j]):
#                 collected.append(lines[j])
#                 j += 1

#             if collected:
#                 father_name = " ".join(collected)

#             i = j
#             continue

#         i += 1
#     print("EXTRACTED NAME:", name)
#     print("EXTRACTED FATHER NAME:", father_name)
#     return name, father_name
# def extract_name_and_father(text: str):
#     lines = [l.strip() for l in text.split("\n") if l.strip()]

#     name = None
#     father_name = None

#     # 1️⃣ Label-based (best)
#     for i in range(len(lines)):
#         l = lines[i].lower()

#         if name is None and "name" in l and i + 1 < len(lines):
#             if lines[i + 1].replace(" ", "").isalpha():
#                 name = lines[i + 1]

#         if father_name is None and "father" in l and i + 1 < len(lines):
#             if lines[i + 1].replace(" ", "").isalpha():
#                 father_name = lines[i + 1]

#     # 2️⃣ Positional fallback (PAN cards layout)
#     if name is None:
#         for line in lines:
#             if line.isupper() and len(line.split()) >= 2:
#                 name = line
#                 break

#     if father_name is None and name:
#         name_index = lines.index(name)
#         if name_index + 1 < len(lines):
#             possible = lines[name_index + 1]
#             if possible.isupper():
#                 father_name = possible

#     return name, father_name
# def extract_name_and_father(text: str):
#     lines = [l.strip() for l in text.split("\n") if l.strip()]

#     name = None
#     father_name = None

#     # ❌ Lines that are NEVER a person's name
#     BLACKLIST = {
#         "INCOME TAX DEPARTMENT",
#         "GOVT",
#         "GOVT OF INDIA",
#         "GOVERNMENT OF INDIA",
#         "PERMANENT ACCOUNT NUMBER CARD",
#         "OF INDIA",
#     }

#     def is_valid_person_name(line):
#         return (
#             line.isupper()
#             and len(line.split()) >= 2
#             and line not in BLACKLIST
#             and all(word.isalpha() for word in line.split())
#         )

#     # 1️⃣ Label-based extraction (primary)
#     for i in range(len(lines)):
#         current = lines[i].lower()

#         if name is None and "name" in current and i + 1 < len(lines):
#             if is_valid_person_name(lines[i + 1]):
#                 name = lines[i + 1]

#         if father_name is None and "father" in current and i + 1 < len(lines):
#             if is_valid_person_name(lines[i + 1]):
#                 father_name = lines[i + 1]

#     # 2️⃣ Fallback extraction (SAFE)
#     if name is None:
#         for line in lines:
#             if is_valid_person_name(line):
#                 name = line
#                 break

#     if father_name is None and name:
#         name_index = lines.index(name)
#         if name_index + 1 < len(lines):
#             candidate = lines[name_index + 1]
#             if is_valid_person_name(candidate):
#                 father_name = candidate

#     return name, father_name
def extract_name_and_father(text: str):
    lines = [l.strip() for l in text.split("\n") if l.strip()]

    name = None
    father_name = None

    BLACKLIST = {
        "INCOME TAX DEPARTMENT",
        "GOVT",
        "GOVT OF INDIA",
        "GOVERNMENT OF INDIA",
        "PERMANENT ACCOUNT NUMBER CARD",
        "OF INDIA",
    }

    def is_valid_person_name(line):
        return (
            line.isupper()
            and len(line.split()) >= 2
            and line not in BLACKLIST
            and all(word.isalpha() for word in line.split())
        )

    for i in range(len(lines)):
        current = lines[i].lower()

        # -------- NAME --------
        if name is None and "name" in current:
            j = i + 1
            while j < len(lines) and j <= i + 4:
                if is_valid_person_name(lines[j]):
                    name = lines[j]
                    break
                j += 1

        # -------- FATHER NAME --------
        if father_name is None and "father" in current:
            j = i + 1
            while j < len(lines) and j <= i + 4:
                if is_valid_person_name(lines[j]):
                    father_name = lines[j]
                    break
                j += 1
    
    return name, father_name



def extract_dob(text: str):
    match = re.search(r"\b\d{2}[/\-]\d{2}[/\-]\d{4}\b", text)
    return match.group(0) if match else None


def process_pan_file(file_path: str):
    """
    Process PAN image OR PAN PDF.
    """
    file_path = Path(file_path)
    texts = []

    if file_path.suffix.lower() == ".pdf":
        image_paths = pdf_to_images(str(file_path))
    else:
        image_paths = [str(file_path)]

    for img_path in image_paths:
        texts.append(ocr_image_to_text(img_path))

    full_text = "\n".join(texts)

    pan = extract_pan_number(full_text)
    name, father = extract_name_and_father(full_text)
    dob = extract_dob(full_text)

    details = PanDetails(
        pan_number=pan,
        name=name,
        father_name=father,
        date_of_birth=dob,
    )

    return {
        "raw_text": full_text,
        "details": details,
    }

def is_signature_available(text: str) -> bool:
    """
    Returns True if signature section is detected on PAN card.
    """
    text_normalized = (
        text.lower()
        .replace("'", "")
        .replace(" ", "")
    )

    return "signature" in text_normalized



