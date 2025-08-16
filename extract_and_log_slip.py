import json
import base64
import datetime
from pathlib import Path
from io import BytesIO
from typing import Optional, Union, Dict, Any
from PIL import Image
import openai
import re
from Secret_key import api_keys

openai.api_key = api_keys
MODEL = "gpt-4o-mini"

def encode_image_to_b64(path: Path) -> str:
    with Image.open(path) as img:
        rgb = img.convert("RGB")
        buf = BytesIO()
        rgb.save(buf, format="JPEG", quality=90)
        return base64.b64encode(buf.getvalue()).decode("utf-8")

def tons_to_kg(tons_str: Optional[str]) -> Optional[int]:
    try:
        return int(float(tons_str) * 1000)
    except (ValueError, TypeError):
        return None

def save_to_customer_log(data: Dict[str, Any], root: Path = Path("records")) -> None:
    root.mkdir(exist_ok=True)
    customer_name = data.get("Name") or "UNKNOWN"
    safe_name = "".join(c for c in customer_name if c.isalnum() or c in " _-")[:50].rstrip()
    file_path = root / f"{safe_name or 'UNKNOWN'}.json"

    if file_path.exists():
        existing = json.loads(file_path.read_text(encoding="utf-8"))
        if not isinstance(existing, list):
            existing = [existing]
    else:
        existing = []
    existing.append(data)
    file_path.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"✅ Logged to {file_path}")

def strip_json_markdown(raw_text: str) -> str:
    # Remove code block delimiters (```
    lines = raw_text.strip().splitlines()
    lines = [ln for ln in lines if not ln.strip().startswith("```")]
    if lines and re.fullmatch(r'\s*json\s*', lines[0], re.IGNORECASE):
        lines = lines[1:]
    clean = "\n".join(lines).strip()
    return clean

def extract_slip_data(image_path: Union[str, Path]) -> Optional[Dict[str, Any]]:
    base64_img = encode_image_to_b64(Path(image_path))

    prompt = (
    "This is a rice‑mill weight slip. Extract these fields **exactly** and "
    "return **JSON only**:\n"
    "- Name (customer name or SUPPLIES)\n"
    "- RST_No (numeric, exact digits, as printed; might be labeled as REGISTER NO or RST NUMBER)\n"
    "- Bags (may be called SOURCE or NO OF BAGS; numeric only)\n"
    "- Tons (may be NET WT, NET, or printed as tons; do not use GROSS or TARE; extract numeric decimal-point value preferred)\n"
    "- Vehicle_No\n"
    "- Date_Gross (dd/mm/yyyy)\n"
    "⚠️ Output digits only for RST_No and Bags. Do NOT spell out numbers."
)


    response = openai.ChatCompletion.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are an OCR data extractor for rice‑mill weight slips."},
            {"role": "user", "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_img}"}}
            ]}
        ],
        max_tokens=400,
        temperature=0,
    )

    raw_text = response.choices[0].message.content.strip()
    clean = strip_json_markdown(raw_text)
    try:
        data = json.loads(clean)
    except Exception:
        print("❌ JSON decoding failed. Raw response:\n", raw_text)
        return None

    # Normalize keys and post-process tons to kg
    data = {k.strip().title().replace(" ", "_"): v for k, v in data.items()}
    if "Tons" in data and not data.get("Net_Wt_Kg"):
        kg = tons_to_kg(data["Tons"])
        if kg:
            data["Net_Wt_Kg"] = kg
    data["Extracted_At"] = datetime.datetime.now().isoformat(timespec="seconds")
    return data
