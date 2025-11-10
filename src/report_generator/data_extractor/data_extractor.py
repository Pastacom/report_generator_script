import sys
from collections import Counter, defaultdict
from pathlib import Path
import csv


class DataExtractor:
    def _get_mean(self, nums: list[float | int], precision: int = 3) -> float:
        if len(nums) == 0:
            return 0.0

        return round(sum(nums) / len(nums), precision)

    def _get_median(self, nums: list[float | int], precision: int = 3) -> float:
        if len(nums) == 0:
            return 0.0

        return round(Counter(nums).most_common(1)[0][0], precision)

    def extract_from_csv(self, file_paths: list[Path], target: dict[str, str],
                         agg: str = 'brand', count: bool = False) -> tuple[list[list[str | float]], list[str]]:
        grouped_data = defaultdict(lambda: defaultdict(list))

        for file_path in file_paths:
            with open(file_path, newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)

                for row in reader:
                    if agg not in row:
                        print(f'[[ERROR]] aggregation field "{agg}" not found! Aborting.')
                        sys.exit(1)

                    key = row[agg]

                    for col, _ in target.items():
                        val = row[col]

                        try:
                            num = float(val)
                        except ValueError:
                            continue
                        except TypeError:
                            print(f'[[ERROR]] invalid data was provided in file "{file_path}"! Aborting.')
                            sys.exit(1)

                        grouped_data[key][col].append(num)

        data = []

        for group, columns in grouped_data.items():
            tmp = [group]

            for col, values in columns.items():
                agg_type = target[col].lower().strip()

                if agg_type == 'mean':
                    tmp.append(self._get_mean(values))
                elif agg_type == 'median':
                    tmp.append(self._get_median(values))
                else:
                    print(f'[[WARNING]] Received invalid agg_type "{agg_type}"! Skipping.')

            data.append(tmp)

            if count and len(values := list(columns.values())) != 0:
                tmp.append(len(values[0]))

        headers = [agg]

        if len(groups := list(grouped_data.keys())) != 0:
            for header in grouped_data[groups[0]].keys():
                headers.append(header)

        if count:
            headers.append('count')

        return data, headers
