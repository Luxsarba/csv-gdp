import sys
import pytest
from reports import AverageGdpReport
from main import load_data, main


@pytest.fixture
def report_engine():
    return AverageGdpReport()


class TestIntegration:
    def test_full_execution_flow(self, tmp_path, capsys, monkeypatch):
        f = tmp_path / "data.csv"
        f.write_text("country,gdp\nRussia,1500\n", encoding="utf-8")

        test_args = ["main.py", "--files", str(f), "--report", "average-gdp"]
        monkeypatch.setattr(sys, "argv", test_args)

        main()

        captured = capsys.readouterr()
        assert "Russia" in captured.out
        assert "1500" in captured.out

    def test_invalid_report_error(self, monkeypatch, capsys):
        test_args = ["main.py", "--files", "dummy.csv", "--report", "unknown"]
        monkeypatch.setattr(sys, "argv", test_args)

        with pytest.raises(SystemExit) as exc:
            main()

        assert exc.value.code == 1
        captured = capsys.readouterr()
        assert "не поддерживается" in captured.err


class TestDataLoader:
    def test_load_valid_csv(self, tmp_path):
        f = tmp_path / "test.csv"
        f.write_text("country,gdp\nUSA,100\n", encoding="utf-8")

        data = load_data([str(f)])
        assert len(data) == 1
        assert data[0]["country"] == "USA"


class TestAverageGdpReport:
    def test_calculation_logic(self, report_engine):
        data = [
            {"country": "A", "gdp": "100"},
            {"country": "A", "gdp": "200"},
            {"country": "B", "gdp": "500"},
        ]
        headers, rows = report_engine.generate(data)

        assert rows[0] == ["B", 500.0]
        assert rows[1] == ["A", 150.0]
        assert headers == ["country", "gdp"]

    def test_sorting_descending(self, report_engine):
        data = [
            {"country": "low", "gdp": "10"},
            {"country": "high", "gdp": "1000"},
        ]
        _, rows = report_engine.generate(data)
        assert rows[0][0] == "high"

    def test_data_filtering(self, report_engine):
        data = [
            {"country": "Valid", "gdp": "100"},
            {"country": "Invalid", "gdp": "not_a_number"},
            {"wrong_key": "data"},
            {"country": "NoGDP"},
        ]
        _, rows = report_engine.generate(data)
        assert len(rows) == 1
        assert rows[0][0] == "Valid"

    def test_empty_input_handling(self, report_engine):
        headers, rows = report_engine.generate([])
        assert rows == []
