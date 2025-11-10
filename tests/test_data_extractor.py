from pathlib import Path

import pytest

from src.report_generator.data_extractor.data_extractor import DataExtractor


TEST_DATA_DIR = Path(__file__).parent / 'data'


@pytest.mark.parametrize(
    'input_list, precision, expected, use_mean',
    [
        ([1, 1, 2, 3], 2, 1.75, True),
        ([1, 1, 2, 3], 1, 1.8, True),
        ([], 3, 0, True),
        ([1, 1, 2, 3], 2, 1.0, False),
        ([1.45, 1.1, 2.5, 3.9, 1.45], 1, 1.4, False),
        ([], 3, 0, False),
    ]
)
def test_get_mean_and_median(input_list, precision, expected, use_mean):
    extractor = DataExtractor()

    if use_mean:
        assert expected == extractor._get_mean(input_list, precision)
    else:
        assert expected == extractor._get_median(input_list, precision)


@pytest.mark.parametrize('count', [True, False])
@pytest.mark.parametrize(
    'files, agg, target, expected, expected_with_count, should_abort',
    [
        (['data_files/valid_files/products1.csv', 'data_files/valid_files/products2.csv'],
         'brand', {'rating': 'mean', 'price': 'median'},
         ([['apple', 4.6, 999.0], ['samsung', 4.533, 1199.0], ['xiaomi', 4.367, 199.0]],
          ['brand', 'rating', 'price']),
         ([['apple', 4.6, 999.0, 5], ['samsung', 4.533, 1199.0, 3], ['xiaomi', 4.367, 199.0, 3]],
          ['brand', 'rating', 'price', 'count']),
         False),

        (['data_files/valid_files/products1.csv', 'data_files/valid_files/products2.csv'],
         'bruh', {'rating': 'mean'},
         (),
         (),
         True),

        (['data_files/valid_files/products1.csv', 'data_files/valid_files/products2.csv'],
         'brand', {'rating': 'bruh'},
         ([['apple'], ['samsung'], ['xiaomi']], ['brand', 'rating']),
         ([['apple', 5], ['samsung', 3], ['xiaomi', 3]], ['brand', 'rating', 'count']),
         False),

        (['data_files/invalid_files/products1.csv'],
         'name', {'rating': 'mean'},
         (),
         (),
         True)
    ]
)
def test_extract_from_csv(files, agg, target, expected, expected_with_count, count, should_abort):
    files = list(map(lambda path: Path(TEST_DATA_DIR / path), files))

    extractor = DataExtractor()

    if should_abort:
        with pytest.raises(SystemExit) as e:
            extractor.extract_from_csv(files, target, agg, count)

        assert e.value.code == 1
    else:
        result = extractor.extract_from_csv(files, target, agg, count)

        if count:
            assert result == expected_with_count
        else:
            assert result == expected
