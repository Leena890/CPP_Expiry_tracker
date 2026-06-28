import boto3
import json
from datetime import datetime, timedelta

def get_expiring_items():
    try:
        with open('/home/ec2-user/CPP_Expiry_tracker/product_data.json', 'r') as f:
            products = json.load(f)

        today = datetime.now()
        upcoming = today + timedelta(days=7)
        report_list = []

        # FIXED: Loop through a list instead of a dictionary
        for product in products:
            # Assuming your JSON has keys like 'name' and 'expiry_date'
            name = product.get('product_name', 'Unknown Item')
            expiry_str = product.get('expiry_date')

            if expiry_str:
                expiry_date = datetime.strptime(expiry_str, '%Y-%m-%d')
                if today <= expiry_date <= upcoming:
                    days_left = (expiry_date - today).days
                    report_list.append(f"- {name}: expires in {days_left} days ({expiry_str})")

        return "\n".join(report_list) if report_list else "No items expiring soon! 😊"

    except Exception as e:
        return f"Error reading products: {str(e)}"

def send_sns():
    sns = boto3.client('sns', region_name='us-east-1')
    topic_arn = "arn:aws:sns:us-east-1:579925082802:Expirytracker"

    message_body = get_expiring_items()

    # 3. Send the formatted list to your email
    sns.publish(
        TopicArn=topic_arn,
        Message=f"Here is your household expiry update:\n\n{message_body}",
        Subject="Daily Expiry Alert"
    )
    print("Report sent to SNS!")

if __name__ == "__main__":
    send_sns()

