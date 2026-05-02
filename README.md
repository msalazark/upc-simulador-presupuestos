# Simulador de Validación de Plan de Presupuesto Digital

Herramienta educativa desarrollada en Python y Streamlit para simular el funcionamiento de las subastas publicitarias en Google Ads, Meta Ads y TikTok Ads. Permite al alumno cargar su plan de medios en Excel y ver, en segundos, cómo se comportaría su campaña frente a competidores reales en un entorno de subasta estocástico.

---

## Requisitos

- Python 3.9 o superior
- pip

---

## Instalación y puesta en marcha

```bash
# 1. Clona o descarga el repositorio
cd upc-simulacion-presupuesto

# 2. Crea el entorno virtual
python -m venv venv-sim

# 3. Actívalo
#    macOS / Linux:
source venv-sim/bin/activate
#    Windows:
venv-sim\Scripts\activate

# 4. Instala dependencias
pip install -r requirements.txt

# 5. Lanza la app
streamlit run app.py
```

La app se abre automáticamente en `http://localhost:8501`.

---

## Estructura del archivo Excel

El simulador requiere un archivo `.xlsx` con **tres hojas exactas**:

### Hoja `plan`

| Columna | Descripción | Ejemplo |
|---|---|---|
| `marca` | Nombre de tu marca | Mi Marca |
| `plataforma` | `Google Ads`, `Meta Ads` o `TikTok Ads` | Google Ads |
| `campaña` | Nombre de la campaña | Brand Search |
| `objetivo` | Objetivo de marketing | conversión |
| `presupuesto` | Presupuesto total en S/ | 3000 |
| `dias` | Duración de la campaña | 30 |
| `puja_base` | Puja máxima en S/ por clic/impresión | 0.80 |
| `ctr_esperado` | Tasa de clics esperada (0–1) | 0.035 |
| `cvr_esperado` | Tasa de conversión esperada (0–1) | 0.04 |
| `tasa_cierre` | Probabilidad de cierre de venta (0–1) | 0.20 |
| `ticket_promedio` | Ingreso promedio por venta en S/ | 250 |
| `quality_score` | Quality Score de Google (1–10) | 7 |
| `calidad_creativa` | Multiplicador de calidad creativa (0–2) | 1.2 |
| `engagement` | Nivel de engagement en plataforma (0–2) | 1.1 |

### Hoja `competidores`

| Columna | Descripción |
|---|---|
| `competidor` | Nombre del competidor |
| `plataforma` | Plataforma donde compite |
| `puja_base` | Puja estimada del competidor |
| `presupuesto_estimado` | Presupuesto estimado |
| `quality_score` | Quality Score estimado |
| `calidad_creativa` | Calidad creativa estimada (0–2) |
| `engagement` | Engagement estimado (0–2) |
| `ctr_estimado` | CTR estimado (0–1) |
| `cvr_estimado` | CVR estimado (0–1) |
| `fuerza_marca` | Multiplicador de fuerza de marca (0–2) |

### Hoja `mercado`

| Columna | Descripción |
|---|---|
| `plataforma` | Nombre de la plataforma |
| `subastas_diarias` | Número de subastas que se simulan por día |
| `cpc_promedio` | CPC promedio de referencia del mercado |
| `cpm_promedio` | CPM promedio de referencia del mercado |
| `ctr_promedio` | CTR promedio del mercado |
| `cvr_promedio` | CVR promedio del mercado |
| `nivel_competencia` | Referencia descriptiva del nivel de competencia |
| `ruido` | Desviación estándar del ruido aleatorio (ej. 0.15) |

---

## Ruta de uso recomendada

```
1. Cargar Excel
       ↓
2. Revisar datos en "📋 Datos del Plan"
       ↓
3. Explorar "🎯 Laboratorio de Pujas"
   (ajusta puja y calidad, ve quién gana subasta a subasta)
       ↓
4. Ejecutar "🚀 Simulación Completa"
   (resultados globales y evolución diaria)
       ↓
5. Profundizar en "📈 Análisis de Sensibilidad"
   (encuentra la puja óptima para tu objetivo)
```

---

## Descripción de cada pestaña

### 📋 Datos del Plan
Muestra las tres hojas del Excel cargado para verificar que la información es correcta antes de simular.

### 🎯 Laboratorio de Pujas
Permite simular **subastas individuales** de forma interactiva:
- Selecciona una campaña.
- Ajusta la **puja base** y el **quality score** con sliders.
- Define cuántas subastas simular (5–200).
- La app muestra el ranking de todos los participantes en la última subasta, el win rate obtenido y la distribución de posiciones.

Útil para entender cómo pequeños cambios en la puja o la calidad afectan quién gana.

### 🚀 Simulación Completa
Ejecuta la simulación día a día, subasta a subasta, para todas las campañas del plan. Genera:
- KPIs globales (gasto, impresiones, clics, leads, ventas, ingresos, ROAS).
- Resumen por plataforma y campaña.
- Gráficos de evolución diaria (gasto acumulado, KPIs, win rate).
- Alertas automáticas cuando alguna campaña presenta señales de bajo rendimiento.
- Descarga del dataset completo en CSV.

### 📈 Análisis de Sensibilidad
Corre automáticamente **7 simulaciones** con distintos niveles de puja (0.5×, 0.7×, 0.85×, 1×, 1.2×, 1.5×, 2× la puja base) y compara:
- Win Rate, CPC Real, Impresiones, Clics, Leads y ROAS para cada nivel.
- Recomendación automática: qué puja maximiza ROAS y cuál maximiza win rate.

---

## Interpretación de resultados

| Métrica | Qué mide | Señal de alerta |
|---|---|---|
| **Win Rate** | % de subastas ganadas | < 25 % → puja o calidad insuficiente |
| **CTR Real** | Clics / Impresiones | < 0.5 % → creatividad o segmentación débil |
| **CVR Real** | Leads / Clics | Bajo → landing page o propuesta de valor débil |
| **CPC Real** | Gasto / Clics | Muy alto → competencia intensa o baja calidad |
| **CPM Real** | Gasto / 1 000 impresiones | Referencia de costo de visibilidad |
| **CPL Real** | Gasto / Leads | Costo por lead generado |
| **CPA Real** | Gasto / Ventas | Costo de adquisición por cliente |
| **ROAS** | Ingresos / Gasto | < 1 → la campaña no recupera la inversión |

### Cómo leer el Laboratorio de Pujas

- **Win Rate alto** con **puja baja** indica que tu calidad creativa o quality score es un diferenciador clave.
- **Posición promedio > 2** con puja en el nivel base sugiere que deberías subir la puja o mejorar la calidad antes de escalar presupuesto.
- La **distribución de posiciones** muestra si ganas de forma consistente (concentrada en posición 1) o si el resultado es muy variable (ruido de mercado alto).

### Cómo leer el Análisis de Sensibilidad

- Si el **ROAS cae** al aumentar la puja, el mercado ya está saturado o tus competidores tienen mejor calidad.
- Si el **Win Rate sube proporcionalmente** al aumentar la puja pero el **CPC no escala igual**, existe margen para pujar más de forma eficiente.
- El punto óptimo suele estar donde el ROAS deja de crecer pero el win rate aún sube: ahí obtienes más volumen sin sacrificar rentabilidad.

---

## Cómo funciona el modelo de subasta

El simulador replica el mecanismo de **segunda subasta** (second-price auction) con variación estocástica:

1. En cada subasta, se genera una puja con ruido gaussiano para cada participante: `puja_efectiva = puja_base × N(1, σ)`.
2. Se calcula el **Ad Score** según la plataforma:
   - **Google Ads**: `score = puja × quality_score`
   - **Meta Ads**: `score = puja × CTR × CVR × calidad_creativa × fuerza_marca`
   - **TikTok Ads**: `score = puja × CTR × engagement × calidad_creativa × fuerza_marca`
3. Gana quien tenga el score más alto.
4. El costo que paga el ganador se aproxima al score del segundo lugar (segunda subasta).
5. Si gana el alumno, se simula estocásticamente si ese usuario hace clic, genera un lead y convierte en venta.

---

## Limitaciones del modelo

1. **Número de participantes fijo.** En la realidad, la cantidad de anunciantes en cada subasta varía. El modelo usa siempre el mismo conjunto de competidores definidos en el Excel.

2. **Sin dinámica de presupuesto de competidores.** Los competidores no agotan su presupuesto durante la simulación; siempre participan con la misma puja base. En la realidad, un competidor puede salir del mercado cuando consume su presupuesto diario.

3. **Independencia entre subastas.** Cada subasta se simula de forma independiente. No se modela el aprendizaje algorítmico de las plataformas (p. ej., el algoritmo de Meta que optimiza la entrega a medida que acumula datos).

4. **CTR, CVR y tasa de cierre constantes.** Los valores son fijos durante toda la campaña. En campañas reales, estos parámetros cambian con el tiempo, la saturación creativa o la estacionalidad.

5. **Ruido gaussiano simétrico.** El ruido de mercado se modela como una distribución normal. Las subastas reales pueden tener distribuciones con colas más pesadas o asimetría.

6. **Sin modelado de frecuencia y alcance.** El modelo no controla cuántas veces un mismo usuario ve el anuncio ni el efecto de la frecuencia sobre el CTR o la conversión.

7. **Una sola puja por campaña.** No se simulan estrategias de puja automáticas (Target CPA, Target ROAS, Maximize Clicks) que los algoritmos de las plataformas aplican en tiempo real.

8. **Resultados estocásticos.** Por el ruido aleatorio, dos ejecuciones con los mismos parámetros producirán resultados ligeramente distintos. Se recomienda interpretar las métricas como tendencias, no como valores exactos.

---

## Stack tecnológico

| Librería | Uso |
|---|---|
| `streamlit` | Interfaz web interactiva |
| `pandas` | Manipulación de datos y resúmenes |
| `numpy` | Generación de números aleatorios y cálculo vectorizado |
| `openpyxl` | Lectura del archivo Excel |
