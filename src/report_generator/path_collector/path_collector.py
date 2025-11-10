import os
from pathlib import Path


class PathCollector:

    def _collect_files(self, file_paths: list[str]) -> list[Path]:
        result = []

        for file_path in file_paths:
            if not file_path.lower().endswith('.csv'):
                print(f'[[WARNING]] Not a csv file provided in --files: {file_path}. It will be discarded.')
                continue

            if (path := Path(file_path)).exists():
                result.append(path)
            else:
                print(f'[[WARNING]] Invalid path provided in --files: {file_path}. It will be discarded.')

        return result

    def _collect_files_from_dir(self, dir_path: str) -> list[Path]:
        if not (target_dir := Path(dir_path)).is_dir():
            return []

        return [file for file in target_dir.rglob('*.csv') if file.is_file()]

    def collect_paths(self, file_paths: list[str], dir_path: str) -> list[Path]:
        if file_paths is not None:
            if dir_path is not None:
                print('[[WARNING]] Ignoring --dir option because file paths were provided via --files!')
            return self._collect_files(file_paths)

        if dir_path is not None:
            return self._collect_files_from_dir(dir_path)

        return []
