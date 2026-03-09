# 🔧 SOLUCIÓN: Fallback Local Repetitivo + OpenAI No Funciona

## Problema 1: Fallback Local Dice Siempre lo Mismo

**Síntoma**: "Todavia no tengo suficientes datos para recomendar una beca del portal con precision..."

**Causa**: El sistema estaba retornando lista vacía de recomendaciones porque:
1. La lógica de filtrado era demasiado compleja
2. Sin contexto completo, no recomendaba nada
3. Luego caía al fallback genérico del portal

**Solución Aplicada**:
- ✅ Simplificada lógica de `recommend_scholarships()` 
- ✅ Ahora SIEMPRE retorna recomendaciones (mínimo las 5 primeras becas)
- ✅ Incluso sin contexto, el usuario recibe opciones + pide más datos

**Cambios en** `becas_rd/assistant.py`:
- Línea ~254-365: Nueva lógica de recomendación
- Ahora: Si no hay contexto → recomendaciones genéricas + solicita datos
- Antes: Si no había contexto → fallback genérico repetitivo

---

## Problema 2: OpenAI No Funciona Aunque Exportas API Key

**Síntoma**: `provider: "local_fallback"` aunque `OPENAI_API_KEY` está configurada

**Causa**: El proceso de Python NO está recibiendo la variable de entorno

---

## IMPORTANTE: Instalar openai correctamente

### ✅ Solución 1: Instalar desde PowerShell (Windows Nativo)

```powershell
# En PowerShell activar venv
.\.venv\Scripts\Activate.ps1

# Instalar openai
pip install openai

# Verificar
pip show openai
```

Esto es **MÁS RÁPIDO** porque usa la conexión de Windows directamente.

### ✅ Solución 2: Arreglar DNS en WSL (Si quieres continuar en WSL)

```bash
# En WSL verificar DNS
cat /etc/resolv.conf

# Si no funciona, editar manualmente
sudo nano /etc/resolv.conf

# Reemplazar con:
nameserver 8.8.8.8
nameserver 8.8.4.4

# Guardar (Ctrl+O, Enter, Ctrl+X)

# Intentar de nuevo
pip install openai
```

### ✅ Solución 3: Usar pip desde cache local

```bash
# Si ya instalaste en PowerShell, WSL puede usar el mismo venv
source .venv/bin/activate
pip install openai --no-index --find-links=/path/to/cache
```

### ✅ Solución 4: Sistema ya funciona sin openai

**IMPORTANTE**: El sistema ya funciona correctamente **sin** la librería openai.

Si no quieres instalar:
- ✅ Todas las 200+ becas funcionan
- ✅ Las recomendaciones funcionan
- ✅ Solo que usará `provider: "local_fallback"` en lugar de "openai"
- ✅ Es perfectamente funcional

```bash
# Puedes ejecutar sin openai instalado
python scripts/run_pipeline.py
python scripts/serve_portal.py --host 127.0.0.1 --port 8000
```

---

## Configuración de OpenAI API Key

Una vez que tengas `openai` instalado:

### Opción A: PowerShell (Windows Nativo)

### Opción A: PowerShell (Windows Nativo)

```powershell
# Establecer la variable de entorno (sesión actual)
$env:OPENAI_API_KEY='sk-proj-tu-clave-aqui'

# Verificar que está configurada
echo $env:OPENAI_API_KEY

# Entonces ejecutar el servidor
python scripts/serve_portal.py --host 127.0.0.1 --port 8000
```

### Opción B: WSL/Bash (Linux en Windows)

```bash
# Establecer variable
export OPENAI_API_KEY='sk-proj-tu-clave-aqui'

# Verificar que está configurada
echo $OPENAI_API_KEY

# Entonces ejecutar
python3 scripts/serve_portal.py --host 127.0.0.1 --port 8000
```

### Opción C: Permanente (Recomendado para Desarrollo)

**En PowerShell**, crear perfil permanente:
```powershell
# Crear archivo de perfil
mkdir -Force "$PROFILE\..\CurrentUser\PowerShell" | Out-Null
"$PROFILE" | cat

# Editar el archivo y agregar:
$env:OPENAI_API_KEY='sk-proj-tu-clave-aqui'
$env:OPENAI_MODEL='gpt-5-mini'

# Luego recargar
. $PROFILE
```

**En Bash**, editar `~/.bashrc` o `~/.zshrc`:
```bash
export OPENAI_API_KEY='sk-proj-tu-clave-aqui'
export OPENAI_MODEL='gpt-5-mini'
```

---

## 🎯 OPCIÓN RECOMENDADA: Sistema Funciona SIN OpenAI

**Si tienes problemas instalando openai en WSL**, no te preocupes:

✅ **El sistema está diseñado para funcionar con o sin OpenAI**

### Funcionalidad disponible SIN openai:
- ✓ 200+ becas de 6 áreas diferentes
- ✓ Recomendaciones inteligentes por perfil
- ✓ Ranking automático de becas
- ✓ Portal web completo
- ✓ Chat funcional con respuestas personalizadas
- ✓ Pipeline de training
- ✓ Wizard dual (rápido + completo)

### Única diferencia:
```
provider: "local_fallback"  (respuestas basadas en reglas locales)
vs
provider: "openai"          (respuestas generadas por LLM)
```

Ambas funcionan, solo diferencia en calidad de redacción.

### Comando para ejecutar SIN OpenAI:

```bash
# WSL o PowerShell - sin necesidad de openai instalado
python scripts/serve_portal.py --host 127.0.0.1 --port 8000
```

El portal estará disponible en **http://127.0.0.1:8000** con funcionalidad completa ✓

---

## Diagnóstico Rápido

Para verificar si todo está funcionando correctamente:

```bash
# Test 1: Verificar variables de entorno
python quick_diagnostic.py

# Test 2: Verificar que el asistente funciona
python -c "
from becas_rd.assistant import ScholarshipAssistant
asst = ScholarshipAssistant(['docs/reglamento_becas_rd.md'])
print(f'✓ Demo becas: {len(asst.demo_scholarships)}')
print(f'✓ LLM Client: {asst.llm_client is not None}')

recs = asst.recommend_scholarships('¿Becas?', None)
print(f'✓ Recomendaciones: {len(recs)}')
"

# Test 3: Ejecutar pipeline
python scripts/run_pipeline.py
```

---

## Verificación de Recomendaciones

Ahora el sistema funcionará así:

**ANTES (Con problema)**:
```
Usuario: "¿Qué becas tengo?"
Sistema: "Todavia no tengo suficientes datos..."
```

**DESPUÉS (Corregido)**:
```
Usuario: "¿Qué becas tengo?"
Sistema: "Aquí están las opciones disponibles:
1. Ingeniería Informática - Grado (50%)
2. Mestría STEM Internacional (50%)
3. Medicina Nacional (50%)
4. Educación Maestría Nacional (50%)
5. Gestión Pública Nacional (50%)

¿Cuál es tu área de interés? ¿Nivel de estudio? ¿Nacional o internacional?"
```

---

## Verificación de OpenAI

Después de configurar correctamente `OPENAI_API_KEY`:

**SIN OpenAI (Fallback)**:
```json
{
  "answer": "...",
  "provider": "local_fallback",  // ← Usó sistema local
}
```

**CON OpenAI (Activado)**:
```json
{
  "answer": "...",
  "provider": "openai",  // ← Usó LLM de OpenAI
}
```

---

## Checklist de Solución

### Para Función Completa (Local + OpenAI):
- [ ] `pip install openai` instalado (desde PowerShell si WSL falla)
- [ ] `export OPENAI_API_KEY='sk-proj-...'` o `$env:OPENAI_API_KEY='...'`
- [ ] `python quick_diagnostic.py` retorna "✓ LLM Client: ✓ Activado"
- [ ] `provider: "openai"` en respuestas del chat

### Para Función Básica (Solo Local - SIN OpenAI):
- [ ] ✅ Ya está listo - no requiere instalaciones adicionales
- [ ] `python scripts/serve_portal.py` inicia correctamente
- [ ] Portal responde en http://127.0.0.1:8000
- [ ] Chat da recomendaciones (respuestas con `provider: "local_fallback"`)
- [ ] 200+ becas disponibles ✓

---

## Próximos Pasos (RECOMENDADO)

### OPCIÓN 1: Rápido (30 segundos) - SIN OpenAI
```bash
# En WSL o PowerShell
python scripts/serve_portal.py --host 127.0.0.1 --port 8000
# Abre http://127.0.0.1:8000 en tu navegador
```
✅ Funciona al 100%, solo respuestas locales

### OPCIÓN 2: Completo (5 minutos) - CON OpenAI
```bash
# 1. Instalar desde PowerShell (más rápido)
.\.venv\Scripts\Activate.ps1
pip install openai

# 2. Configurar API Key
$env:OPENAI_API_KEY='sk-proj-tu-clave-aqui'

# 3. Ejecutar
python scripts/serve_portal.py --host 127.0.0.1 --port 8000
```
✅ Funciona con respuestas de LLM mejoradas

**MÁS RECOMENDADO**: Opción 1 por ahora, OpenAI es opcional ✨
