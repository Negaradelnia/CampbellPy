import csv
import pytest

from project import (
    calculate_eo_frequency,
    read_modal_data,
    parse_engine_orders,
    find_resonances,
    plot_campbell,
    save_resonances
)

# Test engine-order calculations

def test_calculate_eo_frequency():
    assert calculate_eo_frequency(3000, 4) == 200
    assert calculate_eo_frequency(6000, 2) == 200
    assert calculate_eo_frequency(1200, 1) == 20
    assert calculate_eo_frequency(0, 3) == 0

def test_invalid_rpm():
    with pytest.raises(ValueError):
        calculate_eo_frequency(-1000, 2)

    with pytest.raises(ValueError):
        calculate_eo_frequency(float("nan"), 2)

def test_invalid_engine_order():
    for eo in [0, -2, 1.5]:
        with pytest.raises(ValueError):
            calculate_eo_frequency(3000, eo)

# Test CSV reading

def test_read_modal_data(tmp_path):
    file = tmp_path / "sample.csv"

    file.write_text(
        "RPM,Mode_1,Mode_2\n"
        "0,100,200\n"
        "1000,110,220\n"
        "2000,120,240\n"
    )
    rpm, modes = read_modal_data(file)

    assert rpm == [0, 1000, 2000]
    assert modes["Mode_1"] == [100, 110, 120]
    assert modes["Mode_2"] == [200, 220, 240]

def test_invalid_csv(tmp_path):
    file = tmp_path / "invalid.csv"
    file.write_text(
        "Speed,Mode_1\n"
        "0,100\n"
        "1000,110\n"
    )
    with pytest.raises(ValueError):
        read_modal_data(file)

def test_unsorted_rpm(tmp_path):
    file = tmp_path / "unsorted.csv"
    file.write_text(
        "RPM,Mode_1\n"
        "2000,120\n"
        "1000,110\n"
    )
    with pytest.raises(ValueError):
        read_modal_data(file)

def test_missing_values(tmp_path):
    file = tmp_path / "missing.csv"
    file.write_text(
        "RPM,Mode_1,Mode_2\n"
        "0,100,200\n"
        "1000,110\n"
    )
    with pytest.raises(ValueError):
        read_modal_data(file)

def test_duplicate_columns(tmp_path):
    file = tmp_path / "duplicate.csv"
    file.write_text(
        "RPM,Mode_1,Mode_1\n"
        "0,100,200\n"
        "1000,110,210\n"
    )
    with pytest.raises(ValueError):
        read_modal_data(file)

def test_invalid_numbers(tmp_path):
    file = tmp_path / "invalid.csv"
    file.write_text(
        "RPM,Mode_1\n"
        "0,100\n"
        "1000,nan\n"
    )
    with pytest.raises(ValueError):
        read_modal_data(file)

# Test engine-order parsing

def test_parse_engine_orders():
    assert parse_engine_orders("2,4,6") == [2, 4, 6]
    assert parse_engine_orders("1, 3, 5") == [1, 3, 5]
    assert parse_engine_orders("2,2,4") == [2, 4]

def test_invalid_parsing():
    for text in ["", "abc", "2,,4", "-2", "2.5", "0"]:
        with pytest.raises(ValueError):
            parse_engine_orders(text)

# Test resonance detection

def test_find_resonances():
    rpm = [0, 3000, 6000]
    modes = {"Mode_1": [200, 200, 200]}
    resonances = find_resonances(rpm, modes, [4])
    assert len(resonances) == 1
    assert resonances[0]["Mode"] == "Mode_1"
    assert resonances[0]["EO"] == 4
    assert resonances[0]["Critical_RPM"] == 3000

def test_interpolated_resonance():
    rpm = [1000, 2000]
    modes = {"Mode_1": [100, 100]}
    resonances = find_resonances(rpm, modes, [4])
    assert len(resonances) == 1
    assert resonances[0]["Critical_RPM"] == pytest.approx(1500)

def test_no_resonance():
    rpm = [0, 1000, 2000]
    modes = {"Mode_1": [500, 500, 500]}
    assert find_resonances(rpm, modes, [2]) == []

def test_resonance_at_final_speed():
    rpm = [1000, 2000, 3000]
    modes = {"Mode_1": [200, 200, 200]}
    resonances = find_resonances(rpm, modes, [4])
    assert len(resonances) == 1
    assert resonances[0]["Critical_RPM"] == 3000

def test_no_duplicate_resonance():
    rpm = [1000, 2000, 3000]
    modes = {"Mode_1": [200, 200, 200]}
    resonances = find_resonances(rpm, modes, [6])
    assert len(resonances) == 1
    assert resonances[0]["Critical_RPM"] == 2000

# Test plotting

def test_plot_campbell(tmp_path):
    rpm = [0, 1000, 2000]
    modes = {
        "Mode_1": [100, 110, 125],
        "Mode_2": [200, 215, 240]
    }
    output = tmp_path / "campbell.png"
    plot_campbell(rpm, modes, [2, 4], output)
    assert output.exists()
    assert output.stat().st_size > 0

def test_plot_with_resonances(tmp_path):
    rpm = [0, 3000, 6000]
    modes = {"Mode_1": [200, 200, 200]}
    resonances = find_resonances(rpm, modes, [4])
    output = tmp_path / "campbell.png"
    plot_campbell(rpm, modes, [4], output, resonances)
    assert output.exists()
    assert output.stat().st_size > 0

# Test CSV export

def test_save_resonances(tmp_path):
    resonances = [{
        "Mode": "Mode_1",
        "EO": 4,
        "Critical_RPM": 4090.909,
        "Frequency_Hz": 272.727
    }]
    output = tmp_path / "summary.csv"
    save_resonances(resonances, output)
    with open(output, newline="") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 1
    assert rows[0]["Mode"] == "Mode_1"
    assert rows[0]["EO"] == "4"
    assert float(rows[0]["Critical_RPM"]) == 4090.91
    assert float(rows[0]["Frequency_Hz"]) == 272.73

def test_save_empty_resonances(tmp_path):
    output = tmp_path / "empty.csv"
    save_resonances([], output)
    with open(output, newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)
        headers = reader.fieldnames
    assert rows == []
    assert headers == [
        "Mode", "EO", "Critical_RPM", "Frequency_Hz"
    ]
