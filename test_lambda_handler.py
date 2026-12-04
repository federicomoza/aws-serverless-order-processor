import json
from pathlib import Path
import unittest

from lambda_handler import handler, process_single_order


class TestServerlessOrderProcessor(unittest.TestCase):
    def test_process_single_order_calculates_iva(self) -> None:
        result = process_single_order(
            {
                "order_id": "ORD-1",
                "customer_email": "ana@ejemplo.co",
                "items": [{"sku": "A", "quantity": 2, "unit_price": 100.0}],
            }
        )
        self.assertEqual(result["subtotal"], 200.0)
        self.assertEqual(result["iva_19"], 38.0)
        self.assertEqual(result["total"], 238.0)

    def test_partial_batch_failure_isolates_bad_message(self) -> None:
        event_path = Path(__file__).parent / "sample_sqs_event.json"
        event = json.loads(event_path.read_text(encoding="utf-8"))
        response = handler(event)

        self.assertEqual(response["processedCount"], 2)
        self.assertEqual(response["batchItemFailures"], [{"itemIdentifier": "msg-002"}])

    def test_idempotency_skips_duplicate_order_id(self) -> None:
        seen = {"ORD-DUP"}
        event = {
            "Records": [
                {
                    "messageId": "msg-dup",
                    "body": json.dumps(
                        {
                            "order_id": "ORD-DUP",
                            "customer_email": "user@ejemplo.co",
                            "items": [{"sku": "X", "quantity": 1, "unit_price": 50.0}],
                        }
                    ),
                }
            ]
        }
        response = handler(event, processed_ids=seen)
        self.assertEqual(response["processedCount"], 0)
        self.assertEqual(response["batchItemFailures"], [])


if __name__ == "__main__":
    unittest.main()
