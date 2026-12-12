"""Offline regression tests for the point-in-time query compiler."""
import re
import ast
import unittest
from pathlib import Path
import customer_queries
import inventory_queries
import marketing_queries
import operations_queries
import quality_queries
import returns_queries
import sales_queries
import source_reconciliation
from frozen_models import freeze_sql, MODEL_FINGERPRINT

class FrozenModelTests(unittest.TestCase):
    def test_all_department_queries_use_only_frozen_sources(self):
        modules=(customer_queries,inventory_queries,marketing_queries,operations_queries,quality_queries,returns_queries,sales_queries)
        tree=ast.parse((Path(__file__).parent/'export_dashboard_data.py').read_text(encoding='utf-8'))
        base=next(ast.literal_eval(node.value) for node in tree.body if isinstance(node,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='queries' for x in node.targets))
        for group in [base,*[module.QUERIES for module in modules]]:
            for name,sql in group.items():
                with self.subTest(query=name):
                    compiled=freeze_sql(sql)
                    self.assertNotIn('productpulse_clean.',compiled)
                    self.assertNotRegex(compiled,r'(?i)current_timestamp\s*\(')
                    self.assertNotIn('{{',compiled)
                    self.assertIn('@asof',compiled)
                    references=re.findall(r'`bigquery-public-data\.thelook_ecommerce\.[\w]+`',compiled)
                    self.assertTrue(references)
                    self.assertEqual(len(references),len(re.findall(r'(?i)for\s+system_time\s+as\s+of\s+@asof',compiled)))

    def test_independent_source_queries_freeze_every_table_reference(self):
        for name,sql in source_reconciliation.QUERIES.items():
            with self.subTest(query=name):
                tables=re.findall(r'`bigquery-public-data\.thelook_ecommerce\.[\w]+`',sql)
                cutoffs=re.findall(r'(?i)for\s+system_time\s+as\s+of\s+@asof',sql)
                self.assertTrue(tables)
                self.assertEqual(len(tables),len(cutoffs))

    def test_unknown_model_is_rejected(self):
        with self.assertRaises(ValueError):
            freeze_sql('select * from `productpulse-model.productpulse_clean.no_such_model`')

    def test_live_source_and_clock_are_rejected(self):
        with self.assertRaises(ValueError):
            freeze_sql('select * from `productpulse-model.productpulse_clean.stg_orders` join `other.project.live_table` on true')
        with self.assertRaises(ValueError):
            freeze_sql('select current_date() from `productpulse-model.productpulse_clean.stg_orders`')

    def test_model_fingerprint_exists(self):
        self.assertRegex(MODEL_FINGERPRINT,r'^[0-9a-f]{64}$')

if __name__=='__main__':
    unittest.main()
