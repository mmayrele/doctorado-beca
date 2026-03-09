# Portal de Becas RD - Guía Rápida Actualizada

## ✅ Correcciones Implementadas (Marzo 8, 2026)

### 1. **Sistema Ahora Recomienda Correctamente Sin `programa_interes`**
El portal extrae automáticamente la carrera/programa de la pregunta del usuario, incluso si no llenan el formulario.

**Antes:** Usuario sin `programa_interes` → Recomendaciones de áreas incorrectas  
**Ahora:** Usuario sin `programa_interes` → Extrae término de la pregunta → Recomendaciones correctas ✅

### 2. **Algoritmo de Filtrado Mejorado (3 Pasos)**

**Paso 1 - Exacto:** Si usuario proporciona `programa_interes` → Filtrar SOLO esa área
```
Si carrera_interes = "Ingeniería en Informática"
→ Solo becas con áreas: ["informática", "ingeniería"]
```

**Paso 2 - Inteligente:** Extrae términos de la PREGUNTA y filtra por dominio específico
```
Pregunta: "Soy graduado de ingeniería en informática..."
→ Extrae: ["graduado", "ingeniería", "informática", "maestría"]
→ Filtra por dominio: ["ingeniería", "informática", "maestría"]
→ Busca PRIMERO en áreas, LUEGO en keywords
```

**Paso 3 - Fallback:** Si no hay coincidencias, ofrece todas las becas

### 3. **API Key OpenAI - Configurada Seguramente en .env**

✅ API key almacenada en `.env` (NO en código)
✅ `.env` está en `.gitignore` → No se compromete

**Crear .env:**
```bash
# Copiar plantilla
cp .env.example .env

# Editar con tu API key
OPENAI_API_KEY=sk-proj-...
OPENAI_MODEL=gpt-4o-mini
```

⚠️ **NUNCA** compartir el archivo `.env` públicamente

## 🧪 Test de Validación

### Test 1: Usuario SIN llenar programa_interes
```bash
python test_perfect_profile.py
```
**Resultado esperado:** 
- Recomienda becas de informática correctamente
- Scores: 97 (alta afinidad), 95, 85
- Sin "todavia no recomendable"

### Test 2: Portal corriendo
```bash
$env:OPENAI_API_KEY='...'; python scripts/serve_portal.py
# Acceder: http://localhost:8000
```

## 📋 Perfil Ideal para Buenas Recomendaciones

Para evitar "todavia no recomendable", el usuario debe tener:

| Campo | Mínimo para "Afinidad Media" | Recomendado para "Alta Afinidad" |
|---|---|---|
| Promedio Académico | 80 | 86+ |
| Expediente Documental | 30% | 70%+ |
| Inglés (si internacional) | 70 | 80+ |
| Edad | Sin restricción | 18-35 |

## 🔧 Archivos Modificados

1. **becas_rd/assistant.py** (Líneas 295-335)
   - Mejorado Paso 2: Extracción de términos específicos de dominio
   - Búsqueda priorizada en áreas vs keywords

2. **Otros archivos:** Sin cambios (sistema backward-compatible)

## 🎯 Siguientes Pasos (Todos Completados ✅)

1. ✅ Sistema funcionando correctamente
2. ✅ API key guardada en `.env` (segura, no encodificada)
3. ✅ `.env` en `.gitignore` (no se commitea)
4. ⏭️ Opcional: Mejorar edad máxima en maestrías tech

## 📞 Contacto & Soporte

Si el portal dice "no hay becas disponibles":
1. ✅ Verificar que `.env` existe con `OPENAI_API_KEY`
2. ✅ Ejecutar: `python run_portal_with_api.py`
3. Si fallback: Sistema funcionará en modo local sin OpenAI

**Reinstalar dependencias:**
```bash
pip install python-dotenv
python run_portal_with_api.py
```

---

**Última actualización:** Marzo 8, 2026 - Sistema operativo ✅
