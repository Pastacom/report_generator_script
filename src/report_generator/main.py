import sys

from argparse import ArgumentParser, Namespace
from pathlib import Path

import yaml
from tabulate import tabulate

from src.report_generator.path_collector.path_collector import PathCollector
from src.report_generator.data_extractor.data_extractor import DataExtractor


def parse_arguments() -> Namespace:
    parser = ArgumentParser()
    parser.add_argument('-f', '--files', help='paths to csv files with data', nargs='+')
    parser.add_argument('-r', '--report', help='type of report to generate', required=True)
    parser.add_argument('-d', '--dir', help='path to directory with csv files that need to be processed')
    return parser.parse_args()


def load_yaml_config(path_to_config: [str | Path]):
    root_dir = Path(__file__).resolve().parent.parent.parent

    with open(Path(root_dir / path_to_config), "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    args = parse_arguments()

    conf = load_yaml_config('src/report_generator/config/report_config.yaml')

    if args.report not in conf['reports']:
        print(f'[[ERROR]] report type with name "{args.report}" not found! Aborting.')
        sys.exit(1)

    collector = PathCollector()
    files_to_process = collector.collect_paths(args.files, args.dir)

    report = conf['reports'][args.report]

    extractor = DataExtractor()
    data = extractor.extract_from_csv(files_to_process, target=report['target'],
                                      agg=report['agg'], count=report.get('count', False))

    print(tabulate(data[0], data[1], tablefmt="pretty"))


if __name__ == '__main__':
    main()
