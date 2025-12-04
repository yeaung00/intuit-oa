import unittest

from sales_analysis import (
    get_taxed_electronic_price,
    get_total_revenue,
    get_most_expensive_transaction,
    get_category_revenue,
    get_average_price_under_100,
    convert_price,
)


class TestSalesStreamProcessing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Small deterministic dataset for unit tests
        cls.rows_str = [
            {"TransactionID": "T0001", "Category": "Electronics", "Price": "49.99"},
            {"TransactionID": "T0002", "Category": "Apparel", "Price": "19.99"},
            {"TransactionID": "T0003", "Category": "Books", "Price": "9.99"},
            {"TransactionID": "T0004", "Category": "Electronics", "Price": "499.99"},
            {"TransactionID": "T0005", "Category": "Books", "Price": "120.00"},
            {"TransactionID": "T0006", "Category": "Electronics", "Price": "89.50"},
        ]

        # Apply shared price conversion on setup
        cls.rows = list(map(convert_price, cls.rows_str))

    def test_convert_price(self):
        row = {"TransactionID": "T9999", "Category": "Books", "Price": "10.50"}
        converted = convert_price(row)

        self.assertIsInstance(converted["Price"], float)
        self.assertEqual(converted["Price"], 10.50)
        self.assertEqual(converted["TransactionID"], "T9999")
        self.assertEqual(converted["Category"], "Books")

    def test_get_taxed_electronic_price(self):
        result = list(get_taxed_electronic_price(iter(self.rows)))

        expected = [
            ("T0001", 53.49),   # 49.99 * 1.07
            ("T0004", 534.99),  # 499.99 * 1.07
            ("T0006", 95.77),   # 89.50 * 1.07
        ]

        self.assertEqual(result, expected)

    def test_get_total_revenue(self):
        total = get_total_revenue(iter(self.rows))
        self.assertAlmostEqual(total, 789.46, places=2)

    def test_get_most_expensive_transaction(self):
        max_tx_id, max_price = get_most_expensive_transaction(iter(self.rows))

        self.assertEqual(max_tx_id, "T0004")
        self.assertAlmostEqual(max_price, 499.99, places=2)

    def test_get_category_revenue(self):
        per_category = dict(get_category_revenue(iter(self.rows)))

        self.assertAlmostEqual(per_category["Electronics"], 639.48, places=2)
        self.assertAlmostEqual(per_category["Apparel"], 19.99, places=2)
        self.assertAlmostEqual(per_category["Books"], 129.99, places=2)

    def test_get_average_price_under_100(self):
        avg = get_average_price_under_100(iter(self.rows))
        self.assertAlmostEqual(avg, 42.3675, places=4)


if __name__ == "__main__":
    unittest.main()
