"""Agente 1: analiza el perfil de un candidato usando reglas transparentes."""
import re

SKILL_CATALOG = {
    "python": ["python"], "flask": ["flask"], "django": ["django"],
    "sql": ["sql", "postgresql", "mysql", "sqlite"],
    "html": ["html"], "css": ["css"], "javascript": ["javascript", "js"],
    "react": ["react"], "git": ["git", "github"],
    "power bi": ["power bi", "powerbi"], "excel": ["excel"],
    "comunicación": ["comunicación", "comunicacion"],
    "trabajo en equipo": ["trabajo en equipo", "colaboración", "colaboracion"],
    "liderazgo": ["liderazgo"], "análisis de datos": ["análisis de datos", "analisis de datos"],
    "inglés": ["inglés", "ingles", "english"],
}

class ProfileAnalyzerAgent:
    name = "Agente analizador de perfiles"

    def analyze(self, candidate, offers):
        raw = candidate["skills"] or ""
        normalized = raw.lower()
        detected = []
        for skill, aliases in SKILL_CATALOG.items():
            if any(re.search(r"(?<!\\w)" + re.escape(alias) + r"(?!\\w)", normalized) for alias in aliases):
                detected.append(skill)
        # Conserva también habilidades escritas por el usuario aunque no estén en el catálogo.
        custom = [part.strip() for part in raw.split(",") if part.strip()]
        known_lower = {s.lower() for s in detected}
        for item in custom:
            if item.lower() not in known_lower and not any(item.lower() in aliases for aliases in SKILL_CATALOG.values()):
                detected.append(item)
        detected = list(dict.fromkeys(detected))

        offer_results = []
        for offer in offers:
            required = [s.strip() for s in offer["skills"].split(",") if s.strip()]
            required_norm = {s.lower() for s in required}
            candidate_norm = {s.lower() for s in detected}
            shared = sorted(required_norm & candidate_norm)
            missing = sorted(required_norm - candidate_norm)
            score = round(len(shared) / len(required_norm) * 100) if required_norm else 0
            offer_results.append({"offer": offer, "score": score, "shared": shared, "missing": missing})
        offer_results.sort(key=lambda item: item["score"], reverse=True)
        recommendations = []
        for item in offer_results[:3]:
            for skill in item["missing"]:
                if skill not in recommendations:
                    recommendations.append(skill)
        strengths = detected[:6]
        if not detected:
            summary = "El perfil aún no contiene habilidades suficientes para realizar un análisis."
        else:
            summary = f"Se identificaron {len(detected)} habilidades en el perfil."
        return {"agent": self.name, "candidate": candidate, "skills": detected,
                "strengths": strengths, "summary": summary,
                "best_offers": offer_results[:3], "recommended_skills": recommendations[:5]}
