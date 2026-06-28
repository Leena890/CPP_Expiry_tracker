import boto3
from datetime import datetime, timedelta

class Product:
    def __init__(self, name=None, category=None, expiry_date=None):
        # Your confirmed SNS Topic ARN
        self.sns_topic_arn = "arn:aws:sns:us-east-1:579925082802:Expirytracker"
        self.table_name = 'HouseholdInventory'

        # Initialize defaults so the app NEVER crashes
        self.name = name if name else "UNKNOWN"
        self.category = category.upper() if category else "GENERAL"

        # Logic: Always ensure self.expiry_date exists
        if expiry_date:
            try:
                if isinstance(expiry_date, str):
                    self.expiry_date = datetime.strptime(expiry_date, "%d-%m-%Y")
                else:
                    self.expiry_date = expiry_date
            except (ValueError, TypeError):
                self.expiry_date = datetime.now()
        else:
            self.expiry_date = datetime.now()

    def get_days_remaining(self):
        """Calculates days left until expiry."""
        # Convert self.expiry_date to a date object if it's a datetime
        exp_date = self.expiry_date.date() if hasattr(self.expiry_date, 'date') else self.expiry_date
        today = datetime.now().date()
        return (exp_date - today).days

    def get_status(self):
        """Returns the urgency level based on the 24-hour threshold."""
        days = self.get_days_remaining()

        if days < 0:
            return "EXPIRED"
        elif days == 0:
            return "URGENT (Expires Today)"
        elif days == 1:
            return "WARNING (About to Expire)"
        elif days <= 7:
            return "NEAR EXPIRY"
        else:
            return "GOOD"

    def get_all_products(self):
        """Fetches all items from the cloud."""
        try:
            dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
            table = dynamodb.Table(self.table_name)
            return table.scan().get('Items', [])
        except Exception as e:
            print(f" Cloud Fetch Error: {e}")
            return []

    @staticmethod
    def get_all_categories(inventory):
        """Extracts unique categories."""
        if not inventory: return []
        return sorted(list(set(item.get('category', 'GENERAL') for item in inventory)))

    @staticmethod
    def search_items(inventory, query):
        """Filters inventory by name."""
        query = query.lower()
        return [i for i in inventory if query in i.get('ProductId', '').lower()]

    def generate_report(self):
        items = self.get_all_products()
        if not items:
            return "📋 CLOUDVAULT: No items found to report."

        def get_days(item):
            raw_date = item.get('date') or item.get('expiry_date') or "01-01-2099"
            try:
                dt = datetime.strptime(raw_date, "%d-%m-%Y")
                return (dt.date() - datetime.now().date()).days
            except:
                return 9999
        items.sort(key=get_days)

        report = f"\n{'='*70}\n"
        report += f"   INVENTORY STATUS REPORT - {datetime.now().strftime('%d-%m-%Y %H:%M')}\n"
        report += f"{'='*70}\n"
        report += f"{'ITEM':<15} | {'STATUS':<25} | {'DAYS':<5} | {'EXPIRY'}\n"
        report += f"{'-'*70}\n"

        for i in items:
            clean_name = i.get('ProductId', 'UNKNOWN').replace("FOOD#", "")
            raw_date = i.get('date') or i.get('expiry_date') or datetime.now().strftime("%d-%m-%Y")
            p = Product(clean_name, i.get('category', 'GENERAL'), raw_date)
            report += f"{p.name[:15]:<15} | {p.get_status():<25} | {p.get_days_remaining():<5} | {raw_date}\n"

        report += f"{'='*70}\n"
        return report

    def add_product(self, name, category, expiry_date_str):
        """Saves a new item and then triggers the alert check."""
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
            print(f"❌ Add Error: {e}")
            return False

    def delete_product(self, product_id):
        """Removes an item from DynamoDB."""
        try:
            dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
            table = dynamodb.Table(self.table_name)
            table.delete_item(Key={
                'UserId': 'LEENA_ADMIN',
                'ProductId': product_id
            })
            return True
        except Exception as e:
            print(f"❌ Delete Error: {e}")
            return False

    def check_and_send_alert(self, name, expiry_date_str):
        """Sends an SNS alert specifically for the 24-48 hour window."""
        try:
            expiry_dt = datetime.strptime(expiry_date_str, "%d-%m-%Y").date()
            today = datetime.now().date()
            if today <= expiry_dt <= (today + timedelta(days=1)):
                sns = boto3.client('sns', region_name='us-east-1')
                body = f"⚠️ CLOUDVAULT ALERT: {name} is about to expire within 24-48 hours!"
                sns.publish(
                    TopicArn=self.sns_topic_arn,
                    Message=body,
                    Subject=f"Action Required: {name}"
                )
        except Exception as e:
            print(f"⚠️ Alert Logic Skip: {e}")
