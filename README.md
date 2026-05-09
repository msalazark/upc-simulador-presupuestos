# Simulador de Validación de Plan de Presupuesto Digital

Herramienta educativa desarrollada en Python y Streamlit para simular el funcionamiento de las subastas publicitarias en Google Ads, Meta Ads y TikTok Ads. Permite al alumno cargar (o editar directamente) su plan de medios y ver, en segundos, cómo se comportaría su campaña frente a competidores reales en un entorno de subasta estocástico.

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

## Ruta de uso recomendada

```
1. Abrir la app → los datos por defecto ya están cargados
       ↓
2. (Opcional) Cargar un caso de ejemplo en "⚙️ Datos y Configuración"
   → E-commerce, Universidad, Eventos o Clínica
       ↓
3. Revisar y ajustar parámetros en las tablas editables
   → Consultar los Benchmarks de referencia si dudas de un valor
       ↓
4. Explorar "🎯 Laboratorio de Pujas"
   → Ajusta puja y calidad, ve quién gana subasta a subasta
       ↓
5. Ejecutar "🚀 Simulación Completa"
   → KPIs globales, evolución diaria, alertas automáticas
       ↓
6. Profundizar en "📈 Análisis de Sensibilidad"
   → Encuentra la puja óptima para tu objetivo
       ↓
7. Explorar "🔬 Dinámica de Campaña"
   → Entender aprendizaje, fatiga, bid adjustment y patrones semanales
```

---

## Estructura del archivo Excel

El simulador puede importar un `.xlsx` con **tres hojas exactas** (también puedes editar directamente en la app y exportar).

### Hoja `plan`

| Columna | Descripción | Ejemplo |
| --- | --- | --- |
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
| `quality_score` | Quality Score (1–10) | 7 |
| `calidad_creativa` | Multiplicador de calidad creativa (0.1–2) | 1.2 |
| `engagement` | Nivel de engagement histórico (0.1–2) | 1.1 |

### Hoja `competidores`

| Columna | Descripción |
| --- | --- |
| `competidor` | Nombre del competidor |
| `plataforma` | Plataforma donde compite |
| `puja_base` | Puja estimada del competidor |
| `presupuesto_estimado` | Presupuesto diario estimado (al agotarse, sale del mercado) |
| `quality_score` | Quality Score estimado (1–10) |
| `calidad_creativa` | Calidad creativa estimada (0.1–2) |
| `engagement` | Engagement estimado (0.1–2) |
| `ctr_estimado` | CTR estimado (0–1) |
| `cvr_estimado` | CVR estimado (0–1) |
| `fuerza_marca` | Multiplicador de reconocimiento de marca (0.1–2) |

### Hoja `mercado`

| Columna | Descripción |
| --- | --- |
| `plataforma` | Nombre de la plataforma |
| `subastas_diarias` | Subastas simuladas por día (más = más detalle, más lento) |
| `cpc_promedio` | CPC promedio de referencia del mercado (S/) |
| `cpm_promedio` | CPM promedio de referencia del mercado (S/) |
| `ctr_promedio` | CTR promedio del mercado |
| `cvr_promedio` | CVR promedio del mercado |
| `nivel_competencia` | `bajo`, `medio`, `alto` o `muy alto` |
| `ruido` | Desviación estándar del ruido log-normal (0.10–0.30) |

---

## Casos de uso predefinidos

La app incluye cuatro casos basados en sectores reales del mercado peruano. Puedes cargarlos directamente desde la pestaña **⚙️ Datos y Configuración** sin necesidad de subir ningún archivo.

Los archivos Excel correspondientes se encuentran en la carpeta `casos/`.

---

### 🛒 Caso 1 — E-commerce de Tecnología: TechZone

**Archivo:** `casos/techzone.xlsx`

**Contexto:**
TechZone es una tienda online peruana que vende laptops, smartphones y accesorios. La campaña corre durante 30 días coincidiendo con el Cyber Wow, cuando la competencia de grandes retailers (Falabella, Ripley, MercadoLibre) es máxima. El objetivo es generar ventas directas; cada conversión tiene un ticket promedio de S/ 720.

**Lógica del embudo:**

- Un usuario busca "laptop gaming" → hace clic → agrega al carrito (CVR) → completa la compra (tasa de cierre)
- El remarketing en Meta apunta a usuarios que ya visitaron el sitio pero no compraron (CVR más alto, ~6.5%)
- TikTok funciona como canal de descubrimiento (CTR y CVR bajos, pero mayor engagement creativo)

**Parámetros clave a observar:**

| Parámetro | Google Ads | Meta Ads | TikTok Ads | ¿Por qué? |
| --- | --- | --- | --- | --- |
| Puja base | S/ 1.20 | S/ 0.55 | S/ 0.32 | Google es el canal más caro en tech; el CPC del mercado ronda S/ 1.05 |
| CTR esperado | 4.2 % | 2.5 % | 1.8 % | Búsqueda tiene mayor intención de compra que social |
| CVR esperado | 3.0 % | 6.5 % | 2.2 % | Meta tiene CVR alto por ser remarketing (audiencia tibia) |
| Tasa de cierre | 80 % | 75 % | 60 % | Alta porque el usuario ya mostró intención de compra |
| Quality Score | 8 | 7 | 5 | TechZone tiene menor historial en TikTok |

**Competencia:** Falabella y Ripley tienen presupuestos de S/ 7 000–8 000/día y fuerza de marca ≥ 1.6. Competir requiere calidad creativa superior, no solo puja más alta.

**Qué observar en la simulación:**

- ¿Cómo varía el Win Rate entre campañas? Google debería ser el canal más competitivo.
- El ROAS de Meta (remarketing) debería ser el más alto por su CVR elevado.
- En el Análisis de Sensibilidad, subir la puja de Google más allá de 1.5× puede no mejorar el ROAS.

---

### 🎓 Caso 2 — Universidad: U. San Andrés (Generación de Leads)

**Archivo:** `casos/u_san_andrés.xlsx`

**Contexto:**
La Universidad San Andrés lanza su campaña de admisión 2025 con 45 días de duración. El objetivo no es vender directamente, sino conseguir que postulantes interesados completen un formulario de contacto (lead). El proceso de matrícula es largo: un lead puede tardar semanas en convertirse en alumno inscrito.

**Lógica del embudo:**

- Usuario ve anuncio → hace clic → llena formulario de consulta (CVR) → el asesor de admisiones lo convierte en matrícula (tasa de cierre = 6–7%)
- El ticket (S/ 12 000) representa la matrícula anual, no el clic
- La tasa de cierre es baja (5–7%) porque es una decisión de alto involucramiento: el estudiante compara varias universidades antes de elegir

**Parámetros clave a observar:**

| Parámetro | Google Ads | Meta Ads | TikTok Ads | ¿Por qué? |
| --- | --- | --- | --- | --- |
| Puja base | S/ 1.40 | S/ 0.42 | S/ 0.28 | Keywords de educación son costosas en Google |
| CTR esperado | 3.8 % | 1.4 % | 1.2 % | La búsqueda captura intención directa ("estudiar administración") |
| CVR esperado | 5.5 % | 4.8 % | 3.0 % | Alta si el formulario es corto y el landing page es claro |
| Tasa de cierre | 7 % | 6 % | 4 % | Solo 1 de cada 14–25 leads matricula; es normal en educación superior |
| Ticket promedio | S/ 12 000 | S/ 12 000 | S/ 12 000 | Aun con tasa de cierre baja, el ingreso por alumno es alto |

**Competencia:** UPC y UPN son rivales con presupuestos agresivos y mayor fuerza de marca. TikTok es ideal para llegar a jóvenes de 16–20 años que aún no buscan activamente.

**Qué observar en la simulación:**

- El ROAS puede parecer muy alto (ticket × 12 000) pero pocos leads se convierten en ingresos reales.
- Comparar el CPL (Costo por Lead) entre plataformas es más útil que el ROAS en este sector.
- La campaña de TikTok tiene Win Rate bajo pero sirve para sembrar marca entre Gen Z.

---

### 🎵 Caso 3 — Venta de Tickets para Eventos: Lima Fest 2025

**Archivo:** `casos/lima_fest_2025.xlsx`

**Contexto:**
Lima Fest 2025 es un festival de música con artistas internacionales. La promotora dispone de 21 días para vender entradas antes del evento (conteo regresivo). La urgencia aumenta el CTR y la tasa de cierre: quien hace clic en "comprar entradas" raramente lo deja para después.

**Lógica del embudo:**

- Usuario ve anuncio del festival → clic → entra a la página de compra → compra la entrada (tasa de cierre alta por urgencia y precio bajo)
- TikTok tiene potencial viral: un video del lineup puede disparar el CTR (1.7–1.8 de engagement)
- La duración corta (21 días) intensifica la competencia y sube los CPCs

**Parámetros clave a observar:**

| Parámetro | Google Ads | Meta Ads | TikTok Ads | ¿Por qué? |
| --- | --- | --- | --- | --- |
| Puja base | S/ 0.85 | S/ 0.48 | S/ 0.35 | Menor que tecnología porque el ticket también es menor |
| CTR esperado | 5.0 % | 2.2 % | 3.0 % | TikTok supera a Meta por contenido de entretenimiento viral |
| CVR esperado | 4.5 % | 5.5 % | 4.0 % | Alta intención de compra en todos los canales |
| Tasa de cierre | 72 % | 65 % | 60 % | Decisión de bajo involucramiento; si gustan del artista, compran |
| Días de campaña | 21 | 21 | 21 | Campaña corta = necesita mayor intensidad diaria |

**Competencia:** Joinnus y Teleticket tienen fuerza de marca alta (1.4–1.5) en Google por ser plataformas conocidas. En TikTok la competencia es más pareja.

**Qué observar en la simulación:**

- El ROAS debería ser alto (ticket razonable + tasa de cierre alta).
- Con solo 21 días, la fase de aprendizaje consume ~30% de la campaña. Observa la curva en la pestaña 🔬.
- En Sensibilidad, verifica si subir la puja en TikTok mejora el volumen sin destruir el ROAS.

---

### 🏥 Caso 4 — Clínica Médica: Vida Sana (Citas Médicas)

**Archivo:** `casos/vida_sana.xlsx`

**Contexto:**
La Clínica Vida Sana busca generar citas médicas a través de campañas digitales. Google captura pacientes que buscan especialidades concretas ("cardiólogo en Miraflores"), mientras Meta llega a familias con campañas de salud preventiva. TikTok se usa para posicionar la clínica en bienestar general, con menor expectativa de conversión directa.

**Lógica del embudo:**

- Paciente busca médico → clic en anuncio → llama o llena formulario de cita (CVR) → concreta la cita (tasa de cierre: no todos confirman ni asisten)
- El CPC en salud es el más alto de todos los casos (S/ 2.20–S/ 2.80) porque las aseguradoras y grandes clínicas compiten agresivamente
- El ticket es bajo (S/ 130 = consulta), lo que hace el ROAS objetivo más exigente

**Parámetros clave a observar:**

| Parámetro | Google Ads | Meta Ads | TikTok Ads | ¿Por qué? |
| --- | --- | --- | --- | --- |
| Puja base | S/ 2.50 | S/ 0.38 | S/ 0.22 | Salud tiene los CPCs más altos del mercado |
| CTR esperado | 4.5 % | 1.0 % | 0.8 % | En Meta y TikTok la salud genera menos clics que entretenimiento |
| CVR esperado | 6.8 % | 4.2 % | 2.5 % | Google Search tiene alta intención: buscan al médico, no lo descubren |
| Tasa de cierre | 40 % | 30 % | 20 % | No todos los que consultan confirman y asisten a la cita |
| Quality Score | 7 | 6 | 4 | TikTok penaliza contenido médico con menor distribución |

**Competencia:** Oncosalud, Clínica Ricardo Palma y Javier Prado tienen presupuestos de S/ 3 500–5 000/día y fuerza de marca ≥ 1.4. Para Vida Sana, la estrategia de nicho (especialidad específica, zona geográfica) es más eficiente que intentar competir en broad match.

**Qué observar en la simulación:**

- El ROAS será el más bajo de los 4 casos por el ticket pequeño y la tasa de cierre moderada.
- El canal de TikTok puede tener Win Rate muy bajo: pregunta si el presupuesto asignado tiene sentido.
- En Sensibilidad, observa que subir la puja en Google Ads rápidamente sube el CPA sin mejorar el ROAS.

---

## Descripción de cada pestaña

### ⚙️ Datos y Configuración

- **Cargar caso de ejemplo:** carga instantáneamente uno de los 4 casos predefinidos.
- **Benchmarks de referencia:** tabla con rangos típicos de CTR, CVR, CPC y ROAS por sector.
- **Tablas editables:** modifica marca, pujas, presupuestos, calidad y competidores directamente.
- **Importar Excel:** sube tu propio archivo de tres hojas.
- **Exportar Excel:** descarga la configuración actual para guardarla o compartirla.

### 🎯 Laboratorio de Pujas

Simula subastas individuales en tiempo real. Muestra quién gana, en qué posición quedas y cómo se distribuyen tus resultados a lo largo de N subastas. Útil para entender el efecto inmediato de subir o bajar la puja.

### 🚀 Simulación Completa

Ejecuta la simulación día a día, subasta a subasta, para todas las campañas. Genera KPIs globales, tabla de resumen con semáforo de colores, gráficos de evolución diaria y alertas automáticas de bajo rendimiento.

### 📈 Análisis de Sensibilidad

Corre 7 simulaciones con distintos niveles de puja (0.5× a 2×) y muestra el trade-off entre Win Rate, CPC y ROAS. Identifica automáticamente la puja que maximiza ROAS y la que maximiza Win Rate.

### 🔬 Dinámica de Campaña

Visualiza los mecanismos de realismo de la simulación: curva de aprendizaje del algoritmo, fatiga creativa, bid adjustment automático (Target CPA), patrón de tráfico semanal y actividad de competidores.

---

## Interpretación de resultados

| Métrica | Qué mide | Señal de alerta |
| --- | --- | --- |
| **Win Rate** | % de subastas ganadas | 🔴 < 25 % → puja o calidad insuficiente |
| **CTR Real** | Clics / Impresiones | 🔴 < 0.5 % → creatividad o segmentación débil |
| **CVR Real** | Leads / Clics | Bajo → landing page o propuesta de valor débil |
| **CPC Real** | Gasto / Clics | Muy alto → alta competencia o baja calidad |
| **CPM Real** | Gasto / 1 000 impresiones | Referencia de costo de visibilidad |
| **CPL Real** | Gasto / Leads | Costo por lead generado |
| **CPA Real** | Gasto / Ventas | Costo de adquisición por cliente |
| **ROAS** | Ingresos / Gasto | 🔴 < 1 → la campaña no recupera la inversión |

### Guía rápida de colores en la tabla de resumen

- 🟢 **Verde** — indicador saludable (Win Rate ≥ 50 %, ROAS ≥ 3)
- 🟡 **Amarillo** — mejorable (Win Rate 25–50 %, ROAS 1–3)
- 🔴 **Rojo** — acción urgente (Win Rate < 25 %, ROAS < 1)

---

## Cómo funciona el modelo de subasta

El simulador replica el mecanismo de **segunda subasta** (second-price auction) con variación estocástica y varios efectos de mercado:

1. **Ruido log-normal:** cada puja se multiplica por un factor `lognormal(1, σ)`, que modela mejor los picos de demanda reales que la distribución gaussiana.
2. **Ad Score por plataforma:**
   - **Google Ads:** `score = puja × quality_score`
   - **Meta Ads:** `score = puja × CTR × CVR × calidad_creativa × fuerza_marca`
   - **TikTok Ads:** `score = puja × CTR × engagement × calidad_creativa × fuerza_marca`
3. Gana la subasta quien tenga el score más alto.
4. El ganador paga el score del segundo lugar / su calidad (segunda subasta).
5. Si gana el alumno, se simula estocásticamente si el usuario hace clic, genera lead y convierte.
6. **Efectos de realismo adicionales:**
   - **Patrón de tráfico semanal:** más subastas martes–miércoles, menos el fin de semana.
   - **Fase de aprendizaje algorítmico:** rendimiento del 60 % los primeros días (Google: 7 días, Meta: 14, TikTok: 10).
   - **Fatiga creativa:** CTR cae progresivamente (Meta y TikTok hasta −32–38 %).
   - **Agotamiento de presupuesto de competidores:** al consumir su cuota diaria, salen del mercado.
   - **Participación variable:** cada competidor tiene ~82 % de probabilidad de puja por subasta.
   - **Bid Adjustment automático (Target CPA):** en campañas de conversión, la puja se ajusta ±40 % según el CPA reciente.

---

## Limitaciones del modelo

1. **Segmentación no modelada.** En la realidad, cada plataforma segmenta por audiencia; aquí todos compiten en el mismo pool.
2. **Sin modelado de frecuencia.** No se controla cuántas veces un mismo usuario ve el anuncio (más allá del factor de fatiga agregado).
3. **Una sola puja por campaña.** No se simulan estrategias de palabras clave múltiples ni grupos de anuncios.
4. **Resultados estocásticos.** Por el ruido aleatorio, dos ejecuciones con los mismos parámetros producirán resultados ligeramente distintos. Interpreta las métricas como tendencias, no como valores exactos.
5. **Mercado simplificado.** Los competidores no ajustan su estrategia en respuesta a tus acciones.

---

## Stack tecnológico

| Librería | Uso |
| --- | --- |
| `streamlit` | Interfaz web interactiva |
| `pandas` | Manipulación de datos y resúmenes |
| `numpy` | Ruido aleatorio log-normal y cálculo vectorizado |
| `plotly` | Gráficos interactivos con líneas de referencia y anotaciones |
| `openpyxl` | Lectura y escritura de archivos Excel |
