"""
Ram Assistant Bot — skills system (Muse jaisa seekhna)

Ram /sikhao se skill sikhata hai. Har skill ek SKILL.md file hai:

  # skill-name
  Description: ye skill kya karti hai
  When to use: kab use karni hai
  Instructions:
  ...jo karna hai, step by step...

Bot startup par saari skills load hoti hain, aur har message par dobara
load hoti hain — isliye /sikhao se sikhayi hui skill turant live ho jati
hai, restart ki zaroorat nahi. Ram ka sawal aane par bot pehle skills me
match dhoondhta hai (naam/description ke keywords), phir knowledge base,
phir (agar Gemini key hai) brain — warna note save kar leta hai.

Matching jaan-boojh kar simple rakhi hai (keyword overlap, koi ML nahi),
taaki PC aur Render dono par bina extra dependency ke chale.
"""

import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SKILLS_DIR = os.path.join(BASE_DIR, "skills")

_STOPWORDS = set(
    """ka ki ke ko se ne me main mein aur or the a an is are was were to of in on
    for with kya hai hain ho karo karna chahiye batao mujhe mera meri mere tum
    tumhara apna apne ye yeh wo woh jo jise jiska kaisa kaise kab kahan kaun
    kyu kyun bhi hi to ye wo naya nahi wala wali wale hua hui hue raha rahi
    rahe tha thi the ab abhi phir kar gaya gayi gaye ja jao lo le de do tak
    baad pehle aaj kal""".split()
)


def _parse_skill_md(text):
    """SKILL.md text ko dict me badlo. Dono styles chalte hain:
    'Description: ...' ya '## Description'."""
    skill = {"name": "", "description": "", "when": "", "instructions": ""}
    section = None
    for raw_line in text.splitlines():
        line = raw_line.strip()
        low = line.lower()
        if line.startswith("# ") and not skill["name"]:
            skill["name"] = line[2:].strip()
            section = None
        elif low in ("## description", "## about") or low.startswith("description:"):
            skill["description"] = line.split(":", 1)[1].strip() if ":" in line else ""
            section = "description"
        elif low in ("## when to use", "## when") or low.startswith("when to use:"):
            skill["when"] = line.split(":", 1)[1].strip() if ":" in line else ""
            section = "when"
        elif low in ("## instructions", "## steps", "## how to use") or low.startswith("instructions:"):
            section = "instructions"
        elif section == "instructions":
            skill["instructions"] += raw_line + "\n"
        elif section == "description" and line:
            skill["description"] += " " + line
        elif section == "when" and line:
            skill["when"] += " " + line
    skill["name"] = skill["name"].strip()
    skill["description"] = skill["description"].strip()
    skill["when"] = skill["when"].strip()
    skill["instructions"] = skill["instructions"].strip()
    return skill


def load_skills():
    """skills/ folder ki saari SKILL.md files load karo."""
    skills = []
    if not os.path.isdir(SKILLS_DIR):
        return skills
    for fname in sorted(os.listdir(SKILLS_DIR)):
        if not fname.endswith(".md"):
            continue
        path = os.path.join(SKILLS_DIR, fname)
        try:
            with open(path, encoding="utf-8") as f:
                skill = _parse_skill_md(f.read())
        except Exception:
            continue
        if skill.get("name"):
            skill["file"] = fname
            skills.append(skill)
    return skills


def _tokens(text):
    toks = re.findall(r"[a-z0-9]+", text.lower())
    return [t for t in toks if t not in _STOPWORDS and len(t) > 1]


def match_skill(text, skills):
    """User ke text se best matching skill dhoondho, warna None.

    Scoring: naam ke token ka match = 3 points, description/when ke
    token ka match = 1 point, poora naam substring ho to +5.
    Match tabhi jab naam ka kam se kam ek token mile, ya description
    ke 3+ token milen — taaki 'naya', 'nahi' jaise aam shabdon par
    galat skill na khul jaye.
    """
    words = set(_tokens(text))
    if not words:
        return None
    best = None
    best_score = 0
    best_name = 0
    best_desc = 0
    for sk in skills:
        name_toks = set(_tokens(sk["name"].replace("-", " ")))
        desc_toks = set(_tokens(sk.get("description", "") + " " + sk.get("when", "")))
        name_score = 3 * len(words & name_toks)
        if sk["name"].lower().replace("-", " ") in text.lower():
            name_score += 5
        desc_score = len(words & desc_toks)
        total = name_score + desc_score
        if total > best_score:
            best, best_score, best_name, best_desc = sk, total, name_score, desc_score
    if best is None:
        return None
    if best_name >= 3 or best_desc >= 3:
        return best
    return None


def find_skill(name, skills):
    """Naam se ek skill dhoondho — exact slug, phir substring, phir match."""
    want = name.strip().lower().replace(" ", "-")
    for sk in skills:
        if sk["name"].lower() == want:
            return sk
    for sk in skills:
        if want in sk["name"].lower():
            return sk
    return match_skill(name, skills)


def _slug(name):
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return slug or "skill"


def teach_skill(name, instructions):
    """Nayi skill save karo — skills/<slug>.md. Return (slug, path)."""
    slug = _slug(name)
    os.makedirs(SKILLS_DIR, exist_ok=True)
    text = (
        f"# {slug}\n\n"
        f"Description: Ram ki sikhayi hui skill — {name}.\n\n"
        f"When to use: jab Ram {name} ke baare me poochhe.\n\n"
        f"Instructions:\n{instructions.strip()}\n"
    )
    path = os.path.join(SKILLS_DIR, f"{slug}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return slug, path


def format_skill(sk):
    """Ek skill ko /skill command ke jawab me dikhane layak banao."""
    parts = [f"🎓 Skill: {sk['name']}"]
    if sk.get("description"):
        parts.append(f"\n{sk['description']}")
    if sk.get("when"):
        parts.append(f"\nKab use karein: {sk['when']}")
    if sk.get("instructions"):
        parts.append(f"\nInstructions:\n{sk['instructions']}")
    return "\n".join(parts)


def format_skill_list(skills):
    """Saari skills ki list — /skills command ke liye."""
    if not skills:
        return (
            "🎓 Abhi koi skill nahi sikhayi gayi hai.\n\n"
            "Sikhao aise: /sikhao <naam> | <instructions>\n"
            "Jaise: /sikhao hashtag | Har video ke liye 5 hashtags do, "
            "English me, # se shuru."
        )
    lines = ["🎓 Skills (jo maine seekhi hain):", ""]
    for sk in skills:
        desc = sk.get("description", "")
        lines.append(f"• {sk['name']}" + (f" — {desc}" if desc else ""))
    lines.append("\n/skill <naam> se ek skill dekho.")
    lines.append("/sikhao <naam> | <instructions> se nayi skill sikhao.")
    return "\n".join(lines)
