from flask import Flask, render_template, request, redirect, url_for
from plagiarism_checker import ArxivScraper, PlagiarismChecker, extract_text_from_pdf
import os

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def home():
    return render_template("home.html")

@app.route('/index')
def index():
    return render_template("index.html")
   
@app.route('/check', methods=['POST'])
def check():
 if request.method == 'POST':
        pdf_file = request.files['pdf_file']
        pdf_path = f"./uploads/{pdf_file.filename}"
        pdf_file.save(pdf_path)

        # Extract text from the uploaded PDF
        pdf_text = extract_text_from_pdf(pdf_path)

        # Initialize the PlagiarismChecker and extract keywords
        checker = PlagiarismChecker()
        keywords = checker.extract_keywords(pdf_text)
        query = ' '.join(keywords)  # Use extracted keywords to create a query
        print(query)

        # Fetch relevant papers using ArxivScraper
        scraper = ArxivScraper()
        papers = scraper.fetch_papers(query)

        # Check for patchwork plagiarism by comparing segments
        results, average_similarity, contributions = checker.check_similarity(pdf_text, papers)
        print(results, average_similarity,contributions)
        return render_template('results.html', results=results, average_similarity=average_similarity, contributions=contributions)
 


if __name__ == '__main__':
    app.run(debug=True)
