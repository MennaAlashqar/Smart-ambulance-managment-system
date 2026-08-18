from datetime import datetime

def generate_id(prefix, existing_ids):
    max_number = 0

    for item_id in existing_ids:
        if item_id.startswith(prefix):
            number = int(item_id[1:])

            if number > max_number:
                max_number = number

    return f"{prefix}{max_number + 1:03d}"


def get_current_timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
