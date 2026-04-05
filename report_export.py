import pandas as pd
from reportlab.lib.pagesizes import landscape, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime

def export_otdr_excel(results, filename="otdr_report.xlsx"):
    summary = {
        "Parameter": ["Fiber Length (km)", "Launch Power (dBm)", "Received Power (dBm)", "Total Loss (dB)", "Avg Loss/km (dB/km)", "Total Events", "Status", "Test Date"],
        "Value": [results["fiber_length_km"], results["launch_power_dbm"], results["received_power_dbm"], results["total_loss_db"], results["avg_loss_per_km"], results["num_events"], results["status"], results["test_date"]]
    }
    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        pd.DataFrame(summary).to_excel(writer, sheet_name="Summary", index=False)
        pd.DataFrame(results["events"]).to_excel(writer, sheet_name="Events", index=False)
    return filename

def export_bert_excel(results, filename="bert_report.xlsx"):
    data = {
        "Parameter": ["Test Duration (hrs)", "Bits Transmitted", "Errors Detected", "Bit Error Rate", "BER Scientific", "Status", "Severity", "Test Date"],
        "Value": [results["test_duration_hrs"], results["bits_transmitted"], results["errors_detected"], results["ber"], results["ber_scientific"], results["status"], results["severity"], results["test_date"]]
    }
    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        pd.DataFrame(data).to_excel(writer, sheet_name="BERT Results", index=False)
    return filename

def export_otdr_pdf(results, filename="otdr_report.pdf"):
    doc = SimpleDocTemplate(filename, pagesize=landscape(A4))
    styles = getSampleStyleSheet()
    elements = []
    elements.append(Paragraph("OTDR Fiber Test Report", styles["Title"]))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles["Normal"]))
    elements.append(Spacer(1, 12))
    summary_data = [
        ["Parameter", "Value"],
        ["Fiber Length", f"{results['fiber_length_km']} km"],
        ["Launch Power", f"{results['launch_power_dbm']} dBm"],
        ["Received Power", f"{results['received_power_dbm']} dBm"],
        ["Total Loss", f"{results['total_loss_db']} dB"],
        ["Avg Loss/km", f"{results['avg_loss_per_km']} dB/km"],
        ["Total Events", str(results["num_events"])],
        ["Status", results["status"]],
        ["Test Date", results["test_date"]]
    ]
    t = Table(summary_data, colWidths=[200, 200])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 20))
    if results["events"]:
        elements.append(Paragraph("Event Analysis", styles["Heading2"]))
        event_headers = ["Event #", "Position (km)", "Event Type", "Loss (dB)", "Reflection (dB)", "Severity"]
        event_rows = [event_headers] + [[str(e["Event #"]), str(e["Position (km)"]), e["Event Type"], str(e["Loss (dB)"]), str(e["Reflection (dB)"]), e["Severity"]] for e in results["events"]]
        et = Table(event_rows, repeatRows=1)
        et.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.darkgreen),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        elements.append(et)
    doc.build(elements)
    return filename
