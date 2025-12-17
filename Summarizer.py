import os
import requests
import json

def read_file(filepath):
    """Read different file types"""
    _, ext = os.path.splitext(filepath)
    
    try:
        if ext.lower() in ['.txt', '.md', '.py', '.js', '.html', '.css']:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        elif ext.lower() == '.pdf':
            # Requires PyPDF2: pip install PyPDF2
            import PyPDF2
            with open(filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                text = ''
                for page in reader.pages:
                    text += page.extract_text()
                return text
        elif ext.lower() in ['.docx']:
            # Requires python-docx: pip install python-docx
            import docx
            doc = docx.Document(filepath)
            return '\n'.join([para.text for para in doc.paragraphs])
        else:
            return "Unsupported file type"
    except Exception as e:
        return f"Error reading file: {str(e)}"

def summarize_with_ollama(text, model="llama3.2"):
    """Send text to Ollama for summarization"""
    
    prompt = f"""Please provide a concise summary of the following text. 
Focus on the main points and key takeaways.

Text:
{text}

Summary:"""
    
    url = "http://localhost:11434/api/generate"
    
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        result = response.json()
        return result.get('response', 'No response generated')
    except requests.exceptions.ConnectionError:
        return "Error: Cannot connect to Ollama. Make sure it's running (try 'ollama serve')"
    except Exception as e:
        return f"Error: {str(e)}"

def summarize_file(filepath, model="llama3.2"):
    """Main function to summarize a file"""
    
    if not os.path.exists(filepath):
        print(f"Error: File '{filepath}' not found")
        return
    
    print(f"\n Reading file: {filepath}")
    content = read_file(filepath)
    
    if content.startswith("Error") or content == "Unsupported file type":
        print(content)
        return
    
    print(f"✓ File read successfully ({len(content)} characters)")
    print(f"\n Generating summary using {model}...\n")
    
    summary = summarize_with_ollama(content, model)
    
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(summary)
    print("=" * 60)
    
    # Optionally save summary
    save = input("\n💾 Save summary to file? (y/n): ")
    if save.lower() == 'y':
        output_file = filepath + '.summary.txt'
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(summary)
        print(f"✓ Summary saved to: {output_file}")

def main():
    print("=" * 60)
    print("LOCAL FILE SUMMARIZER WITH OLLAMA")
    print("=" * 60)
    
    # Option 1: Single file
    filepath = input("\n📁 Enter file path (or drag & drop): ").strip().strip('"').strip("'")
    
    # Option 2: Choose model
    print("\nAvailable models:")
    print("1. llama3.2 ")
    print("2. gemma3 ")
    print("3. tinyllama")
    
    model_choice = input("Choose model (1/2/3) [default: 1]: ").strip() or "1"
    
    models = {
        "1": "llama3.2",
        "2": "gemma3", 
        "3": "tinyllama"
    }
    
    model = models.get(model_choice, "llama3.2")
    
    summarize_file(filepath, model)
    
    # Continue with more files?
    while True:
        another = input("\n Summarize another file? (y/n): ")
        if another.lower() != 'y':
            break
        filepath = input("Enter file path: ").strip().strip('"').strip("'")
        summarize_file(filepath, model)
    
    print("\n Done! Thanks for using the summarizer.")

if __name__ == "__main__":
    main()