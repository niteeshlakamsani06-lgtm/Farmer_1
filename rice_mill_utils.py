# rice_mill_utils.py

def calculate_slip(data):
    total_weight = float(data.get('total_weight', 0))
    bag_size = float(data.get('bag_size', 75))
    miller_price = float(data.get('miller_price', 0))
    farmer_price = float(data.get('farmer_price', 0))

    num_bags = int(total_weight // bag_size)
    remaining_kg = total_weight % bag_size

    mill_amount = (num_bags * miller_price) + (remaining_kg * miller_price / bag_size)
    farmer_amount = (num_bags * farmer_price) + (remaining_kg * farmer_price / bag_size)
    commission = mill_amount - farmer_amount

    data.update({
        'num_bags': num_bags,
        'remaining_kg': remaining_kg,
        'mill_amount': round(mill_amount, 2),
        'farmer_amount': round(farmer_amount, 2),
        'commission': round(commission, 2)
    })
    return data
