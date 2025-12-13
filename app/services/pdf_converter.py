import csv
import traceback
import logging

import numpy as np
import pandas as pd
import tabula
from typing import Tuple
from ..models.enums import BankEnum, MergeStrategyEnum

logger = logging.getLogger(__name__)
# If no handlers are configured, add a default StreamHandler so logs appear in prod stdout/stderr
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    logger.addHandler(handler)
logger.setLevel(logging.DEBUG)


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
                if KEYWORD_FROM_TRANSACTIONAL_ROW_STARTS.get(self.bank_name):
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
            pd.notna(cell) and KEYWORD_FROM_TRANSACTIONAL_ROW_STARTS.get(self.bank_name) and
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
            logger.debug("Skipping empty/non-transactional row: %s", list(new_row))
            return

        if self.has_summary_keywords(new_row):
            logger.debug("Found summary keywords in row, ending parsing. row=%s", list(new_row))
            if self.current_row:
                self.csv_rows.append(self.current_row)
            raise StopIteration

        is_new_row = (new_row[0] and pd.notna(new_row[0])) if strategy == "ahead" \
            else (not self.current_row or self.current_row[0])

        if is_new_row:
            if self.current_row and any(self.current_row):
                logger.debug("Appending current_row to csv_rows. current_row_len=%s", len(self.current_row))
                self.csv_rows.append(self.current_row)
            self.current_row = [str(cell) if pd.notna(cell) else '' for cell in new_row]
            logger.debug("Started new current_row (len=%s). current_row=%s", len(self.current_row), self.current_row)
        else:
            self.add_with_current_row(new_row)

    def get_empty_rows(self):
        return [''] * len(self.headers)

    def convert_pdf_to_csv(self, pdf_path: str, password: str, output_csv_path: str) -> Tuple[bool, str]:
        """
        Convert PDF to CSV
        Returns: (success: bool, message: str)
        """
        logger.info("Starting convert_pdf_to_csv. pdf_path=%s, bank_name=%s", pdf_path, self.bank_name)
        try:
            # Read PDF using tabula
            kwargs = dict(pages='all',
                multiple_tables=True,
                pandas_options={'header': None, 'dtype': str}
            )
            if password:
                kwargs['password'] = password
            stream_tables = tabula.read_pdf(
                pdf_path,
                stream=True,
                lattice=False,
                **kwargs
            )

            lattice_tables = tabula.read_pdf(
                pdf_path,
                stream=False,
                lattice=True,
                **kwargs
            )

            logger.debug("tabula returned stream_tables=%s tables, lattice_tables=%s tables",
                         len(stream_tables) if stream_tables is not None else 0,
                         len(lattice_tables) if lattice_tables is not None else 0)

            modified_tables = []
            lattice_tables_gen = self.get_next_lattice_table(lattice_tables)

            for i, table in enumerate(stream_tables):
                try:
                    logger.debug("Processing stream table index=%s, shape=%s", i, getattr(table, 'shape', None))
                except Exception:
                    logger.debug("Processing stream table index=%s (could not get shape)", i)
                headers = self.get_header_columns(table)
                if i == 0:
                    self.headers = headers

                table = self.remove_first_row_if_header(table, self.headers)
                logger.debug("Table %s headers after remove_first_row_if_header: %s", i, headers)

                try:
                    lattice_table = next(lattice_tables_gen)
                    logger.debug("Got corresponding lattice_table for stream table %s, shape=%s", i, getattr(lattice_table, 'shape', None))
                    if len(self.headers) != len(headers):
                        nan_column_indexes = self.get_nan_columns_from_df(lattice_table)
                        logger.debug("Nan column indexes from lattice_table: %s", nan_column_indexes)
                        for col_index in nan_column_indexes:
                            table.insert(int(col_index), self.headers[col_index], np.nan)
                except StopIteration:
                    pass

                modified_tables.append(table)

            # Process rows
            is_transaction_row_starts = False if self.bank_name in KEYWORD_FROM_TRANSACTIONAL_ROW_STARTS else True

            for table in modified_tables:
                logger.debug("Iterating modified_table shape=%s", getattr(table, 'shape', None))
                for row in table.itertuples(index=False):
                    logger.debug("Row from table: %s", list(row))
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

            logger.info("Wrote CSV rows=%s to %s", len(self.csv_rows), output_csv_path)

            return True, f"Successfully converted PDF to CSV. Total rows: {len(self.csv_rows)}"

        except Exception as e:
            tb = traceback.format_exc()
            logger.error("Error converting PDF: %s", str(e))
            logger.error("Traceback:\n%s", tb)
            # Dump some state for debugging
            try:
                logger.error("Final state: headers=%s, current_row=%s, csv_rows_count=%s", self.headers, self.current_row, len(self.csv_rows))
            except Exception:
                logger.error("Final state could not be stringified")
            return False, f"Error converting PDF: {str(e)}"
