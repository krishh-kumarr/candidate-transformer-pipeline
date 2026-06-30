"""
Skills normalization and canonicalization utility.
Converts aliases and variations (e.g., Cpp, JS, ML) into canonical forms.
"""
from typing import Optional, List, Dict
from rapidfuzz import process, fuzz

CANONICAL_SKILLS_MAP: Dict[str, str] = {
    # C++
    "c++": "C++",
    "cpp": "C++",
    "c plus plus": "C++",
    "cplusplus": "C++",
    # JavaScript
    "js": "JavaScript",
    "javascript": "JavaScript",
    "java script": "JavaScript",
    "ecmascript": "JavaScript",
    # TypeScript
    "ts": "TypeScript",
    "typescript": "TypeScript",
    "type script": "TypeScript",
    # Python
    "py": "Python",
    "python": "Python",
    "python3": "Python",
    "python 3": "Python",
    # Java
    "java": "Java",
    # Golang
    "go": "Go",
    "golang": "Go",
    # C#
    "c#": "C#",
    "csharp": "C#",
    "c sharp": "C#",
    # Machine Learning / AI
    "ml": "Machine Learning",
    "machine learning": "Machine Learning",
    "ai": "Artificial Intelligence",
    "artificial intelligence": "Artificial Intelligence",
    "dl": "Deep Learning",
    "deep learning": "Deep Learning",
    "nlp": "Natural Language Processing",
    "natural language processing": "Natural Language Processing",
    "llm": "Large Language Models",
    "large language models": "Large Language Models",
    "genai": "Generative AI",
    "generative ai": "Generative AI",
    # Cloud & DevOps
    "k8s": "Kubernetes",
    "kubernetes": "Kubernetes",
    "aws": "AWS",
    "amazon web services": "AWS",
    "gcp": "GCP",
    "google cloud": "GCP",
    "google cloud platform": "GCP",
    "azure": "Microsoft Azure",
    "microsoft azure": "Microsoft Azure",
    "docker": "Docker",
    "ci/cd": "CI/CD",
    "cicd": "CI/CD",
    # Frameworks
    "react": "React",
    "reactjs": "React",
    "react.js": "React",
    "node": "Node.js",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "vue": "Vue.js",
    "vuejs": "Vue.js",
    "vue.js": "Vue.js",
    "next": "Next.js",
    "nextjs": "Next.js",
    "next.js": "Next.js",
    "angular": "Angular",
    "angularjs": "Angular",
    # Databases
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "mongo": "MongoDB",
    "mongodb": "MongoDB",
    "sql": "SQL",
    "mysql": "MySQL",
    "redis": "Redis",
    # Web & Languages
    "django": "Django",
    "html": "HTML",
    "html5": "HTML",
    "css": "CSS",
    "css3": "CSS",
    "git": "Git",
    "github": "GitHub",
    "rust": "Rust",
    "ruby": "Ruby",
}


def normalize_skill(raw_skill: Optional[str]) -> Optional[str]:
    """
    Canonicalizes a skill string.
    Never crashes on malformed input.
    """
    if not raw_skill or not isinstance(raw_skill, str):
        return None

    cleaned = raw_skill.strip()
    if not cleaned:
        return None

    lower_cleaned = cleaned.lower()

    # Exact map lookup
    if lower_cleaned in CANONICAL_SKILLS_MAP:
        return CANONICAL_SKILLS_MAP[lower_cleaned]

    # Fuzzy match against known aliases if score > 88
    best_match = process.extractOne(lower_cleaned, CANONICAL_SKILLS_MAP.keys(), scorer=fuzz.ratio)
    if best_match and best_match[1] >= 88:
        matched_key = best_match[0]
        return CANONICAL_SKILLS_MAP[matched_key]

    # Return title-cased or preserved clean name if no canonical alias found
    return cleaned if any(c.isupper() for c in cleaned) else cleaned.title()


def normalize_skills_list(skills: List[str]) -> List[str]:
    """Normalizes and deduplicates a list of skill strings."""
    if not skills or not isinstance(skills, list):
        return []

    normalized_set = set()
    result = []
    for skill in skills:
        norm = normalize_skill(skill)
        if norm:
            norm_lower = norm.lower()
            if norm_lower not in normalized_set:
                normalized_set.add(norm_lower)
                result.append(norm)
    return result
