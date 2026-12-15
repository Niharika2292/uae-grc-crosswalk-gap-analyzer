from io import BytesIO
import pandas as pd
import requests
import streamlit as st
from pydantic import BaseModel, Field
from openpyxl.styles import PatternFill, Font

OLLAMA_URL = "http://localhost:11434/api/chat"
DEFAULT_MODEL = "qwen2.5:14b"

st.set_page_config(page_title="UAE GRC Crosswalk & Gap Analyzer", layout="wide")


class ControlGapAnalysis(BaseModel):
    gap_status: str = Field(description="Compliant | Partial Gap | Critical Gap | Needs Legal Review")
    risk_severity: str = Field(description="Low | Medium | High | Critical")
    missing_local_requirements: str = Field(description="Specific UAE IA or UAE PDPL obligations missing from current control.")
    remediation_steps: str = Field(description="Concrete, actionable 2-3 step remediation plan.")
    target_artifact: str = Field(description="Policy | Procedure | DPIA | DPA / Contract | Technical Config | RoPA")
    human_verification_required: bool = Field(description="True if statutory legal interpretation or DPO sign-off is needed.")


def analyze_row_with_ollama(row: dict, jurisdiction: str, sector: str, model_name: str) -> dict:
    system_prompt = (
        "You are an expert UAE Governance, Risk, and Compliance (GRC) Auditor specializing in "
        "ISO/IEC 27001:2022, UAE Information Assurance (IA) Regulation, and UAE Federal Decree-Law No. 45 of 2021 (PDPL). "
        "Analyze the organization's current ISO 27001 control state against the mapped UAE IA and UAE PDPL requirements. "
        "IMPORTANT: If an ISO control is marked 'Not Applicable' or 'Missing in SoA' but has a mandatory UAE IA or PDPL mapping, "
        "flag it as a Critical Gap. Be concise, specific, and never invent article numbers."
    )

    user_prompt = f"""
    Organization Context:
    - Jurisdiction: {jurisdiction}
    - Sector: {sector}

    Control Mapping & Current State:
    - ISO 27001 Control: {row['ISO_Control_ID']} - {row['ISO_Control_Title']}
    - Mapping Type: {row['Mapping_Type']}
    - UAE IA Control & Priority: {row['UAE_IA_Control']} ({row['UAE_IA_Priority']})
    - UAE PDPL Article: {row['UAE_PDPL_Article']}
    - Local Regulatory Delta Notes: {row['Local_Delta_Notes']}
    - SoA Applicability: {row['Applicability']}
    - SoA Implementation Status: {row['Implementation_Status']}
    - SoA Justification: {row['Justification']}
    - Current Control Description: {row['Current_Control_Description']}

    Evaluate the compliance gap and return structured JSON.
    """

    payload = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "stream": False,
        "format": ControlGapAnalysis.model_json_schema(),
        "options": {"temperature": 0.1},
    }

    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=90)
        resp.raise_for_status()
        content = resp.json()["message"]["content"]
        parsed = ControlGapAnalysis.model_validate_json(content)
        return parsed.model_dump()
    except Exception as e:
        return {
            "gap_status": "Analysis Error",
            "risk_severity": "Unknown",
            "missing_local_requirements": f"Local LLM error: {e}",
            "remediation_steps": "Verify Ollama is running (`ollama serve`) and retry.",
            "target_artifact": "N/A",
            "human_verification_required": True,
        }


def build_excel_report(df_results: pd.DataFrame) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df_results.to_excel(writer, index=False, sheet_name="UAE_Gap_Analysis")
        ws = writer.sheets["UAE_Gap_Analysis"]

        header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font

        severity_colors = {
            "Critical": "FFC7CE",
            "High": "FFEB9C",
            "Medium": "FCE4D6",
            "Low": "C6EFCE",
        }
        sev_col_idx = df_results.columns.get_loc("risk_severity") + 1
        for row_idx in range(2, len(df_results) + 2):
            cell = ws.cell(row=row_idx, column=sev_col_idx)
            fill_hex = severity_colors.get(str(cell.value))
            if fill_hex:
                cell.fill = PatternFill(start_color=fill_hex, end_color=fill_hex, fill_type="solid")

        for col in ws.columns:
            max_len = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 55)

    return output.getvalue()


st.title("UAE GRC Multi-Framework Crosswalk & Gap Analyzer")
st.caption("ISO/IEC 27001:2022 ↔ UAE Information Assurance (IA) & UAE PDPL (100% Local AI via Ollama)")

with st.sidebar:
    st.header("1. Entity Scope & Local Model")
    jurisdiction = st.selectbox(
        "Jurisdiction",
        ["UAE Mainland (Federal PDPL + UAE IA)", "DIFC (DIFC Data Protection Law + UAE IA)", "ADGM (ADGM Data Protection Regs + UAE IA)"],
    )
    sector = st.selectbox("Industry Sector", ["FinTech / Financial Services", "Healthcare", "Technology / SaaS", "Retail / E-Commerce", "Government / Critical Infrastructure"])
    model_name = st.text_input("Local Ollama Model", value=DEFAULT_MODEL)
    st.info("Runs 100% offline on your laptop. Ensure Ollama is active before running.")

uploaded_file = st.file_uploader("2. Upload ISO 27001 Statement of Applicability (.xlsx)", type=["xlsx"])

if uploaded_file:
    soa_df = pd.read_excel(uploaded_file)
    crosswalk_df = pd.read_csv("crosswalk.csv")

    merged_df = pd.merge(
        crosswalk_df,
        soa_df,
        left_on="ISO_Control_ID",
        right_on="Control_ID",
        how="left",
    )
    merged_df["Applicability"] = merged_df["Applicability"].fillna("Missing in SoA")
    merged_df["Implementation_Status"] = merged_df["Implementation_Status"].fillna("Not Implemented")
    merged_df["Justification"] = merged_df["Justification"].fillna("No ISO 27001 equivalent")
    merged_df["Current_Control_Description"] = merged_df["Current_Control_Description"].fillna("Control not present in uploaded ISO 27001 SoA.")

    st.subheader("Matched Crosswalk Controls Preview")
    st.dataframe(merged_df[["ISO_Control_ID", "ISO_Control_Title", "UAE_IA_Control", "UAE_PDPL_Article", "Applicability", "Implementation_Status"]], use_container_width=True)

    if st.button("Run Local AI Gap Analysis", type="primary"):
        results = []
        progress = st.progress(0)
        total = len(merged_df)

        for idx, row in merged_df.iterrows():
            ai_out = analyze_row_with_ollama(row.to_dict(), jurisdiction, sector, model_name)
            combined = {
                "ISO_Control_ID": row["ISO_Control_ID"],
                "ISO_Control_Title": row["ISO_Control_Title"],
                "UAE_IA_Control": row["UAE_IA_Control"],
                "UAE_IA_Priority": row["UAE_IA_Priority"],
                "UAE_PDPL_Article": row["UAE_PDPL_Article"],
                "SoA_Status": f"{row['Applicability']} ({row['Implementation_Status']})",
                **ai_out,
            }
            results.append(combined)
            progress.progress((idx + 1) / total)

        results_df = pd.DataFrame(results)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Controls Evaluated", len(results_df))
        c2.metric("Critical / High Risks", len(results_df[results_df["risk_severity"].isin(["Critical", "High"])]))
        c3.metric("Net-New UAE Gaps", len(results_df[results_df["ISO_Control_ID"].str.startswith("NET-NEW")]))
        c4.metric("Legal / DPO Sign-Off Needed", int(results_df["human_verification_required"].sum()))

        st.subheader("Gap Analysis & Remediation Plan")
        st.dataframe(results_df, use_container_width=True)

        excel_bytes = build_excel_report(results_df)
        st.download_button(
            label="Download Color-Coded Excel Gap Report",
            data=excel_bytes,
            file_name="UAE_IA_PDPL_Gap_Analysis_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )