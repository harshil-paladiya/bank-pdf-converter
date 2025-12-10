import csv
import traceback

import numpy as np
import pandas as pd
import tabula
from typing import Tuple
from ..models.enums import BankEnum, MergeStrategyEnum


KEYWORD_FROM_TRANSACTIONAL_ROW_STARTS = {
    BankEnum.AXIS.value: 'Opening Balance',
}

MERGE_STRATEGY_MAP = {
    BankEnum.AXIS.value: MergeStrategyEnum.BEHIND.value,
}


class PDFConverter:
    def __init__(self, bank_name: str):
        self.bank_name = bank_name.lower()
        self.headers = []
        self.csv_rows = []
        self.current_row = None
        self.merge_strategy = MERGE_STRATEGY_MAP.get(
            self.bank_name,
            MergeStrategyEnum.AHEAD.value
        )

    def get_header_columns(self, df):
        return df.iloc[0].tolist()

    def has_same_headers(self, df, headers):
        return self.get_header_columns(df) == headers

    def remove_first_row_if_header(self, df, headers):
        if self.has_same_headers(df, headers):
            return df.iloc[1:].reset_index(drop=True)
        return df

    def get_nan_columns_from_df(self, df):
        nan_cols = df.columns[df.isna().all()]
        return list(df.columns.get_indexer(nan_cols))

    def get_similarity_of_lists(self, list1, list2):
        matches = sum(1 for a, b in zip(list1, list2) if a == b)
        return matches / max(len(list1), len(list2))

    def get_next_lattice_table(self, tables):
        for table in tables:
            headers = self.get_header_columns(table)
            if len(self.headers) == len(headers):
                start_index = 0
                for index, row in enumerate(table.itertuples(index=False)):
                    if self.get_similarity_of_lists(self.headers, list(row)) > 0.8:
                        start_index = index + 1
                    if self.is_non_transactional_row(row):
                        start_index = index + 1
                table = table.iloc[start_index:]
                yield table

    def has_summary_keywords(self, row):
        for cell in row:
            if pd.notna(cell) and any(
                keyword.lower() in str(cell).lower()
                for keyword in ['Page Total', 'Statement Summary', 'Page summary', 'Transaction Total']
            ):
                return True
        return False

    def is_empty_or_non_transactional_row(self, row):
        return all(pd.isna(cell) for cell in row)

    def is_non_transactional_row(self, row):
        return any(
            pd.notna(cell) and
            KEYWORD_FROM_TRANSACTIONAL_ROW_STARTS.get(self.bank_name, '').lower() in str(cell).lower()
            for cell in row
        )

    def add_with_current_row(self, new_row):
        self.current_row = [
            self.current_row[index] + (cell if pd.notna(cell) else '')
            for index, cell in enumerate(new_row)
        ]

    def merge_and_add_row(self, new_row, strategy="ahead"):
        if self.is_empty_or_non_transactional_row(new_row):
            return

        if self.has_summary_keywords(new_row):
            if self.current_row:
                self.csv_rows.append(self.current_row)
            raise StopIteration

        is_new_row = (new_row[0] and pd.notna(new_row[0])) if strategy == "ahead" \
            else (not self.current_row or self.current_row[0])

        if is_new_row:
            if self.current_row and any(self.current_row):
                self.csv_rows.append(self.current_row)
            self.current_row = [str(cell) if pd.notna(cell) else '' for cell in new_row]
        else:
            self.add_with_current_row(new_row)

    def get_empty_rows(self):
        return [''] * len(self.headers)

    def convert_pdf_to_csv(self, pdf_path: str, output_csv_path: str) -> Tuple[bool, str]:
        """
        Convert PDF to CSV
        Returns: (success: bool, message: str)
        """
        try:
            # Read PDF using tabula
            stream_tables = tabula.read_pdf(
                pdf_path,
                pages='all',
                multiple_tables=True,
                stream=True,
                lattice=False,
                pandas_options={'header': None, 'dtype': str}
            )

            lattice_tables = tabula.read_pdf(
                pdf_path,
                pages='all',
                multiple_tables=True,
                stream=False,
                lattice=True,
                pandas_options={'header': None, 'dtype': str}
            )

            modified_tables = []
            lattice_tables_gen = self.get_next_lattice_table(lattice_tables)

            for i, table in enumerate(stream_tables):
                headers = self.get_header_columns(table)
                if i == 0:
                    self.headers = headers

                table = self.remove_first_row_if_header(table, self.headers)

                try:
                    lattice_table = next(lattice_tables_gen)
                    if len(self.headers) != len(headers):
                        nan_column_indexes = self.get_nan_columns_from_df(lattice_table)
                        for col_index in nan_column_indexes:
                            table.insert(int(col_index), self.headers[col_index], np.nan)
                except StopIteration:
                    pass

                modified_tables.append(table)

            # Process rows
            is_transaction_row_starts = False if self.bank_name in KEYWORD_FROM_TRANSACTIONAL_ROW_STARTS else True

            for table in modified_tables:
                for row in table.itertuples(index=False):
                    if self.bank_name in KEYWORD_FROM_TRANSACTIONAL_ROW_STARTS and not is_transaction_row_starts:
                        is_transaction_row_starts = self.is_non_transactional_row(row)
                        continue
                    try:
                        self.merge_and_add_row(row, strategy=self.merge_strategy)
                    except StopIteration:
                        break

            # Write to CSV
            with open(output_csv_path, "w", newline="", encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(self.headers)
                writer.writerows(self.csv_rows)

            return True, f"Successfully converted PDF to CSV. Total rows: {len(self.csv_rows)}"

        except Exception as e:
            tb = traceback.format_exc()
            print("format_exc():")
            print(tb)
            return False, f"Error converting PDF: {str(e)}"

