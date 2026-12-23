import csv
import math
from pathlib import Path
import matplotlib.pyplot as plt


def main():
    try:
        # Read modal-frequency data
        filename = input("Enter CSV filename: ")
        rpm, modes = read_modal_data(filename)
        print(f"\nLoaded {len(rpm)} rotational speeds.")
        print(f"Found {len(modes)} modal branches.")

        # Ask the user which engine orders to plot
        user_input = input("Engine orders (e.g. 2,4,6): ")
        engine_orders = parse_engine_orders(user_input)

        # Detect potential resonance crossings
        resonances = find_resonances(rpm, modes, engine_orders)

        # Generate the Campbell diagram
        plot_file = "outputs/campbell_diagram.png"

        plot_campbell(
            rpm, modes, engine_orders, plot_file, resonances
        )

        # Export resonance results
        csv_file = "outputs/resonance_summary.csv"
        save_resonances(resonances, csv_file)

        # Display detected crossings
        print("\nPotential resonance crossings:")
        print("-" * 60)

        if not resonances:
            print("No crossings detected in the supplied RPM range.")
        for resonance in resonances:
            print(
                f"{resonance['Mode']} | "
                f"EO {resonance['EO']} | "
                f"RPM = {resonance['Critical_RPM']:.2f} | "
                f"Frequency = {resonance['Frequency_Hz']:.2f} Hz"
            )
        print(f"\nDiagram saved to: {plot_file}")
        print(f"Resonance table saved to: {csv_file}")

    except (OSError, ValueError, TypeError) as error:
        print(f"Error: {error}")

# --------------------------------------------------
# Calculate engine-order excitation frequency
# --------------------------------------------------

def calculate_eo_frequency(rpm, eo):
    if not math.isfinite(rpm) or rpm < 0:
        raise ValueError("RPM must be a non-negative number")
    if not isinstance(eo, int) or isinstance(eo, bool) or eo <= 0:
        raise ValueError("Engine order must be a positive integer")
    return rpm * eo / 60

# --------------------------------------------------
# Read modal frequencies from CSV
# --------------------------------------------------

def read_modal_data(filename):
    rpm = []
    modes = {}
    with open(filename, newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or "RPM" not in reader.fieldnames:
            raise ValueError("CSV must contain an RPM column")
        if len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError("Duplicate CSV column names")
        mode_names = [
            name for name in reader.fieldnames
            if name.startswith("Mode_")
        ]
        if not mode_names:
            raise ValueError("CSV must contain at least one mode")
        for name in mode_names:
            modes[name] = []
        for row in reader:
            if None in row or any(
                value is None or value.strip() == ""
                for value in row.values()
            ):
                raise ValueError("CSV has missing or extra values")
            speed = float(row["RPM"])
            if not math.isfinite(speed) or speed < 0:
                raise ValueError("Invalid rotational speed")
            rpm.append(speed)
            for name in mode_names:
                frequency = float(row[name])
                if not math.isfinite(frequency) or frequency < 0:
                    raise ValueError("Invalid modal frequency")
                modes[name].append(frequency)

    if len(rpm) < 2:
        raise ValueError("At least two RPM values are required")

    if any(
        rpm[i] >= rpm[i + 1]
        for i in range(len(rpm) - 1)
    ):
        raise ValueError("RPM values must be strictly increasing")
    return rpm, modes

# --------------------------------------------------
# Convert user input into engine orders
# --------------------------------------------------

def parse_engine_orders(text):
    orders = []
    for item in text.split(","):
        item = item.strip()
        if not item.isascii() or not item.isdecimal():
            raise ValueError("Engine orders must be positive integers")
        eo = int(item)
        if eo == 0:
            raise ValueError("Engine orders must be greater than zero")
        if eo not in orders:
            orders.append(eo)
    return orders


# --------------------------------------------------
# Detect potential resonance crossings
# --------------------------------------------------

def find_resonances(rpm, modes, engine_orders):
    resonances = []
    for mode_name, frequencies in modes.items():
        for eo in engine_orders:
            differences = []
            for speed, frequency in zip(rpm, frequencies):
                eo_frequency = calculate_eo_frequency(speed, eo)
                differences.append(frequency - eo_frequency)
            for i in range(len(rpm) - 1):
                r1 = rpm[i]
                r2 = rpm[i + 1]
                d1 = differences[i]
                d2 = differences[i + 1]
                # Exact crossing at the sampled RPM
                if math.isclose(d1, 0, abs_tol=1e-8):
                    critical_rpm = r1
                # Crossing between neighboring RPM samples
                elif d1 * d2 < 0:
                    critical_rpm = (
                        r1 - d1 * (r2 - r1) / (d2 - d1)
                    )
                else:
                    continue
                critical_frequency = calculate_eo_frequency(
                    critical_rpm, eo
                )
                resonances.append({
                    "Mode": mode_name,
                    "EO": eo,
                    "Critical_RPM": critical_rpm,
                    "Frequency_Hz": critical_frequency
                })

            # Check for a crossing at the last RPM
            if math.isclose(differences[-1], 0, abs_tol=1e-8):
                resonances.append({
                    "Mode": mode_name,
                    "EO": eo,
                    "Critical_RPM": rpm[-1],
                    "Frequency_Hz": calculate_eo_frequency(
                        rpm[-1], eo
                    )
                })
    return resonances

# --------------------------------------------------
# Generate the Campbell diagram
# --------------------------------------------------

def plot_campbell(rpm, modes, engine_orders, output, resonances=None):
    fig, ax = plt.subplots(figsize=(11, 7))
    # Plot natural-frequency branches
    for name, frequencies in modes.items():
        ax.plot(
            rpm,
            frequencies,
            marker="o",
            linewidth=2,
            label=name
        )

    # Plot engine-order lines
    for eo in engine_orders:
        excitation = [
            calculate_eo_frequency(speed, eo)
            for speed in rpm
        ]
        ax.plot(
            rpm,
            excitation,
            linestyle="--",
            linewidth=1.5,
            label=f"EO {eo}"
        )

    # Mark potential resonance crossings
    if resonances:
        for i, resonance in enumerate(resonances):
            critical_rpm = resonance["Critical_RPM"]
            critical_frequency = resonance["Frequency_Hz"]
            ax.scatter(
                critical_rpm,
                critical_frequency,
                color="red",
                marker="x",
                s=85,
                linewidths=2,
                zorder=5,
                label="Potential resonance" if i == 0 else None
            )
            ax.annotate(
                f"{critical_rpm:.0f} RPM",
                (critical_rpm, critical_frequency),
                xytext=(6, 8),
                textcoords="offset points",
                fontsize=8
            )

    # Figure formatting
    ax.set_title("Campbell Diagram with Resonance Detection")
    ax.set_xlabel("Rotational Speed (RPM)")
    ax.set_ylabel("Frequency (Hz)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()

    # Create output directory
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Save the diagram
    fig.savefig(output_path, dpi=300)
    plt.close(fig)

# --------------------------------------------------
# Export resonance results as CSV
# --------------------------------------------------

def save_resonances(resonances, filename):
    output_path = Path(filename)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "Mode",
        "EO",
        "Critical_RPM",
        "Frequency_Hz"
    ]
    with open(output_path, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for resonance in resonances:
            writer.writerow({
                "Mode": resonance["Mode"],
                "EO": resonance["EO"],
                "Critical_RPM": round(
                    resonance["Critical_RPM"], 2
                ),
                "Frequency_Hz": round(
                    resonance["Frequency_Hz"], 2
                )
            })


if __name__ == "__main__":
    main()
