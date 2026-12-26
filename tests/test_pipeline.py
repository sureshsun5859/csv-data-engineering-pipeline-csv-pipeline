import csv
import tempfile
import unittest
from pathlib import Path

from pipeline import run_pipeline


class PipelineTest(unittest.TestCase):
    def test_writes_processed_and_rejected_rows(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            input_path = temp / "input.csv"
            output_path = temp / "processed.csv"
            rejected_path = temp / "rejected.csv"

            input_path.write_text(
                "order_id,customer_name,region,amount,status\n"
                "ord-1, alice smith , north ,125.5, completed\n"
                "ord-2,bob jones,south,bad,pending\n",
                encoding="utf-8",
            )

            processed, rejected = run_pipeline(input_path, output_path, rejected_path)

            self.assertEqual((processed, rejected), (1, 1))
            with output_path.open(newline="", encoding="utf-8") as file:
                rows = list(csv.DictReader(file))
            self.assertEqual(rows[0]["order_id"], "ORD-1")
            self.assertEqual(rows[0]["customer_name"], "Alice Smith")
            self.assertEqual(rows[0]["amount_category"], "high")


if __name__ == "__main__":
    unittest.main()
