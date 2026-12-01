"""Diet charts for VitalShield.

Each item is (name, description, tag). Tag: "v" = vegetarian, "e" = contains egg, "n" = meat/fish.
"""

MEAL_ICONS = {"Breakfast": "🍳", "Lunch": "🍛", "Dinner": "🍲"}

# Which tags each food preference is allowed to see
ALLOWED_TAGS = {"Vegetarian": "v", "Eggetarian": "ve", "Non-Vegetarian": "ven"}

GLUCOSE = {
    "Breakfast": [
        ("Oatmeal", "Sugar-free oatmeal topped with chia seeds and raw almonds.", "v"),
        ("Veggie Omelette", "Omelette made with 2 egg whites, spinach, and mushrooms.", "e"),
        ("Greek Yogurt", "Unsweetened Greek yogurt mixed with a handful of fresh blueberries.", "v"),
    ],
    "Lunch": [
        ("Grilled Paneer Salad", "Served on spinach, cucumbers, and cherry tomatoes.", "v"),
        ("Grilled Chicken Salad", "Served on spinach, cucumbers, and cherry tomatoes.", "n"),
        ("Quinoa Bowl", "Quinoa cooked with broccoli, bell peppers, and boiled chickpeas.", "v"),
        ("Lentil Salad", "Sprouted lentils tossed with onions, cucumber, and lemon juice.", "v"),
    ],
    "Dinner": [
        ("Baked Tofu", "Served with sautéed cauliflower, asparagus, and green beans.", "v"),
        ("Baked Fish", "Served with sautéed cauliflower, asparagus, and green beans.", "n"),
        ("Lentil Soup (Dal)", "A bowl of yellow/black dal with a side of stir-fried zucchini.", "v"),
        ("Stir-fried Greens", "Cabbage, bell peppers, and paneer chunks lightly tossed in olive oil.", "v"),
    ],
}

BLOOD_PRESSURE = {
    "Breakfast": [
        ("Banana Oatmeal", "Oats cooked in low-fat milk, topped with sliced bananas.", "v"),
        ("Avocado Toast", "Whole-wheat toast topped with mashed avocado (no salt).", "v"),
        ("Smoothie Bowl", "Spinach, banana, and almond milk topped with unsalted seeds.", "v"),
    ],
    "Lunch": [
        ("Mixed Bean Salad", "Kidney beans, chickpeas, onions, and cilantro with lemon dressing.", "v"),
        ("Paneer Veggie Wrap", "Grilled paneer with shredded lettuce in a whole-wheat wrap.", "v"),
        ("Tomato Soup", "Unsalted fresh tomato soup with a side of boiled vegetables.", "v"),
    ],
    "Dinner": [
        ("Brown Rice & Dal", "Brown rice served with low-sodium lentil dal and broccoli.", "v"),
        ("Baked Chicken Breast", "Seasoned with garlic and lemon (no salt) and steamed spinach.", "n"),
        ("Stir-fried Tofu", "Cooked with bell peppers, carrots, and mushrooms in minimal olive oil.", "v"),
    ],
}

CHOLESTEROL = {
    "Breakfast": [
        ("Oat Bran", "Cooked oatmeal sprinkled with ground flaxseeds and apple slices.", "v"),
        ("Berry Smoothie", "Made with soy/almond milk, mixed berries, and chia seeds.", "v"),
        ("Multigrain Toast", "Spread with peanut butter (unsweetened, no palm oil).", "v"),
    ],
    "Lunch": [
        ("Tofu Salad", "Tossed with mixed greens, walnuts, and extra virgin olive oil.", "v"),
        ("Salmon Salad", "Tossed with mixed greens, walnuts, and extra virgin olive oil.", "n"),
        ("Barley Soup", "Vegetable barley soup with a side of steamed spinach.", "v"),
        ("Chickpea Bowl", "Boiled chickpeas, cucumber, avocado, and bell peppers.", "v"),
    ],
    "Dinner": [
        ("Grilled Mackerel/Sardines", "Served with roasted sweet potato and asparagus.", "n"),
        ("Dal Palak", "Lentils cooked with fresh spinach, served with a small cup of brown rice.", "v"),
        ("Vegetable Stir-fry", "Broccoli, beans, and sprouts stir-fried in healthy canola oil.", "v"),
    ],
}

BMI = {
    "Breakfast": [
        ("Boiled Eggs", "2 hard-boiled eggs served with a cup of unsweetened green tea.", "e"),
        ("Moong Dal Sprouts", "Tossed with chopped cucumber, tomatoes, and lime juice.", "v"),
        ("Chia Seed Pudding", "Made with skimmed milk and flavored with vanilla/cinnamon.", "v"),
    ],
    "Lunch": [
        ("Chapati & Sabzi", "1 whole-wheat chapati, a bowl of mixed vegetable sabzi, and curd.", "v"),
        ("Grilled Tofu Salad", "High-protein salad with cucumbers, radish, and lettuce.", "v"),
        ("Boiled Chicken Breast", "Sliced and served with a side of steamed green peas.", "n"),
    ],
    "Dinner": [
        ("Clear Vegetable Soup", "With tofu chunks.", "v"),
        ("Paneer Tikka", "Grilled paneer chunks with bell peppers and a cup of buttermilk.", "v"),
        ("Sautéed Vegetables", "Broccoli, mushrooms, and zucchini cooked in minimal spray oil.", "v"),
    ],
}

# key -> (expander title, meals); the keys match the flags built in the app
DIETS = {
    "glucose": ("🍭 Glucose Regulation Meal Chart (High Glucose / HbA1c Alert)", GLUCOSE),
    "blood_pressure": ("🧂 Sodium Restriction & Heart Health Meal Chart (High BP Alert)", BLOOD_PRESSURE),
    "cholesterol": ("🥩 Cholesterol Control Meal Chart (High Cholesterol Alert)", CHOLESTEROL),
    "bmi": ("⚖️ BMI & Weight Management Meal Chart (Elevated BMI Alert)", BMI),
}

WELLNESS_DIET = {
    "Breakfast": [
        ("Poha/Upma", "Vegetable poha or suji upma cooked with a handful of roasted peanuts.", "v"),
        ("Paneer Toast", "Multigrain toast topped with low-fat crumbled paneer.", "v"),
        ("Fresh Fruits", "A bowl of seasonal fresh fruits with warm milk.", "v"),
    ],
    "Lunch": [
        ("Balanced Thali", "2 multigrain chapatis, seasonal veg curry, dal, and a bowl of salad.", "v"),
        ("Chicken Pulao", "Brown rice chicken pulao with cucumber raita (yogurt).", "n"),
        ("Soy Bean Curry", "Served with a cup of steamed basmati rice and sliced cucumber.", "v"),
    ],
    "Dinner": [
        ("Vegetable Khichdi", "Light dal-rice khichdi with a teaspoon of ghee.", "v"),
        ("Grilled Paneer", "Served with steamed carrot, beans, and baby corn.", "v"),
        ("Grilled Chicken", "Served with steamed carrot, beans, and baby corn.", "n"),
        ("Minestrone Soup", "Hearty tomato vegetable soup with whole-wheat pasta shells.", "v"),
    ],
}

GENERAL_DIET = {
    "Breakfast": [
        ("Oatmeal or Porridge", "Cooked with sliced apples and a handful of nuts.", "v"),
        ("Paneer Scramble", "Served with multi-grain toast.", "v"),
        ("Egg Scramble", "Served with multi-grain toast.", "e"),
        ("Vegetable Poha", "Made with curry leaves, mustard seeds, and roasted peanuts.", "v"),
    ],
    "Lunch": [
        ("Roti, Sabzi & Dal", "Balanced combination of wheat chapatis, mixed veg, and lentil dal.", "v"),
        ("Brown Rice Chicken Curry", "Served with a bowl of cooling cucumber raita.", "n"),
        ("Healthy Chickpea Salad", "Combined with bell peppers, cucumber, paneer, and lime.", "v"),
    ],
    "Dinner": [
        ("Light Khichdi", "Easy-to-digest rice and yellow lentil soup-stew.", "v"),
        ("Grilled Paneer", "Seasoned with herbs and served with steamed vegetables.", "v"),
        ("Grilled Fish", "Seasoned with herbs and served with steamed vegetables.", "n"),
        ("Vegetable Soup", "Clear soup loaded with cabbage, spinach, and tofu chunks.", "v"),
    ],
}

MORE_OPTIONS = {
    "Breakfast": [
        ("Besan Chilla", "2 medium chillas with mint chutney (approx. 260 kcal).", "v"),
        ("Sprouts Bowl", "1 bowl moong sprouts with cucumber and tomato (approx. 180 kcal).", "v"),
        ("Idli-Sambar", "3 idlis with 1 bowl sambar (approx. 300 kcal).", "v"),
        ("Fruit Oats", "1 bowl oats with apple and cinnamon (approx. 250 kcal).", "v"),
        ("Egg Toast", "2 boiled eggs with 1 whole-wheat toast (approx. 260 kcal).", "e"),
    ],
    "Lunch": [
        ("Rajma Rice", "1 bowl rajma with 1 cup rice and salad (approx. 450 kcal).", "v"),
        ("Paneer Bhurji", "100 g paneer with 2 small rotis (approx. 500 kcal).", "v"),
        ("Chole Salad Bowl", "1 bowl chickpeas with vegetables (approx. 350 kcal).", "v"),
        ("Grilled Chicken", "120 g chicken with 1 cup brown rice (approx. 450 kcal).", "n"),
        ("Fish Curry", "120 g fish curry with 1 cup rice (approx. 460 kcal).", "n"),
    ],
    "Dinner": [
        ("Vegetable Khichdi", "1.5 cups with plain curd (approx. 380 kcal).", "v"),
        ("Palak Dal", "1 bowl spinach dal with 1 small roti (approx. 350 kcal).", "v"),
        ("Tofu Stir-fry", "150 g tofu with mixed vegetables (approx. 330 kcal).", "v"),
        ("Grilled Fish", "120 g fish with steamed vegetables (approx. 320 kcal).", "n"),
        ("Chicken Soup", "1 large bowl chicken and vegetable soup (approx. 280 kcal).", "n"),
    ],
}
# Format: "Food Name": (calories_kcal, protein_g, fiber_g, glycemic_load, tag, swap_tip)
# tag: "v" = vegetarian, "e" = eggetarian, "n" = non-vegetarian
MEAL_SWAP_DB = {
    # Grains & Breads
    "2 White Wheat Rotis (Medium)": (220, 6.0, 2.5, 22, "v", "Swap with 2 Multigrain/Jowar Rotis to cut Glycemic Load by ~35%."),
    "2 Multigrain / Jowar Rotis": (200, 7.5, 6.0, 14, "v", "Great high-fiber choice for steady blood sugar."),
    "1 Cup Steamed White Rice": (205, 4.2, 0.6, 29, "v", "High glycemic spike! Swap with Brown Rice or Quinoa."),
    "1 Cup Cooked Brown Rice / Quinoa": (215, 5.5, 3.8, 16, "v", "Low-GI complex carb; slows glucose absorption."),
    "1 Bowl Vegetable Poha": (250, 5.0, 3.0, 18, "v", "Add roasted peanuts or sprouts to lower glycemic impact further."),
    "1 Bowl Steel-Cut Oats / Besan Chilla": (230, 10.5, 5.2, 11, "v", "Excellent low-GI breakfast rich in soluble fiber & protein."),

    # Proteins & Curries
    "1 Bowl Yellow Dal Tadka": (180, 9.0, 4.5, 9, "v", "Solid plant protein; pair with a side salad before carbs."),
    "1 Bowl Rajma / Chole Curry": (240, 11.5, 7.0, 12, "v", "High soluble fiber helps blunt post-meal glucose spikes."),
    "100g Paneer Bhurji / Grilled Paneer": (265, 18.0, 1.0, 3, "v", "Near-zero glycemic load; keeps you full longer."),
    "2 Boiled Eggs / Veggie Omelette": (155, 13.0, 0.5, 1, "e", "Ideal low-GI protein anchor for breakfast."),
    "120g Grilled Chicken / Fish": (210, 26.0, 0.0, 0, "n", "Zero glycemic load lean protein choice."),

    # Sides, Dairy & Beverages
    "1 Bowl Fresh Cucumber-Tomato Salad": (45, 1.5, 3.2, 2, "v", "Eat this 10 minutes before your main meal to reduce glucose spike by up to 20%."),
    "1 Cup Plain Curd / Raita": (95, 5.0, 0.0, 3, "v", "Probiotic-rich low-GI accompaniment."),
    "1 Cup Sweetened Masala Chai / Cold Drink": (140, 1.5, 0.0, 19, "v", "Swap with Unsweetened Green Tea or Stevia Chai to save ~120 kcal & 19 GL."),
    "1 Cup Unsweetened Green Tea / Buttermilk": (35, 2.0, 0.0, 2, "v", "Zero-sugar hydration choice."),
}