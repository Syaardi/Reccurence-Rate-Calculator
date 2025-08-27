from Data_Slip_rate import slip_rate_data, megathrust_segments, megathrust_config

def calculate_scaled_rate(prev_scaled_rate):
    return prev_scaled_rate * 10 ** 0.1

def calculate_slip_amount(magnitude, fault_type):
    if fault_type in [
        "strike-slip", "Left-lateral", "Right-lateral",
        "Strike-slip sinistral", "Strike-slip dextral"
    ]:
        return 10 ** (-6.32 + 0.90 * magnitude)
    elif fault_type in ["reverse", "Thrust", "reverse-slip"]:
        return 10 ** (-4.80 + 0.63 * magnitude)
    elif fault_type == "normal":
        return 10 ** (-4.45 + 0.63 * magnitude)
    elif fault_type in ["Oblique (Thrust-sinistral)", "Thrust-strike-slip"]:
        logD_thrust = -4.80 + 0.63 * magnitude
        logD_strike = -6.32 + 0.90 * magnitude
        avg_logD = (logD_thrust + logD_strike) / 2
        return 10 ** avg_logD
    else:
        return 10 ** (-4.80 + 0.69 * magnitude)

def calculate_slip_rate(slip_amount, scaled_rate):
    return slip_amount * scaled_rate

def calculate_actual_rate(scaled_rate, scaling):
    return scaled_rate * scaling

def calculate_recurrence_interval(actual_rate):
    if actual_rate == 0:
        raise ValueError("Actual rate tidak boleh nol.")
    return 1 / actual_rate

def run_seismic_model(segment_name, magnitude, min_magnitude):
    if segment_name in megathrust_segments:
        fault_mechanism = megathrust_config["mechanism"]
        slip_rate_value = megathrust_config["rate"]
    elif segment_name in slip_rate_data:
        fault_mechanism = slip_rate_data[segment_name]["mechanism"]
        slip_rate_value = slip_rate_data[segment_name]["rate"]
    else:
        raise ValueError(f"[ERROR] Segmen '{segment_name}' tidak ditemukan.")

    magnitudes = []
    scaled_rates = []
    slip_amounts = []
    slip_rates = []
    actual_rates = []
    recurrence_intervals = []

    current_magnitude = magnitude
    current_scaled_rate = 1.0

    while current_magnitude >= min_magnitude:
        magnitudes.append(round(current_magnitude, 1))
        scaled_rates.append(current_scaled_rate)

        slip_amount = calculate_slip_amount(current_magnitude, fault_mechanism)
        slip_rate = calculate_slip_rate(slip_amount, current_scaled_rate)

        slip_amounts.append(slip_amount)
        slip_rates.append(slip_rate)

        current_magnitude = round(current_magnitude - 0.1, 1)
        current_scaled_rate = calculate_scaled_rate(current_scaled_rate)

    total_scaled_rate = sum(slip_rates)
    total_rate = slip_rate_value / 1000  # konversi mm/tahun ke m/tahun
    scaling = total_rate / total_scaled_rate

    for rate in scaled_rates:
        actual_rate = calculate_actual_rate(rate, scaling)
        recurrence_interval = calculate_recurrence_interval(actual_rate)

        actual_rates.append(actual_rate)
        recurrence_intervals.append(recurrence_interval)
        
    recurrence_rate = 1 / sum(actual_rates)

    return {
        "mechanism": fault_mechanism,
        "magnitudes": magnitudes,
        "scaled_rates": scaled_rates,
        "slip_amounts": slip_amounts,
        "slip_rates": slip_rates,
        "actual_rates": actual_rates,
        "recurrence_intervals": recurrence_intervals,
        "recurrence_rate": recurrence_rate
    }
