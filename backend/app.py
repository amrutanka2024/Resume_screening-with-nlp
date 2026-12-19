import pickle
import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize

# Load embedder (seperate from pickle)
sbert_model = SentenceTransformer('all-mpnet-base-v2')

# Load classifier
with open('model.pkl', 'rb') as f:
    model = pickle.load(f)

# Category mapping 
category_mapping = {
    0: 'ACCOUNTANT',
    1: 'ADVOCATE',
    2: 'AGRICULTURE',
    3: 'APPAREL',
    4: 'ARTS',
    5: 'AUTOMOBILE',
    6: 'AVIATION',
    7: 'BANKING',
    8: 'BPO',
    9: 'BUSINESS-DEVELOPMENT',
    10: 'CHEF',
    11: 'CONSTRUCTION',
    12: 'CONSULTANT',
    13: 'DESIGNER',
    14: 'DIGITAL-MEDIA',
    15: 'ENGINEERING',
    16: 'FINANCE',
    17: 'FITNESS',
    18: 'HEALTHCARE',
    19: 'HR',
    20: 'INFORMATION-TECHNOLOGY',
    21: 'PUBLIC-RELATIONS',
    22: 'SALES',
    23: 'TEACHER'
}
ROLE_MAP = {
        "ACCOUNTANT": "FINANCE",
        "BANKING": "FINANCE",
        "FINANCE": "FINANCE",
        "ENGINEERING": "INFORMATION-TECHNOLOGY",
        "INFORMATION-TECHNOLOGY": "INFORMATION-TECHNOLOGY",
        "HR": "HR",
        "SALES": "SALES",
        "BUSINESS-DEVELOPMENT": "SALES",
        "DESIGNER": "DESIGNER",
        "PUBLIC-RELATIONS": "SALES",
        "TEACHER": "TEACHER",
        "HEALTHCARE": "HEALTHCARE",
    "ARTS": "ARTS",
    "AVIATION": "AVIATION",
    "AUTOMOBILE": "AUTOMOBILE",
    "AGRICULTURE": "AGRICULTURE",
    "CHEF": "CHEF",
    "CONSTRUCTION": "CONSTRUCTION",
    "CONSULTANT": "CONSULTANT",
    "APPAREL": "APPAREL",
    "ADVOCATE": "ADVOCATE",
    "BPO": "BPO",
    "FITNESS": "FITNESS",
    "DIGITAL-MEDIA": "DIGITAL-MEDIA",
    }

# Request format
class InputData(BaseModel):
    resume: str
    job_description: str


# ---------- CORE FUNCTIONS ---------- 

#  ***************** SKILL MAPPING  ***************** 

CATEGORY_SKILLS = {
    "INFORMATION-TECHNOLOGY": [
        "python", "java", "sql", "machine learning", "api development",
        "django", "flask", "react", "nodejs", "aws", "docker", "kubernetes",
        "data structures", "algorithms", "git", "restful api",
        "typescript", "graphql", "terraform", "microservices", "ci/cd pipelines",
        "nosql", "mongodb", "redshift", "pytorch", "tensorflow", "opencv",
        "linux administration", "shell scripting", "unit testing", "agile scrum"
    ],
    "FINANCE": [
        "financial statement analysis", "financial modeling", "budgeting", "forecasting",
        "accounting", "tax planning", "auditing", "balance sheet",
        "profit and loss", "cash flow", "investment analysis", "tally",
        "sap fico", "ifrs standards", "gaap compliance", "variance analysis",
        "corporate finance", "mergers and acquisitions", "equity research",
        "risk assessment", "treasury management", "advanced excel vba", "quickbooks"
    ],
    "HR": [
        "recruitment", "talent acquisition", "employee engagement",
        "payroll management", "hr policies", "onboarding", "performance review",
        "labor law", "workforce planning", "compensation",
        "hris administration", "succession planning", "conflict resolution",
        "dei strategy", "employee relations", "applicant tracking systems",
        "training and development", "exit interviews", "organizational culture", "workday"
    ],
    "SALES": [
        "lead generation", "negotiation", "crm", "client handling",
        "sales strategy", "target achievement", "cold calling",
        "pipeline management", "b2b sales", "revenue growth",
        "key account management", "solution selling", "sales enablement",
        "market penetration", "sales forecasting", "territory management",
        "closing techniques", "customer acquisition", "b2c sales", "salesforce"
    ],
    "DESIGNER": [
        "photoshop", "illustrator", "ui/ux design", "figma", "adobe xd",
        "wireframing", "prototyping", "typography", "brand identity", "canva",
        "after effects", "indesign", "motion graphics", "interaction design",
        "design systems", "sketch", "user research", "usability testing",
        "visual storytelling", "color theory", "vector art"
    ],
    "AVIATION": [
        "pilot license", "atpl", "cpl", "aircraft navigation",
        "air traffic control", "flight operations", "cockpit procedures",
        "meteorology", "instrument rating", "aviation regulations",
        "ramp operations","hazardous materials"
    ],
    "HEALTHCARE": [
        "patient care", "medical records", "clinical diagnosis",
        "clinical experience", "patient assessment", "medical terminology",
        "healthcare compliance", "vital signs", "medication administration",
        "electronic health records", 
    ],
    "TEACHER": [
        "curriculum development", "lesson planning", "classroom management",
        "student assessment", "teaching methodology", "e-learning",
        "educational technology", "differentiated instruction",
        "special education", "pedagogy", "literacy development",
    ],
    "ENGINEERING": [
        "autocad", "matlab", "circuit design", "project management",
        "technical drawing", "solidworks", "finite element analysis",
        "mechanical design", "electrical engineering", "plc programming",
        "revit bim", "ansys", "six sigma", "lean manufacturing",
    ],
    "ARTS": [
        "sketching", "oil painting", "watercolor", "photography",
        "adobe creative suite", "portfolio development", "art direction",
        "sculpture", "digital illustration", "art history",
        "calligraphy", "exhibition design", "character design", "concept art",
        "mixed media", "printmaking", "storyboarding", "fine arts",
        "color grading", "visual communication"
    ],
    "AUTOMOBILE": [
        "vehicle diagnostics", "engine repair", "transmission repair",
        "automotive electronics", "obd scanning", "brake systems",
        "suspension repair", "auto cad", "vehicle inspection",
        "hybrid technology", "ev drivetrain", "battery management",
        "wheel alignment", "preventive maintenance", "car detailing",
        "body shop management", "spare parts management", "fleet maintenance"
    ],
    "CHEF": [
        "menu planning", "food preparation", "culinary techniques",
        "food safety certification", "kitchen management", "haccp",
        "inventory management", "pastry making", "food costing",
        "molecular gastronomy", "plating techniques", "sous-vide",
        "baking and confectionery", "fine dining", "butchery",
        "catering operations", "global cuisines", "allergen awareness"
    ],
    "AGRICULTURE": [
        "crop management", "soil science", "irrigation systems",
        "pest control", "agricultural machinery", "harvesting techniques",
        "fertilizer application", "farm management", "greenhouse management",
        "hydroponics", "organic farming", "precision agriculture",
        "livestock management", "seed technology", "agronomy",
        "agribusiness", "water conservation", "sustainable farming"
    ],
    "DIGITAL-MEDIA": [
        "social media marketing", "content creation", "seo optimization",
        "video editing", "adobe premiere", "google analytics",
        "email marketing", "influencer marketing", "copywriting",
        "performance marketing", "growth hacking", "ppc advertising",
        "google ads", "content strategy", "brand storytelling",
        "cms management", "digital advertising", "podcast production"
    ],
    "CONSTRUCTION": [
        "blueprint reading", "structural analysis", "quantity surveying",
        "site supervision", "construction management", "autocad",
        "building codes", "cost estimation", "safety compliance",
        "project scheduling", "civil engineering", "contract administration",
        "material procurement", "quality assurance", "land surveying",
        "concrete technology", "infrastructure development"
    ],
    "BANKING": [
        "financial analysis", "loan processing", "risk management",
        "credit analysis", "banking regulations", "kyc compliance",
        "treasury management", "wealth management", "portfolio management",
        "anti-money laundering", "retail banking", "investment banking",
        "trade finance", "mortgage lending", "financial modeling",
        "asset management", "commercial banking", "audit compliance"
    ],
    "CONSULTANT": [
        "business strategy", "management consulting", "data analysis",
        "stakeholder management", "process improvement", "change management",
        "business development", "market analysis", "presentation skills",
        "lean startup", "gap analysis", "strategic planning",
        "digital transformation", "benchmarking", "swot analysis",
        "organizational design", "data visualization", "tableau"
    ],
    "FITNESS": [
        "personal training", "nutrition planning", "workout programming",
        "strength conditioning", "sports medicine", "anatomy knowledge",
        "fitness assessment", "group fitness instruction", "cpr certification",
        "biomechanics", "weight management", "yoga instruction",
        "high-intensity interval training", "rehabilitation", "kinesiology",
        "functional training", "lifestyle coaching"
    ],
    "ADVOCATE": [
        "legal research", "court procedures", "legal drafting",
        "litigation", "client counseling", "contract law",
        "criminal law", "civil litigation", "legal documentation",
        "intellectual property", "arbitration", "mediation",
        "corporate law", "legal compliance", "case management",
        "legal ethics", "administrative law", "constitutional law"
    ],
    "APPAREL": [
        "fashion design", "textile knowledge", "pattern making",
        "garment construction", "merchandising", "fashion illustration",
        "trend forecasting", "fabric sourcing", "production planning",
        "quality control", "draping", "sustainable fashion",
        "costing", "3d garment design", "clo 3d", "garment tech pack",
        "retail merchandising", "visual merchandising"
    ],
    "BPO": [
        "customer service", "inbound calling", "outbound calling",
        "data entry", "crm software", "complaint resolution",
        "chat support", "email support", "quality assurance",
        "technical support", "back office operations", "nps improvement",
        "workflow management", "call monitoring", "up-selling",
        "soft skills", "service level agreement"
    ],
    "PUBLIC-RELATIONS": [
        "media relations", "press release writing", "brand management",
        "crisis communication", "event management", "public speaking",
        "stakeholder communication", "social media pr", "reputation management",
        "media monitoring", "corporate communications", "thought leadership",
        "press kit development", "internal communications", "speechwriting",
        "strategic networking", "media pitching"
    ],
    "BUSINESS-DEVELOPMENT": [
        "market research", "client acquisition", "business strategy",
        "partnership development", "revenue generation", "proposal writing",
        "competitive analysis", "networking", "contract negotiation",
        "go-to-market strategy", "sales funnel management", "pitch decks",
        "strategic alliances", "client relationship management",
        "account management", "bidding process", "brand development"
    ],
    "ACCOUNTANT": [
        "tally erp", "financial reporting", "tax filing", "gst",
        "accounts payable", "accounts receivable", "bank reconciliation",
        "balance sheet preparation", "audit support", "bookkeeping",
        "fixed asset accounting", "general ledger", "vat compliance",
        "cost accounting", "payroll accounting", "sap", "microsoft dynamics",
        "financial statement preparation", "internal controls"
    ]
}

#  ***************** SKILL EXTRACTION  ***************** 

def extract_skills(text, role):

    if role not in CATEGORY_SKILLS:
        return []

    skills = CATEGORY_SKILLS[role]

    return [skill for skill in skills if skill.lower() in text.lower()]


# ***************** CORE FUNCTIONS ***************** 

def get_match_score(resume, job_desc, role):

    # Semantic similarity
    emb1 = sbert_model.encode([resume])
    emb2 = sbert_model.encode([job_desc])

    semantic_score = float(cosine_similarity(emb1, emb2)[0][0])

    # Skill overlap (based on role)
    if role is None:
        resume_skills = set()
        job_skills = set()
    else:
        resume_skills = set(extract_skills(resume, role))
        job_skills = set(extract_skills(job_desc, role))

    if len(job_skills) == 0:
        skill_overlap = 0
    else:
        skill_overlap = len(resume_skills & job_skills) / len(job_skills)

    final_score = (0.7 * semantic_score) + (0.3 * skill_overlap)

    return float(round(final_score * 100, 2))


def get_prediction(text):
    emb = sbert_model.encode([text])
    emb = normalize(emb)
    predicted_index = int(model.predict(emb)[0])  # convert numpy.int64 → int
    return category_mapping.get(predicted_index, "UNKNOWN")  # return string directly

def get_confidence(text):
    emb = sbert_model.encode([text])
    emb = normalize(emb)
    probs = model.predict_proba(emb)[0]
    return round(float(np.max(probs)), 2)


def get_feedback(resume, job_desc, predicted_role):

    if predicted_role is None:
        return {
            "missing_skills": [],
            "suggestions": ["Role not supported for skill analysis"]
        }

    resume_skills = set(extract_skills(resume, predicted_role))
    job_skills = set(extract_skills(job_desc, predicted_role))

    missing = list(job_skills - resume_skills)

    import random
    templates = [
        "Consider strengthening your profile by showcasing hands-on experience involving {skill}.",
        "We recommend highlighting past projects, certifications, or coursework tangibly related to {skill}.",
        "To stand out for this role and bypass ATS filters, specifically emphasize any targeted familiarity you have with {skill}.",
        "Your profile would benefit from adding specific examples, KPIs, or metrics demonstrating your {skill} application.",
        "A lack of {skill} might hurt your placement odds; consider acquiring a basic certification and listing it prominently.",
        "Ensure that {skill} is interwoven into your role descriptions rather than just placing it in a skills list."
    ]
    suggestions = [
        random.choice(templates).format(skill=skill.title())
        for skill in missing[:4]  # Limit to top 4 to avoid overwhelming the user
    ]
    
    if len(missing) > 0:
        suggestions.append("Overall Recommendation: The ATS explicitly scans for these missing keywords. Consider adapting your resume terminology to closer mirror the job description's verbiage.")
    else:
        suggestions.append("Your skills strongly mirror the job description. Focus on emphasizing the scale and impact (metrics, revenue, efficiency) of your past achievements to stand out further.")

    return {
        "missing_skills": missing,
        "suggestions": suggestions
    }
#  ***************** FASTAPI  ***************** 

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/analyze")
def analyze(data: InputData):

    role = get_prediction(data.resume)
    mapped_role = ROLE_MAP.get(role, None)

    match_score = get_match_score(data.resume, data.job_description, mapped_role)
    confidence = get_confidence(data.resume)

    import re
    clean_resume = re.sub(r'\s+', ' ', data.resume).strip()
    snippet = clean_resume[:180] + "..." if len(clean_resume) > 180 else clean_resume
    
    summary_text = f"This profile aligns predominantly as a {role} candidate. " \
                   f"Extracted Profile Context: '{snippet}'"

    return {
        "match_score": float(match_score),
        "predicted_role": role,
        "confidence": float(confidence),
        "analysis": get_feedback(data.resume, data.job_description, mapped_role),
        "summary": summary_text
    }

import pdfplumber
from fastapi import UploadFile, File
@app.post("/extract-pdf")
async def extract_pdf(file: UploadFile = File(...)):
    with pdfplumber.open(file.file) as pdf:
        text = ""
        for page in pdf.pages:
            text += page.extract_text() or ""
    return {"text": text}

