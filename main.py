import tkinter as tk
from tkinter import ttk, filedialog
import pandas as pd
from Calculating import run_seismic_model
from Data_Slip_rate import slip_rate_data, megathrust_segments, megathrust_config

# Mekanisme sesar yang didukung
supported_fault_types = [
    "strike-slip", "Left-lateral SS", "Right-lateral SS",
    "Strike-slip sinistral", "Strike-slip dextral",
    "reverse-slip", "Thrust", "normal",
    "Oblique (Thrust-sinistral)", "Thrust-strike-slip"
]

# Inisialisasi GUI
root = tk.Tk()
root.title("Recurrence Interval Calculator")

# Frame Input
frame_input = ttk.LabelFrame(root, text="Input Parameter")
frame_input.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

# Source Type
ttk.Label(frame_input, text="Jenis Sumber:").grid(row=0, column=0, sticky="w")
source_type_var = tk.StringVar()
source_type_menu = ttk.Combobox(frame_input, textvariable=source_type_var, state="readonly")
source_type_menu['values'] = ["Patahan", "Megathrust"]
source_type_menu.grid(row=0, column=1)

# Fault Type
ttk.Label(frame_input, text="Fault Type:").grid(row=1, column=0, sticky="w")
fault_type_var = tk.StringVar()
fault_type_menu = ttk.Combobox(frame_input, textvariable=fault_type_var, state="readonly")
fault_type_menu.grid(row=1, column=1)

# Segmen
ttk.Label(frame_input, text="Segmen:").grid(row=2, column=0, sticky="w")
segment_var = tk.StringVar()
segment_menu = ttk.Combobox(frame_input, textvariable=segment_var, state="readonly")
segment_menu.grid(row=2, column=1)

# Jenis Megathrust
ttk.Label(frame_input, text="Jenis Megathrust:").grid(row=2, column=2, sticky="w")
megathrust_type_var = tk.StringVar()
megathrust_type_menu = ttk.Combobox(frame_input, textvariable=megathrust_type_var, state="readonly")
megathrust_type_menu.grid(row=2, column=3)

# Magnitude Awal
ttk.Label(frame_input, text="Magnitude Awal:").grid(row=3, column=0, sticky="w")
entry_magnitude = ttk.Entry(frame_input)
entry_magnitude.grid(row=3, column=1)

# Magnitude Minimum
ttk.Label(frame_input, text="Magnitude Minimum:").grid(row=4, column=0, sticky="w")
entry_min_magnitude = ttk.Entry(frame_input)
entry_min_magnitude.grid(row=4, column=1)

# Frame Output
frame_output = ttk.LabelFrame(root, text="Hasil Perhitungan")
frame_output.grid(row=1, column=0, padx=10, pady=10, sticky="ew")

output_text = tk.Text(frame_output, height=25, width=110)
output_text.pack()

# Update fault type berdasarkan source
def update_fault_type(*args):
    if source_type_var.get() == "Patahan":
        fault_type_menu['values'] = supported_fault_types
        fault_type_var.set("")
        segment_menu.set("")
        segment_menu['values'] = []
        megathrust_type_menu['values'] = []
        megathrust_type_var.set("")
    elif source_type_var.get() == "Megathrust":
        fault_type_menu['values'] = ["reverse-slip"]
        fault_type_var.set("reverse-slip")
        megathrust_type_menu['values'] = ["Sumatera Megathrust", "Sunda-Strait Megathrust"]
        megathrust_type_var.set("")
        segment_menu.set("")
        segment_menu['values'] = []

source_type_var.trace_add("write", update_fault_type)

# Update segmen berdasarkan mekanisme
def update_segment_menu(*args):
    mekanisme = fault_type_var.get()
    if source_type_var.get() == "Patahan":
        segmen_list = [k for k, v in slip_rate_data.items() if v["mechanism"] == mekanisme]
        segment_menu['values'] = segmen_list
        segment_var.set("")

fault_type_var.trace_add("write", update_segment_menu)

# Update segmen berdasarkan jenis Megathrust
def update_megathrust_segment(*args):
    pilihan = megathrust_type_var.get()
    if pilihan == "Sumatera Megathrust":
        segment_menu['values'] = [
            "Mentawai Pagai", "Enggano", "Aceh Andaman", "Nias Simelue",
            "Batu", "Mentawai Siberut", "Mentawai", "Batu Mentawai Siberut"
        ]
    elif pilihan == "Sunda-Strait Megathrust":
        segment_menu['values'] = ["Selat Sunda-Banten"]
    segment_var.set("")

megathrust_type_var.trace_add("write", update_megathrust_segment)

# Fungsi perhitungan
def proses_perhitungan():
    segment = segment_var.get()
    try:
        magnitude = float(entry_magnitude.get())
        min_magnitude = float(entry_min_magnitude.get())
    except ValueError:
        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, "[ERROR] Input magnitude tidak valid.\n")
        return

    if not segment:
        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, "[ERROR] Segmen belum dipilih.\n")
        return

    if min_magnitude > magnitude:
        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, "[ERROR] Magnitude minimum tidak boleh lebih besar dari magnitude awal.\n")
        return

    result = run_seismic_model(segment, magnitude, min_magnitude)

    output_text.delete("1.0", tk.END)
    output_text.insert(tk.END, f"Mekanisme: {result['mechanism']}\n\n")
    output_text.insert(tk.END, "Magnitude | Scaled Rate | Slip (m) | Slip Rate (mm/yr) | Actual Rate (/yr) | Recurrence (yr)\n")
    output_text.insert(tk.END, "-"*95 + "\n")

    for i, mag in enumerate(result["magnitudes"]):
        output_text.insert(tk.END, f"{mag:<9} | {result['scaled_rates'][i]:<12.5f} | {result['slip_amounts'][i]:<9.5f} | {result['slip_rates'][i]:<17.5f} | {result['actual_rates'][i]:<17.5f} | {result['recurrence_intervals'][i]:.2f}\n")

    total_scaled_rate = sum(result['slip_rates'])

    if segment in megathrust_segments:
        total_rate = megathrust_config["rate"] / 1000
    elif segment in slip_rate_data:
        total_rate = slip_rate_data[segment]["rate"] / 1000
    else:
        output_text.insert(tk.END, f"[ERROR] Segmen '{segment}' tidak ditemukan.\n")
        return

    scaling = total_rate / total_scaled_rate

    output_text.insert(tk.END, "\n")
    output_text.insert(tk.END, f"Total Scaled Rate: {total_scaled_rate:.6f}\n")
    output_text.insert(tk.END, f"Total Rate: {total_rate:.6f}\n")
    output_text.insert(tk.END, f"Scaling: {scaling:.6f}\n")
    output_text.insert(tk.END, f"Recurrence Rate: {result['recurrence_rate']:.6f} tahun\n")

# Fungsi simpan ke Excel
def simpan_ke_excel():
    segment = segment_var.get()
    try:
        magnitude = float(entry_magnitude.get())
        min_magnitude = float(entry_min_magnitude.get())
    except ValueError:
        output_text.insert(tk.END, "[ERROR] Input magnitude tidak valid.\n")
        return

    result = run_seismic_model(segment, magnitude, min_magnitude)

    data = {
        "Magnitude": result["magnitudes"],
        "Scaled Rate": result["scaled_rates"],
        "Slip Amount (m)": result["slip_amounts"],
        "Slip Rate (mm/year)": result["slip_rates"],
        "Actual Rate (/year)": result["actual_rates"],
        "Recurrence Interval (years)": result["recurrence_intervals"]
    }

    df = pd.DataFrame(data)
    file_path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")])
    if file_path:
        df.to_excel(file_path, index=False)
        output_text.insert(tk.END, f"\n[INFO] Data berhasil disimpan ke {file_path}\n")

# Tombol Hitung
ttk.Button(frame_input, text="Hitung", command=proses_perhitungan).grid(row=5, column=0, columnspan=2, pady=5)

# Tombol Simpan
ttk.Button(frame_input, text="Simpan ke Excel", command=simpan_ke_excel).grid(row=6, column=0, columnspan=2, pady=5)

# Jalankan GUI
root.mainloop()
