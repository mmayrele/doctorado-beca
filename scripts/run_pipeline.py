#!/usr/bin/env python3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from becas_rd.assistant import chat_assistant
from becas_rd.data_generation import GenerationConfig, save_synthetic_dataset_with_scholarships
from becas_rd.modeling import predict_eligibility, train_models
from becas_rd.report_assets import export_report_assets


def main() -> None:
    data_path = Path("data/synthetic_becas_rd.csv")
    cfg = GenerationConfig(n_samples=20000, random_state=42)
    
    print("=" * 70)
    print("FASE 2: Entrenar Modelo con Datos Etiquetados por Beca")
    print("=" * 70)
    
    # [1] Generar dataset enriquecido con etiquetas de beca
    print("\n[1/5] Generando dataset sintético con etiquetas de beca...")
    df = save_synthetic_dataset_with_scholarships(data_path, cfg)
    print(f"     ✅ Dataset generado: {len(df)} filas")
    
    # Mostrar estadísticas de distribución de becas
    print("\n     📊 Distribución de becas asignadas:")
    scholarship_dist = df["scholarship_id"].value_counts()
    for beca_id, count in scholarship_dist.items():
        pct = (count / len(df)) * 100
        print(f"        - {beca_id}: {count} ejemplos ({pct:.1f}%)")
    
    # Score de compatibilidad
    print(f"\n     📈 Estadísticas de fit score:")
    print(f"        - Min: {df['scholarship_fit_score'].min():.3f}")
    print(f"        - Max: {df['scholarship_fit_score'].max():.3f}")
    print(f"        - Media: {df['scholarship_fit_score'].mean():.3f}")
    print(f"        - Mediana: {df['scholarship_fit_score'].median():.3f}")
    
    eligible_intl = df["eligible_for_international"].sum()
    print(f"\n     🌍 Elegibles para internacionales: {eligible_intl} ({eligible_intl/len(df)*100:.1f}%)")

    # [2] Entrenar modelos (mismo que antes, pero con datos enriquecidos)
    print("\n[2/5] Entrenando modelos de elegibilidad...")
    result = train_models(df, artifacts_dir="artifacts")
    print("     ✅ Modelos entrenados")
    print(f"\n     Métricas del modelo:")
    for metric, value in result.metrics.items():
        if isinstance(value, (int, float)):
            print(f"        - {metric}: {value:.4f}")
        elif isinstance(value, dict):
            print(f"        - {metric}:")
            for k, v in value.items():
                if isinstance(v, (int, float)):
                    print(f"            - {k}: {v:.4f}")
                else:
                    print(f"            - {k}: {v}")
        else:
            print(f"        - {metric}: {value}")

    # [3] Hacer predicción de ejemplo
    print("\n[3/5] Generando predicción de ejemplo...")
    sample = df.drop(columns=["adjudicada", "applicant_id", "scholarship_id", "scholarship_fit_score", "eligible_for_international"]).iloc[0].to_dict()
    pred = predict_eligibility(sample)
    print("     ✅ Predicción generada:")
    print(f"        - Probabilidad: {pred.get('probability', 'N/A')}")
    print(f"        - Prioridad: {pred.get('priority_label', 'N/A')}")

    # [4] Chat assistant
    print("\n[4/5] Consultando asistente de becas...")
    answer = chat_assistant(
        "Quiero saber mi elegibilidad y documentos para postular.",
        applicant_context=sample,
    )
    print("     ✅ Respuesta del asistente:")
    print(f"        {answer[:100]}...")

    # [5] Exportar assets de reporte
    print("\n[5/5] Exportando assets de reporte...")
    assets = export_report_assets(output_dir="report/assets")
    print("     ✅ Assets exportados:")
    for k, v in assets.items():
        print(f"        - {k}: {v}")

    # Snapshot limpio para inspección
    pd.DataFrame([pred]).to_csv("report/assets/sample_prediction.csv", index=False)
    
    print("\n" + "=" * 70)
    print("✅ FASE 2 COMPLETADA - Pipeline ejecutado exitosamente")
    print("=" * 70)


if __name__ == "__main__":
    main()
