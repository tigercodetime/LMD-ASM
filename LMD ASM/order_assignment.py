"""
ASM LDM — MongoDB eShop / OrderCollection

Cài đặt: pip install -r requirements.txt
MongoDB mặc định: mongodb://localhost:27017/
"""

from pymongo import MongoClient

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "eShop"
COLLECTION_NAME = "OrderCollection"


def get_collection():
    client = MongoClient(MONGO_URI)
    return client[DB_NAME][COLLECTION_NAME]


def print_table(rows, headers):
    if not rows:
        print("(Không có dữ liệu)")
        return
    widths = [max(len(str(h)), *(len(str(r[i])) for r in rows)) for i, h in enumerate(headers)]
    sep = "-+-".join("-" * w for w in widths)
    head = " | ".join(str(h).ljust(widths[i]) for i, h in enumerate(headers))
    print(head)
    print(sep)
    for r in rows:
        print(" | ".join(str(r[i]).ljust(widths[i]) for i in range(len(headers))))


def insert_sample_orders(coll):
    orders = [
        {
            "orderid": 1,
            "products": [
                {
                    "product_id": "quanau",
                    "product_name": "quan au",
                    "size": "XL",
                    "price": 10,
                    "quantity": 1,
                },
                {
                    "product_id": "somi",
                    "product_name": "ao so mi",
                    "size": "XL",
                    "price": 10.5,
                    "quantity": 2,
                },
            ],
            "total_amount": 31,
            "delivery_address": "Hanoi",
        },
        {
            "orderid": 2,
            "products": [
                {
                    "product_id": "somi",
                    "product_name": "ao so mi",
                    "size": "M",
                    "price": 9,
                    "quantity": 3,
                },
            ],
            "total_amount": 27,
            "delivery_address": "Ho Chi Minh City",
        },
        {
            "orderid": 3,
            "products": [
                {
                    "product_id": "quanau",
                    "product_name": "quan au",
                    "size": "L",
                    "price": 12,
                    "quantity": 1,
                },
            ],
            "total_amount": 12,
            "delivery_address": "Da Nang",
        },
    ]
    coll.insert_many(orders)
    print(f"Đã chèn {len(orders)} đơn hàng.")


def update_delivery_address(coll, orderid: int, new_address: str):
    result = coll.update_one(
        {"orderid": orderid},
        {"$set": {"delivery_address": new_address}},
    )
    print(
        f"Cập nhật delivery_address cho orderid={orderid}: "
        f"matched={result.matched_count}, modified={result.modified_count}"
    )


def delete_order(coll, orderid: int):
    result = coll.delete_one({"orderid": orderid})
    print(f"Xóa orderid={orderid}: deleted_count={result.deleted_count}")


def display_all_products_table(coll):
    rows = []
    no = 1
    for doc in coll.find().sort("orderid", 1):
        for p in doc.get("products", []):
            price = float(p.get("price", 0))
            qty = int(p.get("quantity", 0))
            rows.append([no, p.get("product_name", ""), price, qty, round(price * qty, 2)])
            no += 1

    headers = ["No", "Product name", "Price", "Quantity", "Total"]
    print_table(rows, headers)


def sum_total_amount(coll):
    pipeline = [{"$group": {"_id": None, "sum": {"$sum": "$total_amount"}}}]
    agg = list(coll.aggregate(pipeline))
    total = agg[0]["sum"] if agg else 0
    print(f"Tổng total_amount của tất cả đơn: {total}")
    return total


def count_somi_products(coll):
    """
    Đếm tổng quantity của các dòng sản phẩm có product_id == 'somi'.
    Nếu giáo viên yêu cầu đếm số dòng (không nhân quantity), đổi pipeline
    thành $group + $sum: 1 thay vì $sum: $products.quantity.
    """
    pipeline = [
        {"$unwind": "$products"},
        {"$match": {"products.product_id": "somi"}},
        {"$group": {"_id": None, "total": {"$sum": "$products.quantity"}}},
    ]
    agg = list(coll.aggregate(pipeline))
    count = int(agg[0]["total"]) if agg else 0
    print(f"Tổng số lượng (quantity) sản phẩm có product_id = 'somi': {count}")
    return count


def main():
    coll = get_collection()
    print(
        "1. Kết nối MongoDB:",
        MONGO_URI,
        f"→ database={DB_NAME}, collection={COLLECTION_NAME}",
    )

    # Bỏ comment dòng sau nếu muốn chạy lại từ đầu (xóa hết đơn trong collection)
    # coll.delete_many({})

    print("\n2. Chèn nhiều đơn hàng...")
    insert_sample_orders(coll)

    print("\n3. Sửa delivery_address theo orderid=1 → 'Ha Noi, Viet Nam'")
    update_delivery_address(coll, 1, "Ha Noi, Viet Nam")

    print("\n4. Xóa một đơn (orderid=3)")
    delete_order(coll, 3)

    print("\n5. Đọc tất cả đơn — hiển thị sản phẩm dạng bảng:")
    display_all_products_table(coll)

    print("\n6. Tính tổng total_amount:")
    sum_total_amount(coll)

    print("\n7. Đếm sản phẩm có product_id = 'somi':")
    count_somi_products(coll)


if __name__ == "__main__":
    main()
