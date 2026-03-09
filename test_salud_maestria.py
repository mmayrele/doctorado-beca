#!/usr/bin/env python
"""
Test: Usuario con promedio 90, área salud, busca maestría nacional
"""
import os
import sys
import subprocess

# Cargar .env
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "python-dotenv", "-q"])
    from dotenv import load_dotenv
    load_dotenv()

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
OPENAI_MODEL = os.getenv('OPENAI_MODEL')

if OPENAI_API_KEY:
    os.environ['OPENAI_API_KEY'] = OPENAI_API_KEY
    os.environ['OPENAI_MODEL'] = OPENAI_MODEL or 'gpt-4o-mini'

sys.path.insert(0, 'becas_rd')
from becas_rd.assistant import ScholarshipAssistant

assistant = ScholarshipAssistant(docs_paths=[], use_demo_scholarships=True)

# Profile del usuario
profile = {
    "programa_interes": "Salud",
    "promedio_academico": 90.0,
    "edad": 30,
    "score_documental": 60.0,
    "tipo_beca": "nacional",  # ← IMPORTANTE: filtra solo nacionales
    "nivel_estudio": "maestria",  # ← IMPORTANTE: filtra solo maestrías
}

question = "Tengo un promedio de 90, soy del área de salud, quiero una maestría nacional. ¿Cuál me recomiendas?"

print("=" * 80)
print("👤 PERFIL DEL USUARIO")
print("=" * 80)
print(f"Programa: {profile['programa_interes']}")
print(f"Promedio: {profile['promedio_academico']}")
print(f"Edad: {profile['edad']} años")
print(f"Expediente: {profile['score_documental']}%")
print(f"Tipo: {profile['tipo_beca']}")
print(f"Nivel: {profile['nivel_estudio']}")
print(f"\nPregunta: {question}\n")

# Get recommendations
recs = assistant.recommend_scholarships(
    question=question,
    applicant_context=profile,
    top_k=3,
)

print("=" * 80)
print("🎓 RECOMENDACIONES")
print("=" * 80)
if recs:
    for i, rec in enumerate(recs, 1):
        emoji = "✅" if "alta" in rec.fit_label else "⚠️"
        print(f"\n{i}. {rec.title}")
        print(f"   Score: {rec.score:.0f} - {emoji} {rec.fit_label}")
        if rec.reasons:
            print(f"   Ventajas: {rec.reasons[0]}")
        if rec.gaps:
            print(f"   Limitaciones: {rec.gaps[0]}")
else:
    print("❌ No hay recomendaciones disponibles")

print("\n" + "=" * 80)
print("💬 RESPUESTA DE OPENAI")
print("=" * 80)

answer = assistant.answer(
    question=question,
    applicant_context=profile,
)

if OPENAI_API_KEY:
    print(f"\n{answer.answer}")
else:
    print("⚠️ OpenAI no configurado. Ejecuta con .env válido para obtener respuesta personalizada.\n")
    print("Comando:")
    print("  python test_salud_maestria.py")
