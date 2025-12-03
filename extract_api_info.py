import re

input_file = r"d:\zWenbo\AI\Work\APItest\decoded_docs.html"

def extract_info():
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Look for all /api/v1/ paths
    print("--- API v1 Paths ---")
    api_paths = re.findall(r'/api/v1/[a-zA-Z0-9/_.-]+', content)
    for path in set(api_paths):
        print(path)

    # Look for specific keywords in URLs
    print("\n--- Other Interesting URLs ---")
    keywords = ["knowledge", "memory", "upload", "file"]
    for word in keywords:
        matches = re.findall(r'https?://[^\s"]*' + word + r'[^\s"]*', content)
        for m in set(matches):
            print(f"Found {word} URL: {m}")

if __name__ == "__main__":
    extract_info()
