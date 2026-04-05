import numpy as np
from datetime import datetime

def analyze_otdr(fiber_length_km, launch_power_dbm, received_power_dbm, num_events, event_data):
    total_loss = launch_power_dbm - received_power_dbm
    avg_loss_per_km = total_loss / fiber_length_km if fiber_length_km > 0 else 0
    events = []
    for i, e in enumerate(event_data):
        loss = e.get("loss", 0)
        if loss > 0.5:
            severity = "Critical"
        elif loss > 0.3:
            severity = "Warning"
        else:
            severity = "Normal"
        events.append({
            "Event #": i + 1,
            "Position (km)": e.get("position", 0),
            "Event Type": e.get("type", "Splice"),
            "Loss (dB)": loss,
            "Reflection (dB)": e.get("reflection", -60),
            "Severity": severity
        })
    status = "PASS" if total_loss < 10 and avg_loss_per_km < 0.4 else "FAIL"
    return {
        "fiber_length_km": fiber_length_km,
        "launch_power_dbm": launch_power_dbm,
        "received_power_dbm": received_power_dbm,
        "total_loss_db": round(total_loss, 2),
        "avg_loss_per_km": round(avg_loss_per_km, 4),
        "num_events": len(events),
        "events": events,
        "status": status,
        "test_date": datetime.now().strftime("%Y-%m-%d %H:%M")
    }

def analyze_bert(test_duration_hrs, bits_transmitted, errors_detected):
    ber = errors_detected / bits_transmitted if bits_transmitted > 0 else 0
    if ber == 0:
        status = "PASS"
        severity = "Excellent"
    elif ber < 1e-12:
        status = "PASS"
        severity = "Good"
    elif ber < 1e-9:
        status = "PASS"
        severity = "Acceptable"
    else:
        status = "FAIL"
        severity = "Critical"
    return {
        "test_duration_hrs": test_duration_hrs,
        "bits_transmitted": bits_transmitted,
        "errors_detected": errors_detected,
        "ber": ber,
        "ber_scientific": f"{ber:.2e}",
        "status": status,
        "severity": severity,
        "test_date": datetime.now().strftime("%Y-%m-%d %H:%M")
    }

def generate_otdr_trace(fiber_length_km, launch_power_dbm, avg_loss_per_km, event_data):
    positions = np.linspace(0, fiber_length_km, 500)
    powers = []
    for pos in positions:
        power = launch_power_dbm - (avg_loss_per_km * pos)
        for e in event_data:
            if pos >= e.get("position", 0):
                power -= e.get("loss", 0) * 0.1
        powers.append(power)
    return positions.tolist(), powers
