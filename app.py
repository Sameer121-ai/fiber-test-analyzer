import streamlit as st
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")
import pandas as pd
from analyzer import analyze_otdr, analyze_bert, generate_otdr_trace
from report_export import export_otdr_excel, export_bert_excel, export_otdr_pdf

st.set_page_config(page_title="Fiber Test Analyzer", layout="wide")
st.title("Fiber Test Analyzer")
st.markdown("**Network Deployment Tools | Mohammad Sameeruddin**")
st.divider()

tab1, tab2 = st.tabs(["OTDR Analysis", "BERT Analysis"])

with tab1:
    st.header("OTDR Test Analysis")
    col1, col2 = st.columns(2)
    with col1:
        fiber_length = st.number_input("Fiber Length (km)", min_value=0.1, max_value=1000.0, value=10.0)
        launch_power = st.number_input("Launch Power (dBm)", min_value=-10.0, max_value=10.0, value=3.0)
    with col2:
        received_power = st.number_input("Received Power (dBm)", min_value=-50.0, max_value=10.0, value=-5.0)
        num_events = st.number_input("Number of Events", min_value=0, max_value=20, value=3)

    st.divider()
    st.subheader("Event Data")
    event_data = []
    for i in range(num_events):
        st.markdown(f"**Event {i+1}**")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            pos = st.number_input(f"Position (km)", min_value=0.0, max_value=float(fiber_length), value=float(fiber_length * (i+1) / (num_events+1)), key=f"pos_{i}")
        with col2:
            etype = st.selectbox(f"Type", ["Splice", "Connector", "Bend", "Break", "Reflection"], key=f"type_{i}")
        with col3:
            loss = st.number_input(f"Loss (dB)", min_value=0.0, max_value=10.0, value=0.2, key=f"loss_{i}")
        with col4:
            reflection = st.number_input(f"Reflection (dB)", min_value=-80.0, max_value=0.0, value=-60.0, key=f"ref_{i}")
        event_data.append({"position": pos, "type": etype, "loss": loss, "reflection": reflection})

    st.divider()
    if st.button("Analyze OTDR Results", type="primary"):
        results = analyze_otdr(fiber_length, launch_power, received_power, num_events, event_data)

        if results["status"] == "PASS":
            st.success(f"OTDR Test Status: PASS - Total Loss: {results['total_loss_db']} dB")
        else:
            st.error(f"OTDR Test Status: FAIL - Total Loss: {results['total_loss_db']} dB")

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Loss", f"{results['total_loss_db']} dB")
        col2.metric("Avg Loss/km", f"{results['avg_loss_per_km']} dB/km")
        col3.metric("Total Events", results["num_events"])
        col4.metric("Status", results["status"])

        st.divider()
        st.subheader("OTDR Trace")
        positions, powers = generate_otdr_trace(fiber_length, launch_power, results["avg_loss_per_km"], event_data)
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(positions, powers, color="blue", linewidth=2, label="Signal Power (dBm)")
        for e in event_data:
            ax.axvline(x=e["position"], color="red", linestyle="--", alpha=0.5, label=f"{e['type']} at {e['position']}km")
        ax.set_xlabel("Distance (km)")
        ax.set_ylabel("Power (dBm)")
        ax.set_title("OTDR Trace")
        ax.grid(True, alpha=0.3)
        ax.legend()
        st.pyplot(fig)
        plt.close()

        st.divider()
        st.subheader("Event Analysis")
        events_df = pd.DataFrame(results["events"])
        st.dataframe(events_df, use_container_width=True)

        st.divider()
        st.subheader("Download Reports")
        col1, col2 = st.columns(2)
        with col1:
            excel_file = export_otdr_excel(results)
            with open(excel_file, "rb") as f:
                st.download_button(label="Download Excel Report", data=f, file_name="otdr_report.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        with col2:
            pdf_file = export_otdr_pdf(results)
            with open(pdf_file, "rb") as f:
                st.download_button(label="Download PDF Report", data=f, file_name="otdr_report.pdf", mime="application/pdf")

with tab2:
    st.header("BERT Test Analysis")
    col1, col2, col3 = st.columns(3)
    with col1:
        test_duration = st.number_input("Test Duration (hrs)", min_value=0.1, max_value=72.0, value=24.0)
    with col2:
        bits_transmitted = st.number_input("Bits Transmitted", min_value=1000, max_value=1000000000000, value=1000000000000)
    with col3:
        errors_detected = st.number_input("Errors Detected", min_value=0, max_value=1000000, value=0)

    st.divider()
    if st.button("Analyze BERT Results", type="primary"):
        results = analyze_bert(test_duration, bits_transmitted, errors_detected)

        if results["status"] == "PASS":
            st.success(f"BERT Test Status: PASS - BER: {results['ber_scientific']} - {results['severity']}")
        else:
            st.error(f"BERT Test Status: FAIL - BER: {results['ber_scientific']} - {results['severity']}")

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Bits Transmitted", f"{bits_transmitted:,}")
        col2.metric("Errors Detected", f"{errors_detected:,}")
        col3.metric("BER", results["ber_scientific"])
        col4.metric("Severity", results["severity"])

        st.divider()
        st.subheader("Download BERT Report")
        excel_file = export_bert_excel(results)
        with open(excel_file, "rb") as f:
            st.download_button(label="Download Excel Report", data=f, file_name="bert_report.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
