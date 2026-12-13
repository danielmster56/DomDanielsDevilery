#!/usr/bin/env python
"""Seed script to populate database with sample data"""
from app.database import SessionLocal, init_db
from app.models import Category, Product, Topping, ProductTopping, PizzaSize, CrustType


def seed_database():
    db = SessionLocal()
    try:
        print("Seeding database...")

        # Create categories
        categories_data = [
            {"name": "Classic Pizzas", "description": "Traditional Italian pizzas", "image_url": "/images/classic.jpg", "is_active": True},
            {"name": "Specialty Pizzas", "description": "Unique and creative pizza combinations", "image_url": "/images/specialty.jpg", "is_active": True},
            {"name": "Vegetarian", "description": "Vegetarian-friendly pizzas", "image_url": "/images/veggie.jpg", "is_active": True},
            {"name": "Dessert Pizzas", "description": "Sweet pizzas for dessert", "image_url": "/images/dessert.jpg", "is_active": True},
            {"name": "Drinks", "description": "Beverages", "image_url": "/images/drinks.jpg", "is_active": True},
            {"name": "Sides", "description": "Side dishes and appetizers", "image_url": "/images/sides.jpg", "is_active": True},
        ]

        categories = {}
        for cat_data in categories_data:
            cat = Category(**cat_data)
            db.add(cat)
            db.flush()
            categories[cat.name] = cat
            print(f"Created category: {cat.name}")

        # Create toppings
        toppings_data = [
            {"name": "Mozzarella Cheese", "price": 1.50, "is_vegetarian": True, "is_vegan": False, "image_url": "", "is_active": True},
            {"name": "Pepperoni", "price": 2.00, "is_vegetarian": False, "is_vegan": False, "image_url": "", "is_active": True},
            {"name": "Mushrooms", "price": 1.00, "is_vegetarian": True, "is_vegan": True, "image_url": "", "is_active": True},
            {"name": "Onions", "price": 0.75, "is_vegetarian": True, "is_vegan": True, "image_url": "", "is_active": True},
            {"name": "Green Peppers", "price": 0.75, "is_vegetarian": True, "is_vegan": True, "image_url": "", "is_active": True},
            {"name": "Black Olives", "price": 1.00, "is_vegetarian": True, "is_vegan": True, "image_url": "", "is_active": True},
            {"name": "Tomatoes", "price": 0.75, "is_vegetarian": True, "is_vegan": True, "image_url": "", "is_active": True},
            {"name": "Spinach", "price": 1.00, "is_vegetarian": True, "is_vegan": True, "image_url": "", "is_active": True},
            {"name": "Bacon", "price": 2.50, "is_vegetarian": False, "is_vegan": False, "image_url": "", "is_active": True},
            {"name": "Ham", "price": 2.00, "is_vegetarian": False, "is_vegan": False, "image_url": "", "is_active": True},
            {"name": "Pineapple", "price": 1.00, "is_vegetarian": True, "is_vegan": True, "image_url": "", "is_active": True},
            {"name": "Jalapeños", "price": 1.00, "is_vegetarian": True, "is_vegan": True, "is_spicy": True, "image_url": "", "is_active": True},
            {"name": "Extra Cheese", "price": 2.00, "is_vegetarian": True, "is_vegan": False, "image_url": "", "is_active": True},
            {"name": "Chicken", "price": 3.00, "is_vegetarian": False, "is_vegan": False, "image_url": "", "is_active": True},
            {"name": "Vegan Cheese", "price": 2.50, "is_vegetarian": True, "is_vegan": True, "image_url": "", "is_active": True},
        ]

        toppings = {}
        for top_data in toppings_data:
            top = Topping(**top_data)
            db.add(top)
            db.flush()
            toppings[top.name] = top
            print(f"Created topping: {top.name}")

        # Create products
        products_data = [
            # Classic Pizzas
            {
                "name": "Margherita",
                "description": "Classic pizza with tomato sauce, fresh mozzarella, and basil",
                "base_price": 12.99,
                "category_id": categories["Classic Pizzas"].id,
                "image_url": "/images/margherita.jpg",
                "is_available": True,
                "toppings": [
                    {"topping_id": toppings["Mozzarella Cheese"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Extra Cheese"].id, "is_default": False, "extra_price": 2.00},
                ]
            },
            {
                "name": "Pepperoni",
                "description": "Classic pepperoni pizza with tomato sauce and mozzarella",
                "base_price": 14.99,
                "category_id": categories["Classic Pizzas"].id,
                "image_url": "/images/pepperoni.jpg",
                "is_available": True,
                "toppings": [
                    {"topping_id": toppings["Mozzarella Cheese"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Pepperoni"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Extra Cheese"].id, "is_default": False, "extra_price": 2.00},
                ]
            },
            {
                "name": "Hawaiian",
                "description": "Ham and pineapple with tomato sauce and mozzarella",
                "base_price": 15.99,
                "category_id": categories["Classic Pizzas"].id,
                "image_url": "/images/hawaiian.jpg",
                "is_available": True,
                "toppings": [
                    {"topping_id": toppings["Mozzarella Cheese"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Ham"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Pineapple"].id, "is_default": True, "extra_price": 0.0},
                ]
            },
            # Specialty Pizzas
            {
                "name": "Meat Lovers",
                "description": "Pepperoni, bacon, ham, and sausage with extra cheese",
                "base_price": 18.99,
                "category_id": categories["Specialty Pizzas"].id,
                "image_url": "/images/meat_lovers.jpg",
                "is_available": True,
                "toppings": [
                    {"topping_id": toppings["Mozzarella Cheese"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Pepperoni"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Bacon"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Ham"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Extra Cheese"].id, "is_default": True, "extra_price": 0.0},
                ]
            },
            {
                "name": "BBQ Chicken",
                "description": "Grilled chicken, BBQ sauce, red onions, and cilantro",
                "base_price": 17.99,
                "category_id": categories["Specialty Pizzas"].id,
                "image_url": "/images/bbq_chicken.jpg",
                "is_available": True,
                "toppings": [
                    {"topping_id": toppings["Mozzarella Cheese"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Chicken"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Onions"].id, "is_default": True, "extra_price": 0.0},
                ]
            },
            # Vegetarian
            {
                "name": "Veggie Supreme",
                "description": "Mushrooms, onions, peppers, olives, tomatoes, and spinach",
                "base_price": 16.99,
                "category_id": categories["Vegetarian"].id,
                "image_url": "/images/veggie_supreme.jpg",
                "is_available": True,
                "toppings": [
                    {"topping_id": toppings["Mozzarella Cheese"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Mushrooms"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Onions"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Green Peppers"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Black Olives"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Tomatoes"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Spinach"].id, "is_default": True, "extra_price": 0.0},
                ]
            },
            {
                "name": "Mediterranean",
                "description": "Feta cheese, olives, tomatoes, red onions, and spinach",
                "base_price": 16.99,
                "category_id": categories["Vegetarian"].id,
                "image_url": "/images/mediterranean.jpg",
                "is_available": True,
                "toppings": [
                    {"topping_id": toppings["Mozzarella Cheese"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Black Olives"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Tomatoes"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Onions"].id, "is_default": True, "extra_price": 0.0},
                    {"topping_id": toppings["Spinach"].id, "is_default": True, "extra_price": 0.0},
                ]
            },
            # Dessert Pizzas
            {
                "name": "Nutella Banana",
                "description": "Nutella spread, sliced bananas, and powdered sugar",
                "base_price": 10.99,
                "category_id": categories["Dessert Pizzas"].id,
                "image_url": "/images/nutella_banana.jpg",
                "is_available": True,
                "toppings": []
            },
            {
                "name": "Cinnamon Sugar",
                "description": "Butter, cinnamon, sugar, and cream cheese drizzle",
                "base_price": 9.99,
                "category_id": categories["Dessert Pizzas"].id,
                "image_url": "/images/cinnamon_sugar.jpg",
                "is_available": True,
                "toppings": []
            },
            # Drinks
            {
                "name": "Coca-Cola",
                "description": "Classic Coca-Cola 330ml",
                "base_price": 2.50,
                "category_id": categories["Drinks"].id,
                "image_url": "/images/coke.jpg",
                "is_available": True,
                "toppings": []
            },
            {
                "name": "Sprite",
                "description": "Sprite 330ml",
                "base_price": 2.50,
                "category_id": categories["Drinks"].id,
                "image_url": "/images/sprite.jpg",
                "is_available": True,
                "toppings": []
            },
            {
                "name": "Bottled Water",
                "description": "Still water 500ml",
                "base_price": 1.50,
                "category_id": categories["Drinks"].id,
                "image_url": "/images/water.jpg",
                "is_available": True,
                "toppings": []
            },
            # Sides
            {
                "name": "Garlic Bread",
                "description": "Toasted bread with garlic butter and herbs",
                "base_price": 5.99,
                "category_id": categories["Sides"].id,
                "image_url": "/images/garlic_bread.jpg",
                "is_available": True,
                "toppings": []
            },
            {
                "name": "Chicken Wings",
                "description": "8 pieces of crispy chicken wings with choice of sauce",
                "base_price": 11.99,
                "category_id": categories["Sides"].id,
                "image_url": "/images/wings.jpg",
                "is_available": True,
                "toppings": []
            },
        ]

        for prod_data in products_data:
            topping_data = prod_data.pop("toppings")
            prod = Product(**prod_data)
            db.add(prod)
            db.flush()

            for td in topping_data:
                pt = ProductTopping(product_id=prod.id, **td)
                db.add(pt)

            print(f"Created product: {prod.name}")

        db.commit()
        print("\nDatabase seeded successfully!")
        print(f"Categories: {len(categories)}")
        print(f"Toppings: {len(toppings)}")
        print(f"Products: {len(products_data)}")

    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    seed_database()