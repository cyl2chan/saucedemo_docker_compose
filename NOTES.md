
| Input | Expected status | Why | Actual
|---|---|---|
| Wrong type: number of price in quotes "6.00" | 400 Bad Request or 422 Unprocessable Content | Wrong type is a problem, which cause server to reject it / Unable to process the value | 201 Created
| in_stock == Yes | 400 Bad Request or 422 Unprocessable Content | Wrong type is a problem, which cause server to reject it / Unable to process the value | 201 Created
| number as name | 400 Bad Request or 422 Unprocessable Content | Wrong type is a problem, which cause server to reject it / Unable to process the value | 201 Created

| Empty and missing: empty name | 400 Bad Request | Name is required for a product to be created |
| null for name | 400 Bad Request | Name is required for a product to be created |
| empty body {} | 400 Bad Request | Information of name, price, and in_stock are required for a product to be created |

| Too long a name: 100 | 201 | Since number of characters is within limit, product will be successfully created |
| Too long a name: 101 | 400 Bad Request or 422 Unprocessable Content | Since input of name has exceeded limit, it's a problem or unable to process the value | 500 Server side error, which is a better code

| Price make no sense: negative, very large, zero, empty, null, letter, sympbols | 400 Bad Request or 422 Unprocessable Content| Since it makes on sense, it's a problem or unable to process the value | 400. Except price $9999.99

| Extra field API doesn't know about eg. country made from | 404 Not Found | Extra field doesn't exist in API |
| Duplicate entry: product with same name in one of items in database | 409 COnflict | Same item has already exist |


Homework API phase 3
Step 10: Report the bugs and mark them in your suite

Title: one line describing the problem
Steps: the exact request, including method, URL, headers and body
Expected: what should happen
Actual: what happened, including status and body
Severity: high, medium or low, and why

Title: For wrong type of data, expected to give 400 or 422, but result in 201, which means product is created.
Steps: POST request, /api/products, headers: Content-Type: application/json, body: payload
Expected: 400 or 422
Actual: 201
Severity: low to medium

## BUG-1: POST /api/products accepts price as a string

**Steps to reproduce:**
- POST /api/products
- {"name": "Test Earbuds One", "price": "9.99", "in_stock": True}
- comment out below in server.py:
    try:
         validate(instance=data, schema=CREATE_PRODUCT_SCHEMA)
    except ValidationError as error:
         return jsonify({"error": error.message}), 400
**Expected:** 400 (or 422) with an error message identifying value of "price" is invalid
**Actual:** 
- 201 Created. 
- Body: `{"id":10,"in_stock":true,"name":"Test Earbuds One","price":"9.99"}`. 
- Headers: `{'server': 'Werkzeug/3.1.9 Python/3.11.18', 'date': 'Fri, 04 Dec 2026 16:52:48 GMT', 'content-type': 'application/json', 'content-length': '67', 'connection': 'close'}`. 
- The product is stored with price `"9.99"` as a string.
**Severity:** 
- Medium. 
- Invalid data is persisted, which can break sorting, totals or other numeric logic downstream.
No crash or security impact, so not high.
**Test:** `test_create_product_bad_input` (xfail, BUG-1)




