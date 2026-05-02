import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="Simulador de Validación de Presupuesto Digital",
    layout="wide"
)

st.title("Simulador de Validación de Plan de Presupuesto Digital")

uploaded_file = st.file_uploader("Carga el Excel del plan", type=["xlsx"])


# -----------------------------
# FUNCIONES DE VALIDACIÓN
# -----------------------------

def validar_columnas(df, columnas, nombre_hoja):
    faltantes = [c for c in columnas if c not in df.columns]
    if faltantes:
        st.error(f"Faltan columnas en la hoja {nombre_hoja}: {faltantes}")
        return False
    return True


# -----------------------------
# FUNCIONES DE SIMULACIÓN
# -----------------------------

def ruido(valor, variacion):
    nuevo_valor = valor * np.random.normal(1, variacion)
    return max(nuevo_valor, 0.0001)


def score_google(puja, quality_score):
    return puja * quality_score


def score_meta(puja, ctr, cvr, calidad_creativa, fuerza_marca):
    prob_accion = ctr * cvr
    return puja * prob_accion * calidad_creativa * fuerza_marca


def score_tiktok(puja, ctr, engagement, calidad_creativa, fuerza_marca):
    return puja * ctr * engagement * calidad_creativa * fuerza_marca


def calcular_score(plataforma, puja, quality_score, ctr, cvr, calidad_creativa, engagement, fuerza_marca):
    if plataforma == "Google Ads":
        return score_google(puja, quality_score)
    elif plataforma == "Meta Ads":
        return score_meta(puja, ctr, cvr, calidad_creativa, fuerza_marca)
    elif plataforma == "TikTok Ads":
        return score_tiktok(puja, ctr, engagement, calidad_creativa, fuerza_marca)
    else:
        return puja


def simular(df_plan, df_competidores, df_mercado):
    registros = []

    for _, camp in df_plan.iterrows():

        plataforma = camp["plataforma"]
        mercado = df_mercado[df_mercado["plataforma"] == plataforma].iloc[0]
        competidores = df_competidores[df_competidores["plataforma"] == plataforma]

        presupuesto_total = camp["presupuesto"]
        presupuesto_diario = presupuesto_total / camp["dias"]
        presupuesto_restante = presupuesto_total

        subastas_diarias = int(mercado["subastas_diarias"])
        ruido_mercado = float(mercado["ruido"])

        for dia in range(1, int(camp["dias"]) + 1):

            gasto_diario = 0

            for subasta in range(1, subastas_diarias + 1):

                if presupuesto_restante <= 0:
                    break

                if gasto_diario >= presupuesto_diario:
                    break

                participantes = []

                puja_alumno = ruido(camp["puja_base"], ruido_mercado)

                score_alumno = calcular_score(
                    plataforma=plataforma,
                    puja=puja_alumno,
                    quality_score=camp["quality_score"],
                    ctr=camp["ctr_esperado"],
                    cvr=camp["cvr_esperado"],
                    calidad_creativa=camp["calidad_creativa"],
                    engagement=camp["engagement"],
                    fuerza_marca=1
                )

                participantes.append({
                    "nombre": camp["marca"],
                    "tipo": "Alumno",
                    "puja": puja_alumno,
                    "score": score_alumno,
                    "quality_score": camp["quality_score"],
                    "ctr": camp["ctr_esperado"],
                    "cvr": camp["cvr_esperado"],
                    "engagement": camp["engagement"],
                    "ticket": camp["ticket_promedio"],
                    "tasa_cierre": camp["tasa_cierre"]
                })

                for _, comp in competidores.iterrows():
                    puja_comp = ruido(comp["puja_base"], ruido_mercado)

                    score_comp = calcular_score(
                        plataforma=plataforma,
                        puja=puja_comp,
                        quality_score=comp["quality_score"],
                        ctr=comp["ctr_estimado"],
                        cvr=comp["cvr_estimado"],
                        calidad_creativa=comp["calidad_creativa"],
                        engagement=comp["engagement"],
                        fuerza_marca=comp["fuerza_marca"]
                    )

                    participantes.append({
                        "nombre": comp["competidor"],
                        "tipo": "Competidor",
                        "puja": puja_comp,
                        "score": score_comp,
                        "quality_score": comp["quality_score"],
                        "ctr": comp["ctr_estimado"],
                        "cvr": comp["cvr_estimado"],
                        "engagement": comp["engagement"],
                        "ticket": 0,
                        "tasa_cierre": 0
                    })

                participantes = sorted(participantes, key=lambda x: x["score"], reverse=True)

                ganador = participantes[0]
                segundo = participantes[1]

                gano_alumno = ganador["tipo"] == "Alumno"

                impresiones = 1 if gano_alumno else 0
                clics = 0
                leads = 0
                ventas = 0
                ingresos = 0
                gasto = 0

                if gano_alumno:
                    if plataforma == "Google Ads":
                        gasto = segundo["score"] / max(ganador["quality_score"], 0.01)
                    else:
                        gasto = min(ganador["puja"], segundo["puja"] * np.random.uniform(0.8, 1.05))

                    gasto = min(gasto, presupuesto_restante, presupuesto_diario - gasto_diario)

                    clics = np.random.binomial(1, ganador["ctr"])
                    leads = np.random.binomial(clics, ganador["cvr"]) if clics > 0 else 0
                    ventas = np.random.binomial(leads, ganador["tasa_cierre"]) if leads > 0 else 0
                    ingresos = ventas * ganador["ticket"]

                    presupuesto_restante -= gasto
                    gasto_diario += gasto

                registros.append({
                    "dia": dia,
                    "plataforma": plataforma,
                    "campaña": camp["campaña"],
                    "subasta_id": f"{plataforma}_{dia}_{subasta}",
                    "ganador": ganador["nombre"],
                    "gano_alumno": gano_alumno,
                    "puja_alumno": puja_alumno,
                    "score_alumno": score_alumno,
                    "score_ganador": ganador["score"],
                    "impresiones": impresiones,
                    "clics": clics,
                    "leads": leads,
                    "ventas": ventas,
                    "gasto": gasto,
                    "ingresos": ingresos
                })

    df = pd.DataFrame(registros)
    return df


def resumen_resultados(df):
    resumen = df.groupby(["plataforma", "campaña"]).agg(
        subastas=("subasta_id", "count"),
        subastas_ganadas=("gano_alumno", "sum"),
        impresiones=("impresiones", "sum"),
        clics=("clics", "sum"),
        leads=("leads", "sum"),
        ventas=("ventas", "sum"),
        gasto=("gasto", "sum"),
        ingresos=("ingresos", "sum")
    ).reset_index()

    resumen["win_rate"] = resumen["subastas_ganadas"] / resumen["subastas"]
    resumen["ctr_real"] = resumen["clics"] / resumen["impresiones"].replace(0, np.nan)
    resumen["cvr_real"] = resumen["leads"] / resumen["clics"].replace(0, np.nan)
    resumen["cpc_real"] = resumen["gasto"] / resumen["clics"].replace(0, np.nan)
    resumen["cpm_real"] = resumen["gasto"] / resumen["impresiones"].replace(0, np.nan) * 1000
    resumen["cpl_real"] = resumen["gasto"] / resumen["leads"].replace(0, np.nan)
    resumen["cpa_real"] = resumen["gasto"] / resumen["ventas"].replace(0, np.nan)
    resumen["roas"] = resumen["ingresos"] / resumen["gasto"].replace(0, np.nan)

    return resumen.fillna(0)


# -----------------------------
# NUEVAS FUNCIONES — PUJAS
# -----------------------------

def simular_subasta_unica(plataforma, puja_val, quality_score_a, ctr_a, cvr_a,
                          calidad_creativa_a, engagement_a, marca_alumno,
                          competidores_df, ruido_mercado):
    participantes = []

    puja_a = ruido(puja_val, ruido_mercado)
    score_a = calcular_score(plataforma, puja_a, quality_score_a, ctr_a, cvr_a,
                             calidad_creativa_a, engagement_a, 1)
    participantes.append({
        "Participante": marca_alumno + " ★",
        "Tipo": "Tu marca",
        "Puja": round(puja_a, 4),
        "Score": round(score_a, 6)
    })

    for _, comp in competidores_df.iterrows():
        puja_c = ruido(comp["puja_base"], ruido_mercado)
        score_c = calcular_score(plataforma, puja_c, comp["quality_score"],
                                 comp["ctr_estimado"], comp["cvr_estimado"],
                                 comp["calidad_creativa"], comp["engagement"],
                                 comp["fuerza_marca"])
        participantes.append({
            "Participante": comp["competidor"],
            "Tipo": "Competidor",
            "Puja": round(puja_c, 4),
            "Score": round(score_c, 6)
        })

    return sorted(participantes, key=lambda x: x["Score"], reverse=True)


def resumen_diario(df_sim):
    diario = df_sim.groupby("dia").agg(
        gasto=("gasto", "sum"),
        impresiones=("impresiones", "sum"),
        clics=("clics", "sum"),
        leads=("leads", "sum"),
        ventas=("ventas", "sum"),
        subastas_ganadas=("gano_alumno", "sum"),
        subastas=("subasta_id", "count")
    ).reset_index()
    diario["win_rate"] = diario["subastas_ganadas"] / diario["subastas"]
    diario["gasto_acumulado"] = diario["gasto"].cumsum()
    return diario


def analizar_sensibilidad_puja(camp_row, df_competidores, df_mercado):
    multiplicadores = [0.5, 0.7, 0.85, 1.0, 1.2, 1.5, 2.0]
    resultados = []
    puja_original = camp_row["puja_base"]

    for mult in multiplicadores:
        camp_mod = camp_row.copy()
        camp_mod["puja_base"] = puja_original * mult
        df_plan_mod = pd.DataFrame([camp_mod])

        df_sim_s = simular(df_plan_mod, df_competidores, df_mercado)
        df_res_s = resumen_resultados(df_sim_s)

        if len(df_res_s) > 0:
            row = df_res_s.iloc[0]
            resultados.append({
                "Multiplicador": f"{mult:.2f}x",
                "Puja": round(puja_original * mult, 4),
                "Win Rate": round(row["win_rate"], 3),
                "CPC Real": round(row["cpc_real"], 4),
                "Impresiones": int(row["impresiones"]),
                "Clics": int(row["clics"]),
                "Leads": int(row["leads"]),
                "ROAS": round(row["roas"], 2)
            })

    return pd.DataFrame(resultados)


# -----------------------------
# APP
# -----------------------------

if uploaded_file:

    df_plan = pd.read_excel(uploaded_file, sheet_name="plan")
    df_competidores = pd.read_excel(uploaded_file, sheet_name="competidores")
    df_mercado = pd.read_excel(uploaded_file, sheet_name="mercado")

    columnas_plan = [
        "marca", "plataforma", "campaña", "objetivo", "presupuesto", "dias",
        "puja_base", "ctr_esperado", "cvr_esperado", "tasa_cierre",
        "ticket_promedio", "quality_score", "calidad_creativa", "engagement"
    ]

    columnas_comp = [
        "competidor", "plataforma", "puja_base", "presupuesto_estimado",
        "quality_score", "calidad_creativa", "engagement",
        "ctr_estimado", "cvr_estimado", "fuerza_marca"
    ]

    columnas_mercado = [
        "plataforma", "subastas_diarias", "cpc_promedio", "cpm_promedio",
        "ctr_promedio", "cvr_promedio", "nivel_competencia", "ruido"
    ]

    valido = (
        validar_columnas(df_plan, columnas_plan, "plan") and
        validar_columnas(df_competidores, columnas_comp, "competidores") and
        validar_columnas(df_mercado, columnas_mercado, "mercado")
    )

    if valido:

        tab1, tab2, tab3, tab4 = st.tabs([
            "📋 Datos del Plan",
            "🎯 Laboratorio de Pujas",
            "🚀 Simulación Completa",
            "📈 Análisis de Sensibilidad"
        ])

        # ---- TAB 1: Datos ----
        with tab1:
            st.subheader("Plan cargado")
            st.dataframe(df_plan, use_container_width=True)

            st.subheader("Competidores cargados")
            st.dataframe(df_competidores, use_container_width=True)

            st.subheader("Mercado cargado")
            st.dataframe(df_mercado, use_container_width=True)

        # ---- TAB 2: Laboratorio de Pujas ----
        with tab2:
            st.subheader("Laboratorio de Pujas")
            st.markdown(
                "Ajusta los parámetros y simula subastas individuales en tiempo real. "
                "Ve quién gana y qué posición ocupa tu marca."
            )

            camp_sel = st.selectbox("Campaña", df_plan["campaña"].tolist(), key="sel_lab")
            camp_row = df_plan[df_plan["campaña"] == camp_sel].iloc[0]
            plataforma_sel = camp_row["plataforma"]
            mercado_row = df_mercado[df_mercado["plataforma"] == plataforma_sel].iloc[0]
            competidores_sel = df_competidores[df_competidores["plataforma"] == plataforma_sel]
            ruido_m = float(mercado_row["ruido"])

            st.caption(f"Plataforma: **{plataforma_sel}** — Competidores en esta plataforma: **{len(competidores_sel)}**")

            col_a, col_b, col_c = st.columns(3)
            with col_a:
                puja_adj = st.slider(
                    "Puja base",
                    min_value=round(float(camp_row["puja_base"]) * 0.3, 4),
                    max_value=round(float(camp_row["puja_base"]) * 3.0, 4),
                    value=float(camp_row["puja_base"]),
                    step=round(float(camp_row["puja_base"]) * 0.05, 4),
                    format="%.4f"
                )
            with col_b:
                qs_adj = st.slider(
                    "Quality Score / Calidad",
                    min_value=1.0,
                    max_value=10.0,
                    value=float(camp_row["quality_score"]),
                    step=0.5
                )
            with col_c:
                n_sims = st.slider("Número de subastas a simular", 5, 200, 50)

            if st.button("▶ Simular subastas", key="btn_lab"):
                wins = 0
                posiciones = []
                ultimo_ranking = None

                for _ in range(n_sims):
                    ranking = simular_subasta_unica(
                        plataforma=plataforma_sel,
                        puja_val=puja_adj,
                        quality_score_a=qs_adj,
                        ctr_a=camp_row["ctr_esperado"],
                        cvr_a=camp_row["cvr_esperado"],
                        calidad_creativa_a=camp_row["calidad_creativa"],
                        engagement_a=camp_row["engagement"],
                        marca_alumno=camp_row["marca"],
                        competidores_df=competidores_sel,
                        ruido_mercado=ruido_m
                    )
                    gano = ranking[0]["Tipo"] == "Tu marca"
                    pos = next(i + 1 for i, p in enumerate(ranking) if p["Tipo"] == "Tu marca")
                    if gano:
                        wins += 1
                    posiciones.append(pos)
                    ultimo_ranking = ranking

                win_pct = wins / n_sims
                avg_pos = np.mean(posiciones)

                col_m1, col_m2, col_m3 = st.columns(3)
                col_m1.metric("Subastas ganadas", f"{wins} / {n_sims}")
                col_m2.metric("Win Rate", f"{win_pct:.1%}")
                col_m3.metric("Posición promedio", f"{avg_pos:.1f}")

                st.markdown("#### Detalle de la última subasta simulada")
                df_ranking = pd.DataFrame(ultimo_ranking)
                df_ranking.insert(0, "Pos", range(1, len(df_ranking) + 1))

                def highlight_alumno(row):
                    if row["Tipo"] == "Tu marca":
                        return ["background-color: #d4edda; font-weight: bold"] * len(row)
                    return [""] * len(row)

                st.dataframe(
                    df_ranking.style.apply(highlight_alumno, axis=1),
                    use_container_width=True,
                    hide_index=True
                )

                st.markdown("#### Score por participante")
                df_chart = df_ranking.set_index("Participante")[["Score"]]
                st.bar_chart(df_chart)

                # Distribución de posiciones
                st.markdown("#### Distribución de posiciones obtenidas")
                pos_counts = pd.Series(posiciones).value_counts().sort_index()
                pos_counts.index = [f"Posición {p}" for p in pos_counts.index]
                st.bar_chart(pos_counts)

        # ---- TAB 3: Simulación Completa ----
        with tab3:
            if "df_sim" not in st.session_state:
                st.session_state.df_sim = None
                st.session_state.df_resumen = None

            if st.button("▶ Ejecutar simulación completa", key="btn_sim"):
                with st.spinner("Simulando subastas... puede tomar unos segundos."):
                    st.session_state.df_sim = simular(df_plan, df_competidores, df_mercado)
                    st.session_state.df_resumen = resumen_resultados(st.session_state.df_sim)

            if st.session_state.df_sim is not None:
                df_sim = st.session_state.df_sim
                df_resumen = st.session_state.df_resumen

                st.success("Simulación completada")

                total_gasto = df_resumen["gasto"].sum()
                total_impresiones = df_resumen["impresiones"].sum()
                total_clics = df_resumen["clics"].sum()
                total_leads = df_resumen["leads"].sum()
                total_ventas = df_resumen["ventas"].sum()
                total_ingresos = df_resumen["ingresos"].sum()
                roas_total = total_ingresos / total_gasto if total_gasto > 0 else 0

                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Gasto", f"S/ {total_gasto:,.2f}")
                col2.metric("Impresiones", f"{total_impresiones:,.0f}")
                col3.metric("Clics", f"{total_clics:,.0f}")
                col4.metric("Leads", f"{total_leads:,.0f}")

                col5, col6, col7, col8 = st.columns(4)
                col5.metric("Ventas", f"{total_ventas:,.0f}")
                col6.metric("Ingresos", f"S/ {total_ingresos:,.2f}")
                col7.metric("ROAS", f"{roas_total:.2f}")
                col8.metric("Subastas simuladas", f"{len(df_sim):,.0f}")

                st.subheader("Resumen por plataforma y campaña")
                st.dataframe(df_resumen, use_container_width=True)

                # Evolución diaria
                df_diario = resumen_diario(df_sim)

                st.subheader("Evolución diaria del gasto")
                st.line_chart(df_diario.set_index("dia")[["gasto", "gasto_acumulado"]])

                st.subheader("Evolución diaria de KPIs")
                st.line_chart(df_diario.set_index("dia")[["impresiones", "clics", "leads"]])

                st.subheader("Win Rate diario")
                st.line_chart(df_diario.set_index("dia")[["win_rate"]])

                st.subheader("Distribución de gasto por plataforma")
                st.bar_chart(df_resumen.groupby("plataforma")["gasto"].sum())

                st.subheader("Win Rate por campaña")
                st.bar_chart(df_resumen.set_index("campaña")["win_rate"])

                st.subheader("Dataset generado (primeras 1 000 filas)")
                st.dataframe(df_sim.head(1000), use_container_width=True)

                csv = df_sim.to_csv(index=False).encode("utf-8")
                st.download_button(
                    "Descargar dataset simulado",
                    csv,
                    "dataset_simulado.csv",
                    "text/csv"
                )

                st.subheader("Alertas automáticas")
                for _, row in df_resumen.iterrows():
                    if row["win_rate"] < 0.25:
                        st.warning(
                            f"**{row['campaña']}** en {row['plataforma']}: "
                            f"win rate bajo ({row['win_rate']:.1%}). La puja o calidad puede ser insuficiente."
                        )
                    if row["ctr_real"] < 0.005 and row["impresiones"] > 0:
                        st.warning(
                            f"**{row['campaña']}** en {row['plataforma']}: "
                            f"CTR real bajo ({row['ctr_real']:.2%}). Revisar creatividad, segmentación o mensaje."
                        )
                    if row["roas"] < 1 and row["ventas"] > 0:
                        st.warning(
                            f"**{row['campaña']}** en {row['plataforma']}: "
                            f"ROAS menor a 1. La campaña no recupera la inversión."
                        )

        # ---- TAB 4: Análisis de Sensibilidad ----
        with tab4:
            st.subheader("Análisis de Sensibilidad de Puja")
            st.markdown(
                "Compara el rendimiento de una campaña a **distintos niveles de puja** "
                "(desde 0.5× hasta 2× la puja base). "
                "Útil para encontrar el punto óptimo entre win rate y costo."
            )

            camp_sens_sel = st.selectbox("Campaña", df_plan["campaña"].tolist(), key="sel_sens")
            camp_sens_row = df_plan[df_plan["campaña"] == camp_sens_sel].iloc[0]
            st.caption(f"Puja base actual: **{camp_sens_row['puja_base']}**")

            if st.button("▶ Analizar sensibilidad", key="btn_sens"):
                with st.spinner("Ejecutando 7 simulaciones con distintas pujas..."):
                    df_sens = analizar_sensibilidad_puja(camp_sens_row, df_competidores, df_mercado)

                st.success("Análisis completado")
                st.dataframe(df_sens, use_container_width=True, hide_index=True)

                col_s1, col_s2 = st.columns(2)

                with col_s1:
                    st.markdown("#### Win Rate según nivel de puja")
                    st.bar_chart(df_sens.set_index("Multiplicador")[["Win Rate"]])

                with col_s2:
                    st.markdown("#### CPC Real según nivel de puja")
                    st.bar_chart(df_sens.set_index("Multiplicador")[["CPC Real"]])

                st.markdown("#### Volumen (Impresiones / Clics / Leads) según nivel de puja")
                st.line_chart(df_sens.set_index("Multiplicador")[["Impresiones", "Clics", "Leads"]])

                st.markdown("#### ROAS según nivel de puja")
                st.bar_chart(df_sens.set_index("Multiplicador")[["ROAS"]])

                mejor_roas = df_sens.loc[df_sens["ROAS"].idxmax()]
                mejor_wr = df_sens.loc[df_sens["Win Rate"].idxmax()]

                st.info(
                    f"**Para maximizar ROAS** → puja `{mejor_roas['Multiplicador']}` "
                    f"(ROAS: {mejor_roas['ROAS']:.2f})  \n"
                    f"**Para maximizar Win Rate** → puja `{mejor_wr['Multiplicador']}` "
                    f"(Win Rate: {mejor_wr['Win Rate']:.1%})"
                )
