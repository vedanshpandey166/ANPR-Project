import os
import base64
from groq import Groq
import re

def detect_number_plate_groq(image_data, mode="IMAGE"):
    """
    Detects number plate text using Groq API.
    Supports modes: TEXT (Simulated), IMAGE, CAMERA.
    """
    api_key = os.environ.get('GROQ_API_KEY')
    if not api_key:
        return {"error": "Groq API Key not found"}

    # If mode is TEXT, the image_data is actually the text input
    if mode == "TEXT":
        raw_text = image_data.strip().upper()
        return process_plate_text(raw_text, mode)

    client = Groq(api_key=api_key)
    
    # Robust image URL creation
    if isinstance(image_data, bytes):
        b64_image = base64.b64encode(image_data).decode('utf-8')
        image_url = f"data:image/jpeg;base64,{b64_image}"
    elif hasattr(image_data, 'read'): # File-like object from Flask
        b64_image = base64.b64encode(image_data.read()).decode('utf-8')
        image_url = f"data:image/jpeg;base64,{b64_image}"
    elif not image_data.startswith('data:'):
        image_url = f"data:image/jpeg;base64,{image_data}"
    else:
        image_url = image_data

    try:
        completion = client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "Analyze this image and identify the vehicle number plate. Return ONLY the alphanumeric characters of the number plate. No spaces, no punctuation, no conversation. If no plate is found, respond with 'NO_PLATE'."
                        },
                        {
                            "type": "image_url",
                            "image_url": { "url": image_url }
                        }
                    ]
                }
            ],
            temperature=0,
            max_tokens=30,
        )

        detected_text = completion.choices[0].message.content.strip()
        print(f"Groq Raw Output: {detected_text}")
        return process_plate_text(detected_text, mode)

    except Exception as e:
        print(f"Groq API Error: {str(e)}")
        return {"error": f"Groq API Error: {str(e)}", "is_valid": False, "raw_text": "ERROR"}

def process_plate_text(raw_text, mode):
    """
    Validates and corrects the detected text.
    """
    raw_text_upper = raw_text.upper()

    # 0. Immediate Rejection (Negative Phrases)
    negative_phrases = ["NO VEHICLE", "NO PLATE", "NOT FOUND", "UNABLE TO DETECT", "SORRY", "CANNOT IDENTIFY", "NO NUMBER PLATE"]
    if any(phrase in raw_text_upper for phrase in negative_phrases):
        return {
            "raw_text": raw_text,
            "corrected_text": "NO PLATE DETECTED",
            "is_valid": False,
            "correction_applied": False,
            "mode": mode,
            "error": "No plate detected in image."
        }
        
    # 0.5 Length Check (Sanity)
    # If the AI returns a sentence like "The plate is...", stripping it creates a massive string.
    # Indian plates are max 10-12 chars.
    if len(raw_text) > 20 and " " in raw_text:
         return {
            "raw_text": raw_text,
            "corrected_text": "INVALID OUTPUT",
            "is_valid": False,
            "correction_applied": False,
            "mode": mode,
            "error": "AI returned conversational text instead of a plate."
        }

    # 1. Clean basic noise (keep alphanum and hyphens)
    cleaned_text = re.sub(r'[^A-Z0-9]', '', raw_text_upper) # Removed hyphen, usually strict alphanum is better for storage
    
    # 2. Auto-Correction Logic
    corrected_text = list(cleaned_text)
    correction_applied = False
    
    num_to_alpha = {'0': 'O', '1': 'I', '2': 'Z', '5': 'S', '8': 'B'}
    alpha_to_num = {'O': '0', 'I': '1', 'Z': '2', 'S': '5', 'B': '8'}
    
    # Heuristic: 10 chars (e.g. MH12AB1234)
    if len(corrected_text) == 10:
        # Pos 0,1: Alpha
        for i in [0, 1]:
            if corrected_text[i] in num_to_alpha:
                corrected_text[i] = num_to_alpha[corrected_text[i]]
                correction_applied = True
        # Pos 2,3: Num
        for i in [2, 3]:
            if corrected_text[i] in alpha_to_num:
                corrected_text[i] = alpha_to_num[corrected_text[i]]
                correction_applied = True
        # Pos 6-9: Num
        for i in range(6, 10):
             if corrected_text[i] in alpha_to_num:
                corrected_text[i] = alpha_to_num[corrected_text[i]]
                correction_applied = True
                
    final_text = "".join(corrected_text)
    
    # 3. Strict Indian Regex Validation
    # Format: [State(2)][District(1-2)][Series(0-2)][Unique(4)]
    # Examples: MH12AB1234, DL3C0001, UP32KU1749
    plate_pattern = re.compile(r'^[A-Z]{2}[0-9]{1,2}[A-Z]{0,3}[0-9]{4}$')
    
    is_valid = bool(plate_pattern.match(final_text))
    
    # Custom failure message for API catch
    error_msg = None
    if not is_valid:
        error_msg = "Indian no. plate not matched"

    return {
        "raw_text": raw_text,
        "corrected_text": final_text,
        "is_valid": is_valid,
        "correction_applied": correction_applied,
        "mode": mode,
        "error": error_msg
    }

def validate_plate_format(plate_text):
    # Backward compatibility wrapper if needed
    return True, "Valid"
