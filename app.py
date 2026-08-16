# ============================================================
# AI DOCUMENTATION
# AI tools used:
# - ChatGPT (GPT-5.6 Luna) for code generation, debugging,
#   and Streamlit app structure.
#
# Key prompts used:
# 1. "Build a Streamlit thermodynamics calculator for an
#    engineering project."
# 2. "Add interactive sidebar inputs, a Pandas results table,
#    and a Matplotlib P-V diagram."
# 3. "Add error handling so invalid engineering inputs produce
#    warnings instead of crashing the application."
#
# Most important manual fix/verification:
# - I manually verified the thermodynamic equations, units,
#   input limits, and calculated results to ensure the
#   AI-generated code was appropriate for an engineering
#   application.
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# ------------------------------------------------------------
# PAGE CONFIGURATION
# ------------------------------------------------------------

st.set_page_config(
    page_title="Thermodynamics Calculator",
    page_icon="🌡️",
    layout="wide"
)


# ------------------------------------------------------------
# TITLE AND INTRODUCTION
# ------------------------------------------------------------

st.title("Thermodynamics Calculator")
st.subheader("Ideal-Gas Process Analysis")
st.caption("Interactive engineering tool for analyzing ideal-gas thermodynamic processes.")

st.write(
    """
    This engineering application calculates important thermodynamic
    properties for selected ideal-gas processes. Use the controls in
    the sidebar to enter the initial conditions and select a process.
    The application then calculates the final state, work, heat
    transfer, and change in internal energy.
    """
)

st.info(
    "Instructions: Select a process from the sidebar, enter the "
    "required operating conditions, and click 'Calculate Results'."
)


# ------------------------------------------------------------
# SIDEBAR INPUTS
# ------------------------------------------------------------

st.sidebar.header("Input Parameters")

process = st.sidebar.selectbox(
    "Select Thermodynamic Process",
    ["Isothermal", "Isobaric", "Isochoric"]
)

P1 = st.sidebar.number_input(
    "Initial Pressure, P₁ (kPa)",
    min_value=0.1,
    max_value=10000.0,
    value=100.0,
    step=10.0
)

T1 = st.sidebar.number_input(
    "Initial Temperature, T₁ (K)",
    min_value=1.0,
    max_value=5000.0,
    value=300.0,
    step=10.0
)

V1 = st.sidebar.number_input(
    "Initial Volume, V₁ (m³)",
    min_value=0.001,
    max_value=1000.0,
    value=1.0,
    step=0.1
)

R = st.sidebar.number_input(
    "Gas Constant, R (J/kg·K)",
    min_value=1.0,
    max_value=1000.0,
    value=287.0,
    step=1.0
)

gamma = st.sidebar.slider(
    "Specific Heat Ratio, γ",
    min_value=1.01,
    max_value=1.67,
    value=1.40,
    step=0.01
)

V2 = st.sidebar.number_input(
    "Final Volume, V₂ (m³)",
    min_value=0.001,
    max_value=1000.0,
    value=2.0,
    step=0.1
)

calculate = st.sidebar.button("Calculate Results")


# ------------------------------------------------------------
# CALCULATION FUNCTION
# ------------------------------------------------------------

def calculate_process(process, P1, T1, V1, V2, R, gamma):

    # Convert pressure from kPa to Pa
    P1_pa = P1 * 1000

    # Calculate mass from ideal gas equation:
    # PV = mRT
    mass = (P1_pa * V1) / (R * T1)

    # Specific heats
    cv = R / (gamma - 1)
    cp = gamma * cv

    if process == "Isothermal":

        T2 = T1

        P2_pa = (P1_pa * V1) / V2
        P2 = P2_pa / 1000

        delta_U = 0

        work = P1_pa * V1 * np.log(V2 / V1)

        heat = work

    elif process == "Isobaric":

        P2 = P1

        T2 = T1 * (V2 / V1)

        delta_U = mass * cv * (T2 - T1)

        work = P1_pa * (V2 - V1)

        heat = delta_U + work

    else:  # Isochoric

        # For an isochoric process, V2 = V1
        V2 = V1

        P2 = P1

        T2 = T1

        delta_U = 0

        work = 0

        heat = 0

    return mass, T2, P2, work, heat, delta_U


# ------------------------------------------------------------
# RESULTS
# ------------------------------------------------------------

if calculate:

    try:

        # Basic validation
        if P1 <= 0 or T1 <= 0 or V1 <= 0 or V2 <= 0 or R <= 0:
            st.warning(
                "All pressure, temperature, volume, and gas constant "
                "values must be greater than zero."
            )
            st.stop()

        if process == "Isobaric" and V2 <= 0:
            st.warning("Final volume must be greater than zero.")
            st.stop()

        # Perform calculations
        mass, T2, P2, work, heat, delta_U = calculate_process(
            process, P1, T1, V1, V2, R, gamma
        )

        # ----------------------------------------------------
        # RESULTS DISPLAY
        # ----------------------------------------------------

        st.header("Calculation Results")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Mass of Gas", f"{mass:.3f} kg")

        with col2:
            st.metric("Final Temperature", f"{T2:.2f} K")

        with col3:
            st.metric("Final Pressure", f"{P2:.2f} kPa")

        # ----------------------------------------------------
        # PANDAS RESULTS TABLE
        # ----------------------------------------------------

        st.subheader("Thermodynamic Results")

        results = pd.DataFrame({
            "Property": [
                "Initial Pressure",
                "Final Pressure",
                "Initial Temperature",
                "Final Temperature",
                "Initial Volume",
                "Final Volume",
                "Work Done",
                "Heat Transfer",
                "Change in Internal Energy"
            ],
            "Value": [
                P1,
                P2,
                T1,
                T2,
                V1,
                V2,
                work,
                heat,
                delta_U
            ],
            "Unit": [
                "kPa",
                "kPa",
                "K",
                "K",
                "m³",
                "m³",
                "J",
                "J",
                "J"
            ]
        })

        st.dataframe(
            results,
            use_container_width=True,
            hide_index=True
        )

        # ----------------------------------------------------
        # P-V DIAGRAM
        # ----------------------------------------------------

        st.subheader("P–V Diagram")

        if process == "Isothermal":

            volumes = np.linspace(V1, V2, 100)
            pressures = (P1_pa * V1) / volumes / 1000

        elif process == "Isobaric":

            volumes = np.linspace(V1, V2, 100)
            pressures = np.full_like(volumes, P1)

        else:

            volumes = np.array([V1, V1])
            pressures = np.array([P1, P1])

        fig, ax = plt.subplots()

        ax.plot(volumes, pressures)

        ax.scatter(
            [V1, V2],
            [P1, P2],
            s=60
        )

        ax.set_xlabel("Volume (m³)")
        ax.set_ylabel("Pressure (kPa)")
        ax.set_title(f"{process} Process")
        ax.grid(True)

        st.pyplot(fig)

        # ----------------------------------------------------
        # ENGINEERING INTERPRETATION
        # ----------------------------------------------------

        st.subheader("Engineering Interpretation")

        if process == "Isothermal":

            st.write(
                "For an isothermal process, temperature remains constant. "
                "Therefore, the change in internal energy is zero for an "
                "ideal gas, and the heat supplied to the gas is equal to "
                "the work done by the gas."
            )

        elif process == "Isobaric":

            st.write(
                "For an isobaric process, pressure remains constant. "
                "Changing the volume causes the temperature to change, "
                "which results in changes in both internal energy and "
                "heat transfer."
            )

        else:

            st.write(
                "For an isochoric process, volume remains constant. "
                "Since there is no change in volume, boundary work is "
                "zero."
            )

    except Exception as e:

        st.warning(
            f"Unable to complete the calculation. Please check your "
            f"inputs. Error: {e}"
        )

else:

    st.write(
        "Enter your operating conditions in the sidebar and click "
        "**Calculate Results** to begin the analysis."
    )
