# Resume Screening with NLP

Classifies resumes into job categories using Sentence-BERT embeddings and an SVM classifier, with a small web app on top.

## How it works

1.⁠ ⁠Resume text is converted into Sentence-BERT embeddings.
2.⁠ ⁠An SVM classifier predicts one of 24 job categories.
3.⁠ ⁠The frontend sends a resume to the backend and shows the predicted category.

## Project structure

    backend/       app.py, trained model.pkl, Resume.csv (Git LFS)
    frontend/      index.html, script.js, style.css
    data_resume/   resume PDFs, one folder per job category
    resume.ipynb   data exploration and model training
    requirements.txt

## Setup

    git lfs install
    git clone https://github.com/amrutanka2024/Resume_screening-with-nlp.git
    cd Resume_screening-with-nlp
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Git LFS is needed to download the real backend/Resume.csv.

## Run

    python backend/app.py

Then open frontend/index.html in your browser.

## Tech stack

Python, Sentence-BERT, scikit-learn (SVM), Pandas, NumPy, HTML, CSS, JavaScript

## Dataset

About 2,500 resumes across 24 job categories.

## Author

Amrutanka Das
