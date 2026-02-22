from abc import ABC, abstractmethod
from collections import defaultdict


class BaseReport(ABC):
    @abstractmethod
    def generate(self, data: list[dict]) -> tuple[list[str], list[list]]:
        pass


class AverageGdpReport(BaseReport):
    def generate(self, data: list[dict]) -> tuple[list[str], list[list]]:
        gdp_sum = defaultdict(float)
        years_count = defaultdict(int)

        for row in data:
            country = row.get("country")
            try:
                gdp = float(row["gdp"])
                if country:
                    gdp_sum[country] += gdp
                    years_count[country] += 1
            except Exception:
                continue

        results = []
        for country, total_gdp in gdp_sum.items():
            avg_gdp = total_gdp / years_count[country]
            results.append([country, avg_gdp])

        results.sort(key=lambda x: x[1], reverse=True)

        return ["country", "gdp"], results


REPORTS = {
    "average-gdp": AverageGdpReport(),
}
