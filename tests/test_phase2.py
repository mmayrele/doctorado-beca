"""
Test rápido: Fase 2 - Entrenar con datos de becas
Valida que la generación y etiquetado de becas funciona.
"""

import sys
from pathlib import Path

# Agregar parent dir
sys.path.insert(0, str(Path(__file__).resolve().parent))

print("=" * 80)
print("FASE 2: Entrenar Modelo con Datos Etiquetados por Beca")
print("=" * 80)

try:
    print("\n[1/3] Importando módulos...")
    from becas_rd.data_generation import GenerationConfig, generate_synthetic_data_with_scholarship_targets
    from becas_rd.scholarships_offerings import generate_demo_scholarships_catalog
    print("     ✅ Módulos importados exitosamente")
    
    print("\n[2/3] Generando dataset sintético con etiquetas de beca...")
    config = GenerationConfig(n_samples=500, random_state=42)  # Más pequeño para testing
    df = generate_synthetic_data_with_scholarship_targets(config)
    print(f"     ✅ Dataset generado: {len(df)} filas")
    
    # Mostrar datos
    print("\n     📊 Primeras filas del dataset:")
    print(df[["edad", "promedio_academico", "tipo_beca", "nivel_estudio", "scholarship_id", "scholarship_fit_score"]].head())
    
    # Estadísticas
    print("\n     📈 Estadísticas:")
    print(f"        - Total de postulantes: {len(df)}")
    print(f"        - Score fit promedio: {df['scholarship_fit_score'].mean():.3f}")
    print(f"        - Elegibles internacionales: {df['eligible_for_international'].sum()}")
    
    # Distribución de becas
    print("\n     📚 Distribución de becas asignadas:")
    dist = df['scholarship_id'].value_counts()
    for beca_id, count in dist.items():
        pct = (count / len(df)) * 100
        print(f"        - {beca_id}: {count} ({pct:.1f}%)")
    
    print("\n" + "=" * 80)
    print("✅ VALIDACIÓN EXITOSA - Sistema de etiquetado de becas funciona")
    print("=" * 80)
    
    # Guardar un sample
    df.to_csv("data/phase2_sample.csv", index=False)
    print(f"\n📁 Sample guardado en: data/phase2_sample.csv")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
