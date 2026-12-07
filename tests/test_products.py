from jsonschema import validate
from schemas import PRODUCT_SCHEMA
from products_api import create_product, delete_product, get_products, get_product, replace_product, get_product_id, update_product
import pytest

# API phase 3 Homework:
# Step 3: 1. GET /api/products returns 200 and a list.
def test_get_products_return_200_and_list(products_api):
    response = products_api.get(f"/api/products")
    products_list = response.json()
    assert response.status == 200, response.text()
    assert isinstance(products_list, list)

# API phase 3 Homework:
# Step 3: 2. Every product in the list matches a PRODUCT_SCHEMA you add to schemas.py. 
# Reuse what you learned in Phase 2: which fields are required, and what type is each one?
def test_schema(products_api):
    response = products_api.get(f"/api/products")
    products_list = response.json()
    for product in products_list:
        validate(instance=product, schema=PRODUCT_SCHEMA)

# API phase 3 Homework:
# Step 3: 3. Getting one product by id returns 200 and the same data as that product in the list.
# Take the id from the list instead of writing 1
def test_get_one_product_return_200_and_same_data_in_list(products_api):
    response_products = products_api.get(f"/api/products")
    product1_id = response_products.json()[0]["id"]
    response = products_api.get(f"/api/products/{product1_id}")
    product1 = response.json()
    assert response.status == 200

    # Assert data (ie. id, name, price, in_stock) in the product is same as that in the list. 
    list_product1_id = response_products.json()[0]["id"]
    list_product1_name = response_products.json()[0]["name"]
    list_product1_price = response_products.json()[0]["price"]
    list_product1_in_stock = response_products.json()[0]["in_stock"]

    product1_id = response.json()["id"]
    product1_name = response.json()["name"]
    product1_price = response.json()["price"]
    product1_in_stock = response.json()["in_stock"]
    
    assert list_product1_id == product1_id, f"list_product1_id = {list_product1_id}; product1_id = {product1_id}"
    assert list_product1_name == product1_name, f"list_product1_name = {list_product1_name}; product1_name = {product1_name}"
    assert list_product1_price == product1_price, f"list_product1_price = {list_product1_price}; product1_id = {product1_price}"
    assert list_product1_in_stock == product1_in_stock, f"list_product1_in_stock = {list_product1_in_stock}; product1_in_stock = {product1_in_stock}"


# API phase 3 Homework:
# Step 3: 4. A product id that doesn't exist returns 404, and the body has an error message.
def test_product_id_not_exist_return_404_error_message(products_api):
    one_product_id = 9999999999
    response_product = products_api.get(f"/api/products/{one_product_id}")
    assert response_product.status == 404
    assert "error" in response_product.text(), f"response_product.text(): {response_product.text()}"
    print(f"response_product.text(): {response_product.text()}")
    

# API phase 3 Homework:
# Step 3: 5. GET /api/products/abc. Predict the status first, then check it. 
# Look at the content-type of the response too.
def test_get_product_abc(products_api):
    abc_response = products_api.get(f"/api/products/abc")
    assert abc_response.status == 404
    assert abc_response.headers["content-type"]
    print(f"abc_response.headers['content-type']: {abc_response.headers['content-type']}")

# API phase 3 Homework:
# Step 4: Create a product, and check the receipt
# The response to a POST is the server saying it created something. 
# A receipt is when you read it back to prove the change really happened. Start from this skeleton:
def test_create_product(products_api):
    payload = {"name": "Leon Test Mug", "price": 8.50, "in_stock": False}
    response = create_product(products_api, payload)
    assert response.status == 201, response.text()
    created = response.json()

    # TODO 1: every field in payload comes back unchanged in created, and created has an "id"
    assert created["name"] == "Leon Test Mug"
    assert created["price"] == 8.50
    assert created["in_stock"] == False
    assert "id" in created

    # TODO 2 (the receipt): GET the product by its id and check it matches created
    # TODO 3: the new id appears in GET /api/products
    product_id = get_product_id(products_api, payload)
    print("product_id:", product_id, "; created['id']:", created['id'])
    assert product_id == created["id"], f"product_id: {product_id}; created['id']: {created['id']}"

    # TODO 4: clean up by deleting the product
    response_delete = products_api.delete(f"/api/products/{product_id}")
    assert response_delete.status == 200

# API phase 3 Homework:
# Step 5: A fixture that creates and cleans up
# Rewrite your Step 3 single-product test to use new_product in conftest.py
def test_rewrite_create_product(products_api, new_product, get_payload):
    # TODO 1: every field in payload comes back unchanged in created, and created has an "id"
    assert new_product[1]["name"] == "Test Product"
    assert new_product[1]["price"] == 12.50
    assert new_product[1]["in_stock"] == True
    assert "id" in new_product[1]

    # TODO 2 (the receipt): GET the product by its id and check it matches created
    # TODO 3: the new id appears in GET /api/products
    product_id = get_product_id(products_api, get_payload)
    print("product_id:", product_id, "; new_product's id':", new_product[1]['id'])
    assert product_id == new_product[1]["id"], f"product_id: {product_id}; new_product's id: {new_product[1]['id']}"

    # TODO 4: clean up by deleting the product
    # code to delete product is in conftest.py and products_api.py

# API phase 3 Homework:
# Step 6: Bad input on POST, and hunting for bugs
@pytest.mark.parametrize("payload", [
    {"price": 5.00},      # missing name
    {"name": "No Price"}, # missing price
])
def test_create_product_missing_field(products_api, payload):
    response = create_product(products_api, payload)
    assert response.status == 400
    assert response.json()["error"]


# design my own bad inputs: 

@pytest.mark.parametrize("bad_payload", [
    # wrong type of data
    {"name": "Test Earbuds One", "price": "9.99", "in_stock": True}, #0
    {"name": "Test Earbuds Two", "price": 9.99, "in_stock": "Yes"},
    {"name": 999, "price": 9.99, "in_stock": True}, #2

    # missing or empty fields
    {"name": "", "price": 9.99, "in_stock": True}, 
    {"name": None, "price": 9.99, "in_stock": True}, #4
    {},

    # price does not make sense
    {"name": "Test Headphone One", "price": -9.99, "in_stock": True}, #6
    {"name": "Test Headphone Two", "price": 9999.99, "in_stock": True}, # 201
    {"name": "Test Headphone Two.2", "price": 10000, "in_stock": True}, #8
    {"name": "Test Headphone Three", "price": 0, "in_stock": True},
    {"name": "Test Headphone Four", "price": "", "in_stock": True}, #10
    {"name": "Test Headphone Five", "price": None, "in_stock": True},
    {"name": "Test Headphone Six", "price": "hello", "in_stock": True},#12
    {"name": "Test Headphone Eight", "price": "$", "in_stock": True},

    # extra field API doesn't know about
    {"name": "Test Keyboard One", "price": 9.99, "in_stock": True, "made_from": "Canada"}, #14
    {"name": "Test Keyboard Two", "price": 9.99, "in_stock": True, "manufacture_date": "Nov 18, 2022"},
    {"name": "Test Keyboard Three", "price": 9.99, "in_stock": True, "color": "red"}, #16
])
def test_create_product_bad_input(products_api, bad_payload):
    response = create_product(products_api, bad_payload)
    payload_names = [bad_payload["name"] if "name" in bad_payload else []]

    try: 
        print("response.status:", response.status)
        print("response.text():", response.text())
        assert response.status == 400, f"product name: {payload_names}; response.headers: {response.headers}; response.text(): {response.text()}"
        assert response.json()["error"]
    except: 
        assert response.status == 201, f"product name: {payload_names}"
    finally: 
        products_list = products_api.get("/api/products")
        products = products_list.json()

        print("payload_names:", payload_names, "; bad_payload:", bad_payload)

        def find_product_id(payload_names):
            payload_ids = [] 
            for product in products:
                if product["name"] in payload_names:
                    payload_ids.append(product["id"])
            return payload_ids

        for payload_id in find_product_id(payload_names):
            response_delete = delete_product(products_api, payload_id)
            assert response_delete.status == 200, f"product name: {payload_names}"


@pytest.mark.parametrize("too_long_name_payload", [
    {"name": "Advanced Waterproof Outdoor Hiking Backpack with Adjustable Straps and Multiple Storage Compartments", "price": 9.99, "in_stock": True}, #201 #14
    {"name": "Excellent Waterproof Outdoor Hiking Backpack with Adjustable Straps and Multiple Storage Compartments", "price": 9.99, "in_stock": True}, #500
])
def test_name_length(products_api, too_long_name_payload):
    response = create_product(products_api, too_long_name_payload)
    payload_names = [too_long_name_payload["name"]]

    try: 
        print("response.status: ", response.status)
        print("product_name: ", payload_names)
        assert response.status == 201, f"response status: {response.status}; response.text(): {response.text()}"

        products_list = products_api.get("/api/products")
        products = products_list.json()

        def find_product_id(payload_names):
            payload_ids = [] 
            for product in products:
                if product["name"] in payload_names:
                    payload_ids.append(product["id"])
            return payload_ids

        for payload_id in find_product_id(payload_names):
            response_delete = delete_product(products_api, payload_id)
            assert response_delete.status == 200, f"product name: {payload_names}"

    except:
        assert response.status == 400, f"response status: {response.status}; response.text(): {response.text()}"


# Step 7: Request headers and body format
PRODUCTS = "/api/products"
def test_send_form_data_reject(products_api):
    response = products_api.post(
        PRODUCTS,
        data='{"name": "A", "price": 1}',
        headers={"Content-Type": "text/plain"},

    )
    assert response.status == 415, response.text()


            # INSERT INTO products (name, price, in_stock) VALUES
            # ('Sauce Labs Backpack', 29.99, TRUE),
            # ('Sauce Labs Bike Light', 9.99, TRUE),
            # ('Sauce Labs Bolt T-Shirt', 15.99, TRUE),
            # ('Sauce Labs Fleece Jacket', 49.99, FALSE)


# Step 8: Update (PUT and PATCH) and delete     # PUT, which replaces the whole product:
# 1.Replace all three fields and read the product back to confirm.
@pytest.mark.parametrize("put_payload, original_payload", [
    (
    {"name": "Test Put 1", "price": 5.99, "in_stock": False}, # ('Sauce Labs Backpack', 29.99, TRUE)
    {"name": "Sauce Labs Backpack", "price": 29.99, "in_stock": True}
    ),
])
def test_replace_all_three_fields(products_api, put_payload, original_payload):
    product_id = get_product_id(products_api, original_payload)
    response_put = replace_product(products_api, product_id, put_payload)
    assert response_put.status == 200, f"response_put.status: {response_put.status}; response_put.text(): {response_put.text()}"

    response_get_product = get_product(products_api, product_id)
    product = response_get_product.json()
    assert product["name"] == put_payload["name"]
    assert product["price"] == put_payload["price"]
    assert product["in_stock"] == put_payload["in_stock"]

    # cleanup
    response_revert = replace_product(products_api, product_id, original_payload)
    assert response_revert.status == 200, f"response_revert.status: {response_revert.status}; response_revert.text(): {response_revert.text()}"


# Step 8: Update (PUT and PATCH) and delete     # PUT, which replaces the whole product: 
# 2.Create a product with in_stock: False, then PUT it with only name and price. Predict what happens to in_stock, then check. Is that a bug or correct PUT behaviour?
@pytest.mark.parametrize("new_payload, put_payload", [
    (
    {"name": "Test Airpod 1", "price": 99.99, "in_stock": False},
    {"name": "Test Airpod 2.0", "price": 109.99}
    )
])
def test_create_product_then_put(products_api, new_payload, put_payload):
    # 1. create new product
    response_create = create_product(products_api, new_payload)
    new_product = response_create.json()
    assert response_create.status == 201, f"response_create.status: {response_create.status}; response_create.text(): {response_create.text()}"

    # 2. get product id
    product_id = get_product_id(products_api, new_payload)

    # 3. put with only name and price
    response_put = replace_product(products_api, product_id, put_payload)
    product_in_stock = response_put.json()["in_stock"]
    print("product_in_stock:", product_in_stock)
    assert response_put.status == 200, f"response_put.status: {response_put.status}; response_put.text(): {response_put.text()}"

# Step 8: Update (PUT and PATCH) and delete     # PUT, which replaces the whole product: 
# 3. PUT without price returns 400.     
@pytest.mark.parametrize("new_payload", [
    {"name": "Test Airpod 2", "in_stock": False},   # no price
])
def test_without_price_return_400(products_api, new_payload):
    product_id = 1
    response_put = replace_product(products_api, product_id, new_payload)
    assert response_put.status == 400, f"response_put.status: {response_put.status}; response_put.text(): {response_put.text()}"


# Step 8: Update (PUT and PATCH) and delete     # PATCH, which changes only what you send:
# 4. Change only the price. Read the product back and check that every other field is unchanged.
@pytest.mark.parametrize("new_payload, original_payload", [
    (
    {"price": 199.99},  
    {"price": 29.99},
    )
])
def test_change_only_price(products_api, new_payload, original_payload):
    product_id = 1
    response_patch = update_product(products_api, product_id, new_payload)
    assert response_patch.status == 200, f"response_patch.status: {response_patch.status}; response_patch.text(): {response_patch.text()}"

    response_get = get_product(products_api, product_id)
    product_new_price = response_get.json()["price"]
    assert product_new_price == new_payload["price"], f"product_new_price: {product_new_price}; new_payload['price']: {new_payload['price']}"

    # clean up
    response_patch = update_product(products_api, product_id, original_payload)
    assert response_patch.status == 200, f"response_patch.status: {response_patch.status}; response_patch.text(): {response_patch.text()}"


# Step 8: Update (PUT and PATCH) and delete     # PATCH, which changes only what you send:
# 5. Send only an unknown field ({"colour": "red"}), then an empty body {}. Compare with your prediction from Step 1.
@pytest.mark.parametrize("payload1, payload2", [
    (
    {"color": "red"},  
    {},
    )
])
def test_unknown_field(products_api, payload1, payload2):
    product_id = 1
    response_patch = update_product(products_api, product_id, payload1)
    assert response_patch.status == 400, f"response_patch.status: {response_patch.status}; response_patch.text(): {response_patch.text()}"

    product_id = 1
    response_patch = update_product(products_api, product_id, payload2)
    assert response_patch.status == 400, f"response_patch.status: {response_patch.status}; response_patch.text(): {response_patch.text()}"


# Step 8: Update (PUT and PATCH) and delete     # Not found and delete:
# 6. PUT, PATCH and DELETE on an id that doesn't exist each return 404.
@pytest.mark.parametrize("payload_put, payload_patch", [
    (
    {"name": "Test Put Product", "price": 1.99, "in_stock": True},  
    {"price": 299.99},
    )
])
def test_put_patch_delete_id_not_exist(products_api, payload_put, payload_patch):
    product_id = 98     # id doesn't exist
   
    # test PUT 
    response_put = replace_product(products_api, product_id, payload_put)
    assert response_put.status == 404, f"response_put.status: {response_put.status}; response_put.text(): {response_put.text()}"

    # test PATCH
    response_patch = update_product(products_api, product_id, payload_put)
    assert response_patch.status == 404, f"response_patch.status: {response_patch.status}; response_patch.text(): {response_patch.text()}"

    # test DELETE
    response_delete = delete_product(products_api, product_id)
    assert response_delete.status == 404, f"response_delete.status: {response_delete.status}; response_delete.text(): {response_delete.text()}"


# Step 8: Update (PUT and PATCH) and delete     # Not found and delete:
# 7. Delete a product, check that a GET now returns 404, then delete it again and record the status.
@pytest.mark.parametrize("original_payload", [
    {"id": 1, "name": "Sauce Labs Backpack", "price": 29.99, "in_stock": True},  
])
def test_delete_then_get_then_delete(products_api, original_payload):
    product_id = 1
    #product_id = original_payload["product_id"]
    response_delete = delete_product(products_api, product_id)
    assert response_delete.status == 200, f"response_delete.status: {response_delete.status}; response_delete.text(): {response_delete.text()}"

    response_get = get_product(products_api, product_id)
    assert response_get.status == 404, f"response_get.status: {response_get.status}; response_get.text(): {response_get.text()}"

    response_delete_2 = delete_product(products_api, product_id)
    assert response_delete_2.status == 404, f"response_delete_2.status: {response_delete_2.status}; response_delete_2.text(): {response_delete_2.text()}"
    
    # Clean up
    response_post = create_product(products_api, original_payload)
    assert response_post.status == 201, f"response_post.status: {response_post.status}; response_post.text(): {response_post.text()}"
    # note: this same product readded to database has a new id, which is not the old one
    # No longer has product with id 1

    response_get = get_products(products_api)
    original_payload_id = get_product_id(products_api, original_payload)
    print("original_payload id: ", original_payload_id)


# Step 8: Update (PUT and PATCH) and delete     # Not found and delete:
# 8. Repeat a few of your Step 6 bad inputs with PUT and PATCH. Do the same bugs appear?
@pytest.fixture
def original_payload():
    return {"name": "Sauce Labs Bike Light", "price": 9.99, "in_stock": True}

@pytest.mark.parametrize("bad_input_payload", [
    # wrong type of data
    {"name": "Test Earbuds One", "price": "9.99", "in_stock": True}, #0
    {"name": "Test Earbuds Two", "price": 9.99, "in_stock": "Yes"},
    {"name": 999, "price": 9.99, "in_stock": True}, #2

    # missing or empty fields
    {"name": "", "price": 9.99, "in_stock": True}, 
    {"name": None, "price": 9.99, "in_stock": True}, #4
    {},

    # price does not make sense
    {"name": "Test Headphone One", "price": -9.99, "in_stock": True}, #6
    {"name": "Test Headphone Two", "price": 9999.99, "in_stock": True}, # 201
    {"name": "Test Headphone Two.2", "price": 10000, "in_stock": True}, #8
    {"name": "Test Headphone Three", "price": 0, "in_stock": True},
    {"name": "Test Headphone Four", "price": "", "in_stock": True}, #10
    {"name": "Test Headphone Five", "price": None, "in_stock": True},
    {"name": "Test Headphone Six", "price": "hello", "in_stock": True},#12
    {"name": "Test Headphone Eight", "price": "$", "in_stock": True},

    # extra field API doesn't know about
    {"name": "Test Keyboard One", "price": 9.99, "in_stock": True, "made_from": "Canada"}, #14
    {"name": "Test Keyboard Two", "price": 9.99, "in_stock": True, "manufacture_date": "Nov 18, 2022"},
    {"name": "Test Keyboard Three", "price": 9.99, "in_stock": True, "color": "red"}, #16

    # too long for database
    {"name": "Excellent Waterproof Outdoor Hiking Backpack with Adjustable Straps and Multiple Storage Compartments", "price": 9.99, "in_stock": True}, #500
])
def test_bad_input_with_put(products_api, bad_input_payload, original_payload):
    product_id = 2
    response = replace_product(products_api, product_id, bad_input_payload)
    payload_names = [bad_input_payload["name"] if "name" in bad_input_payload else []]

    try: 
        print("response.status:", response.status)
        assert response.status == 400, f"product name: {payload_names}"
        assert response.json()["error"]
    except: 
        assert response.status == 200, f"product name: {payload_names}"
    finally: 
        # clean up
        response_clean_up = replace_product(products_api, product_id, original_payload)
        assert response_clean_up.status == 200, f"product name: {payload_names}"

        assert response_clean_up.json()["name"] == original_payload["name"], f"response_clean_up.json()['name']: {response_clean_up.json()['name']}; original_payload['name']: {original_payload['name']}"
        assert response_clean_up.json()["price"] == original_payload["price"], f"response_clean_up.json()['price']: {response_clean_up.json()['price']}; original_payload['price']: {original_payload['price']}"
        assert response_clean_up.json()["in_stock"] == original_payload["in_stock"], f"response_clean_up.json()['in_stock']: {response_clean_up.json()['in_stock']}; original_payload['in_stock']: {original_payload['in_stock']}"


# #| Duplicate entry: product with same name in one of items in database | 409 COnflict | Same item has already exist |
# @pytest.mark.parametrize("duplicate_payload", [
#     {"name": "Sauce Labs Backpack", "price": 29.99, "in_stock": True},
#     {"name": "Sauce Labs Backpack", "price": 9.99, "in_stock": True},
#     {"name": "Sauce Labs Bike Light", "price": 9.99, "in_stock": True},
#     {"name": "Sauce Labs Bike Light", "price": 7.99, "in_stock": True},
#     {"name": "Sauce Labs Bolt T-Shirt", "price": 15.99, "in_stock": True},
#     {"name": "Sauce Labs Bolt T-Shirt", "price": 49.99, "in_stock": True},
#     {"name": "Sauce Labs Fleece Jacket", "price": 49.99, "in_stock": False},
#     {"name": "Sauce Labs Fleece Jacket", "price": 39.99, "in_stock": False},
# ])


