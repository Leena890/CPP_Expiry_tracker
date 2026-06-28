import boto3
from datetime import datetime, timedelta

class Product:
    def __init__(self, name=None, category=None, expiry_date=None):
        # AWS Config
        self.sns_topic_arn = "arn:aws:sns:us-east-1:579925082802:Expirytracker"
        self.table_name = 'HouseholdInventory'

        # Initialize properties for reporting logic
        if name:
            self.name = name
            self.category = category.upper() if category else "GENERAL"
            try:
                if isinstance(expiry_date, str):
                    # Standardizing date format to DD-MM-YYYY
                    self.expiry_date = datetime.strptime(expiry_date, "%d-%m-%Y")
                else:
                    self.expiry_date = expiry_date
            except (ValueError, TypeError):
                self.expiry_date = datetime.now()

    def get_days_remaining(self):
        """Calculates days left until expiry."""
        today = datetime.now().date()
        return (self.expiry_date.date() - today).days

    def get_status(self):
        """Returns the urgency level."""
        days = self.get_days_remaining()
        if days < 0: return "EXPIRED"
        elif days == 0: return "URGENT (Expires Today)"
        elif days == 1: return "WARNING (About to Expire)"
        elif days <= 7: return "NEAR EXPIRY"
        else: return "GOOD"

    # --- CLOUD CRUD OPERATIONS ---
    def get_all_products(self):
        """Fetches all items from DynamoDB."""
        try:
            dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
            table = dynamodb.Table(self.table_name)
            return table.scan().get('Items', [])
        except Exception as e:
            return []

    def add_product(self, name, category, expiry_date_str):
        """Saves item to Cloud and triggers SNS Check."""
        try:
            dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
            table = dynamodb.Table(self.table_name)
            table.put_item(Item={
                'UserId': 'LEENA_ADMIN',
                'ProductId': f"FOOD#{name.upper()}",
                'category': category.upper(),
                'date': expiry_date_str
            })
            self.check_and_send_alert(name, expiry_date_str)
            return True
        except Exception as e:
            return False

    def delete_product(self, product_id):
        """Removes item from Cloud."""
        dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
        table = dynamodb.Table(self.table_name)
        table.delete_item(Key={'UserId': 'LEENA_ADMIN', 'ProductId': product_id})

    # --- ADVANCED CLOUD FEATURES ---
    def check_and_send_alert(self, name, expiry_date_str):
        """SNS Notification for 24-48 hour window."""
        try:
            expiry_dt = datetime.strptime(expiry_date_str, "%d-%m-%Y").date()
            today = datetime.now().date()
            if today <= expiry_dt <= (today + timedelta(days=1)):
                sns = boto3.client('sns', region_name='us-east-1')
                sns.publish(
                    TopicArn=self.sns_topic_arn,
                    Message=f"⚠️ CLOUDVAULT ALERT: {name} expires soon!",
                    Subject=f"Action Required: {name}"
                )
        except: pass

    def generate_report(self):
        """Creates the formatted text report of all inventory."""
        items = self.get_all_products()
        if not items: return "No items found to report."

        report = f"\n{'='*70}\n INVENTORY STATUS REPORT\n{'='*70}\n"
        report += f"{'ITEM':<15} | {'STATUS':<25} | {'DAYS':<5} | {'EXPIRY'}\n"
        report += f"{'-'*70}\n"

        for i in items:
            name = i.get('ProductId', 'UNKNOWN').replace("FOOD#", "")
            date_str = i.get('date', '01-01-2099')
            p = Product(name, i.get('category'), date_str)
            report += f"{p.name[:15]:<15} | {p.get_status():<25} | {p.get_days_remaining():<5} | {date_str}\n"

        return report
