from pathlib import Path

import pytest

from src.report_generator.path_collector.path_collector import PathCollector

TEST_DATA_DIR = Path(__file__).parent / 'data'


@pytest.mark.parametrize(
    'files, directory, expected_files',
    [
        (['data_files/valid_files/products1.csv', 'data_files/valid_files/products2.csv'], None,
         ['data_files/valid_files/products1.csv', 'data_files/valid_files/products2.csv']),

        (['data_files/mixed/products1.csv', 'data_files/mixed/test-text.txt'], None,
         ['data_files/mixed/products1.csv']),

        (['data_files/mixed/products1.csv'], 'data_files/mixed',
         ['data_files/mixed/products1.csv']),

        (['data_files/mixed/products1.csv', 'data_files/mixed/products3.csv'], 'data_files/mixed',
         ['data_files/mixed/products1.csv']),

        (None, 'data_files/mixed',
         ['data_files/mixed/products1.csv', 'data_files/mixed/inner/products2.csv']),

        (None, 'data_files/invalid_files',
         ['data_files/invalid_files/products1.csv']),

        (None, 'data_files/not_a_dir', []),

        (None, None, [])
    ]
)
def test_collect_paths(files, directory, expected_files):
    if directory is not None:
        directory = f'{TEST_DATA_DIR}/{directory}'

    if files is not None:
        files = list(map(lambda path: f'{TEST_DATA_DIR}/{path}', files))

    expected_files = list(map(lambda path: Path(TEST_DATA_DIR/path), expected_files))

    collector = PathCollector()
    assert collector.collect_paths(files, directory) == expected_files
