import unittest
from pathlib import Path

import pytest

from src.report_generator.main import parse_arguments, load_yaml_config, main

TEST_DATA_DIR = Path(__file__).parent / 'data'


@pytest.mark.parametrize(
    'argv, expected_files, expected_dir',
    [
        (['main.py', '-r', 'average-rating', '-f', 'file1.csv', 'file2.csv'], ['file1.csv', 'file2.csv'], None),
        (['main.py', '-r', 'average-rating', '-d', 'data_dir'], None, 'data_dir'),
    ]
)
def test_parse_arguments(argv, expected_files, expected_dir):
    with unittest.mock.patch('sys.argv', argv):
        args = parse_arguments()
        assert args.report == 'average-rating'
        assert args.files == expected_files
        assert args.dir == expected_dir


def test_parse_arguments_empty_type():
    with unittest.mock.patch('sys.argv', ['main.py', '-d', 'data_dir']):
        with pytest.raises(SystemExit) as e:
            parse_arguments()

        assert e.value.code == 2


def test_load_yaml_config():
    path = Path(TEST_DATA_DIR / 'configs/test_config.yaml')
    parsed_yaml = load_yaml_config(path)
    assert 'reports' in parsed_yaml
    assert 'test' in parsed_yaml['reports']

    test_report = parsed_yaml['reports']['test']
    assert 'agg' in test_report and test_report['agg'] == 'brand'
    assert 'count' in test_report and test_report['count'] is True
    assert 'target' in test_report

    assert 'rating' in test_report['target'] and test_report['target']['rating'] == 'mean'
    assert 'price' in test_report['target'] and test_report['target']['price'] == 'median'


def test_main(mocker):
    mocker.patch('src.report_generator.main.load_yaml_config',
                 return_value=load_yaml_config(Path(TEST_DATA_DIR / 'configs/test_config.yaml')))

    mock_collector = mocker.Mock()
    mock_collector.collect_paths.return_value = ["fake.csv"]
    mocker.patch("src.report_generator.main.PathCollector", return_value=mock_collector)

    mock_extractor = mocker.Mock()
    mock_extractor.extract_from_csv.return_value = (
        [["BrandA", 4.5, 10]],
        ["brand", "rating", "count"]
    )
    mocker.patch("src.report_generator.main.DataExtractor", return_value=mock_extractor)

    with unittest.mock.patch('sys.argv', ['main.py', '-r', 'test',
                                          '-d', str(Path(TEST_DATA_DIR / 'data_files/valid_files'))]):
        main()

    mock_collector.collect_paths.assert_called_once()
    mock_extractor.extract_from_csv.assert_called_once()


def test_main_invalid_report_type(mocker):
    mocker.patch('src.report_generator.main.load_yaml_config',
                 return_value=load_yaml_config(Path(TEST_DATA_DIR / 'configs/test_config.yaml')))

    with unittest.mock.patch('sys.argv', ['main.py', '-r', 'invalid',
                                          '-d', str(Path(TEST_DATA_DIR / 'data_files/valid_files'))]):
        with pytest.raises(SystemExit) as e:
            main()

        assert e.value.code == 1
