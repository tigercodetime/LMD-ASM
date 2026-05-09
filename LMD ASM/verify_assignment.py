"""
Kiểm tra logic bài làm bằng mongomock (không cần MongoDB thật).
Chạy: python3 -m pip install mongomock && python3 verify_assignment.py
"""

from unittest.mock import patch

import mongomock

import order_assignment as oa


def main():
    with patch.object(oa, "MongoClient", side_effect=lambda *a, **k: mongomock.MongoClient()):
        coll = oa.get_collection()

        coll.delete_many({})

        oa.insert_sample_orders(coll)
        oa.update_delivery_address(coll, 1, "Ha Noi, Viet Nam")
        oa.delete_order(coll, 3)

        doc1 = coll.find_one({"orderid": 1})
        assert doc1["delivery_address"] == "Ha Noi, Viet Nam", doc1
        assert coll.count_documents({}) == 2

        total = oa.sum_total_amount(coll)
        assert total == 31 + 27, total

        somi = oa.count_somi_products(coll)
        assert somi == 2 + 3, somi

        print("\nverify_assignment: Tất cả kiểm tra đều PASS.")


if __name__ == "__main__":
    main()
