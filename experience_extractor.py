import re

def extract_experience(text):
    match = re.findall(r'(\d+)\s+years', text)
    return max(map(int, match)) if match else 0
