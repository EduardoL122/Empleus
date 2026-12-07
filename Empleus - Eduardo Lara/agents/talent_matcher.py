"""Agente 2: clasifica candidatos para una vacante y explica cada resultado."""

class TalentMatchingAgent:
    name = "Agente de selección y compatibilidad"

    def match(self, offer, candidates):
        required = {part.strip().lower() for part in offer["skills"].split(",") if part.strip()}
        results = []
        for candidate in candidates:
            skills = {part.strip().lower() for part in candidate["skills"].split(",") if part.strip()}
            shared = sorted(required & skills)
            missing = sorted(required - skills)
            score = round(len(shared) / len(required) * 100) if required else 0
            if score >= 75:
                level = "Alta compatibilidad"
                explanation = "El perfil cubre la mayoría de las habilidades solicitadas."
            elif score >= 40:
                level = "Compatibilidad media"
                explanation = "El perfil coincide parcialmente; conviene revisar las habilidades faltantes."
            else:
                level = "Compatibilidad inicial"
                explanation = "Hay pocas habilidades coincidentes; se recomienda una revisión adicional."
            results.append({"candidate": candidate, "score": score, "shared": shared,
                            "missing": missing, "level": level, "explanation": explanation})
        results.sort(key=lambda item: (item["score"], item["candidate"]["name"].lower()), reverse=True)
        return results
