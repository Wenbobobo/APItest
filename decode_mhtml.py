import quopri
import re

input_file = r"d:\zWenbo\AI\Work\APItest\大模型服务平台百炼控制台.mhtml"
output_file = r"d:\zWenbo\AI\Work\APItest\decoded_docs.html"

def decode_mhtml():
    try:
        with open(input_file, 'rb') as f:
            content = f.read()
        
        # MHTML is multipart, but often the main content is the first or second part.
        # We'll just try to decode the whole thing as quoted-printable for now, 
        # or find the html part.
        # A simple approach is to decode the whole byte stream if it looks like QP.
        # But MHTML has headers.
        
        # Let's just decode the whole thing as QP, ignoring headers for a moment, 
        # or better, just treat it as a text file and decode QP sequences.
        
        decoded_content = quopri.decodestring(content)
        
        # Try to decode to utf-8 string
        try:
            text = decoded_content.decode('utf-8')
        except UnicodeDecodeError:
            # Fallback to gbk or latin1 if utf-8 fails, but it said utf-8 in headers
            text = decoded_content.decode('utf-8', errors='ignore')
            
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(text)
            
        print(f"Successfully decoded to {output_file}")
        
    except Exception as e:
        print(f"Error decoding: {e}")

if __name__ == "__main__":
    decode_mhtml()
