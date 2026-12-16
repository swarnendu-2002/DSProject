import io
import unittest

from app import app


TEST_CSV = (
    "customer_id,age,gender,region,product_id,product_name,product_category,"
    "browsing_minutes,pages_viewed,rating,purchase_count,purchase_amount,purchase,purchase_date\n"
    "C1001,24,Female,North,P101,Everyday Backpack,Bags,18,7,4.6,3,68,1,2025-01-08\n"
    "C1001,24,Female,North,P202,Wireless Earbuds,Electronics,9,4,4.1,3,0,0,2025-01-08\n"
    "C1002,42,Male,West,P305,Trail Running Shoes,Footwear,27,11,4.8,19,124,1,2025-02-14\n"
    "C1002,42,Male,West,P410,Insulated Bottle,Home,12,5,4.3,19,32,1,2025-02-14\n"
    "C1003,31,Female,East,P512,Soft Knit Sweater,Clothing,14,6,3.9,8,0,0,2025-03-21\n"
    "C1003,31,Female,East,P101,Everyday Backpack,Bags,21,9,4.5,8,72,1,2025-03-21\n"
    "C1008,45,Female,South,P512,Soft Knit Sweater,Clothing,24,10,4.6,22,74,1,2025-04-25\n"
    "C1008,45,Female,South,P704,Canvas Tote,Bags,19,8,4.4,22,36,1,2025-05-25\n"
).encode("utf-8")


class DashboardApiTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_upload_required_returns_error_when_missing_file(self):
        response = self.client.post("/api/analysis", data={}, content_type="multipart/form-data")

        self.assertEqual(response.status_code, 400)
        self.assertIn("Choose a CSV file", response.get_json()["error"])

    def test_uploaded_csv_returns_predictions_segments_and_selected_customer(self):
        response = self.client.post(
            "/api/analysis",
            data={
                "file": (io.BytesIO(TEST_CSV), "customers.csv"),
                "customer_id": "C1008",
            },
            content_type="multipart/form-data",
        )

        self.assertEqual(response.status_code, 200)
        result = response.get_json()
        self.assertEqual(result["overview"]["customer_count"], 4)
        self.assertEqual(result["selected_customer"]["customer_id"], "C1008")
        self.assertIn("predicted_spending", result["selected_customer"])
        self.assertIn(
            result["selected_customer"]["segment"],
            {"Premium", "Regular", "Occasional"},
        )
        self.assertGreaterEqual(
            len(result["selected_customer"]["recommendations"]), 1
        )
        self.assertEqual(len(result["sales_trend"]), 5)

    def test_unknown_customer_returns_clear_error(self):
        response = self.client.post(
            "/api/analysis",
            data={
                "file": (io.BytesIO(TEST_CSV), "customers.csv"),
                "customer_id": "unknown",
            },
            content_type="multipart/form-data",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("was not found", response.get_json()["error"])

    def test_upload_reports_missing_required_columns(self):
        response = self.client.post(
            "/api/analysis",
            data={"file": (io.BytesIO(b"customer_id,age\nC1,25\n"), "small.csv")},
            content_type="multipart/form-data",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("CSV columns do not match", response.get_json()["error"])
        self.assertIn("Found: customer_id, age", response.get_json()["error"])

    def test_upload_accepts_human_readable_headers_and_semicolon_delimiter(self):
        sample = TEST_CSV.decode("utf-8")
        lines = sample.splitlines()
        headers = [
            "Customer ID" if column == "customer_id" else column.replace("_", " ").title()
            for column in lines[0].split(",")
        ]
        csv_data = ";".join(headers) + "\n" + "\n".join(
            line.replace(",", ";") for line in lines[1:]
        )
        response = self.client.post(
            "/api/analysis",
            data={"file": (io.BytesIO(csv_data.encode()), "data.csv")},
            content_type="multipart/form-data",
        )

        self.assertEqual(response.status_code, 200, response.get_json())
        self.assertEqual(response.get_json()["overview"]["customer_count"], 4)

    def test_upload_cleans_missing_values_and_duplicate_rows(self):
        csv_data = (
            "customer_id,age,gender,region,product_id,product_name,product_category,"
            "browsing_minutes,pages_viewed,rating,purchase_count,purchase_amount,purchase\n"
            "C1,25,Female,North,P1,Pack,Bags,10,5,,1,30,1\n"
            "C1,25,Female,North,P1,Pack,Bags,10,5,,1,30,1\n"
            "C1,25,Female,North,P2,Cup,Home,8,3,4,1,0,0\n"
            "C2,40,Male,South,P2,Cup,Home,15,7,3,4,0,0\n"
            "C2,40,Male,South,P3,Shoes,Footwear,20,9,5,4,80,1\n"
        )
        response = self.client.post(
            "/api/analysis",
            data={"file": (io.BytesIO(csv_data.encode()), "cleanup.csv")},
            content_type="multipart/form-data",
        )

        self.assertEqual(response.status_code, 200)
        overview = response.get_json()["overview"]
        self.assertEqual(overview["duplicate_rows_removed"], 1)
        self.assertEqual(overview["missing_values_cleaned"], 1)
        self.assertEqual(overview["interaction_count"], 4)

    def test_dashboard_renders_frontend(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Customer outlook", response.data)
        self.assertIn(b'href="/static/styles.css"', response.data)
        self.assertIn(b'src="/static/app.js"', response.data)

    def test_live_server_origin_can_call_api(self):
        response = self.client.post(
            "/api/analysis",
            data={"file": (io.BytesIO(TEST_CSV), "customers.csv")},
            content_type="multipart/form-data",
            headers={"Origin": "http://127.0.0.1:5500"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.headers["Access-Control-Allow-Origin"],
            "http://127.0.0.1:5500",
        )

    def test_unrelated_origin_is_not_allowed(self):
        response = self.client.post(
            "/api/analysis",
            data={"file": (io.BytesIO(TEST_CSV), "customers.csv")},
            content_type="multipart/form-data",
            headers={"Origin": "https://example.com"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Access-Control-Allow-Origin", response.headers)


if __name__ == "__main__":
    unittest.main()
