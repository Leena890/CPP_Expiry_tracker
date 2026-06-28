import boto3

class DynamoManager:
    def __init__(self):
        # Initializes the AWS connection to your specific table
        self.dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
        self.table = self.dynamodb.Table('HouseholdInventory')

    def add_item(self, user_id, product_name, category, expiry_date):
        # Includes UserId and ProductId to satisfy your specific table schema
        return self.table.put_item(Item={
            'UserId': user_id,
            'ProductId': f"FOOD#{product_name}",
            'category': category,
            'date': expiry_date
        })

    def delete_item(self, user_id, product_id):
        # Deletes items using the mandatory Partition Key (UserId) and Sort Key (ProductId)
        return self.table.delete_item(Key={
            'UserId': user_id,
            'ProductId': product_id
        })

    def get_secret_password(self):
        ssm = boto3.client('ssm', region_name='us-east-1')
        parameter = ssm.get_parameter(Name='Expirytracker_SecureString', WithDecryption=True)
        return parameter['Parameter']['Value']

    def get_all(self):
        # Scans the table to return all household products for the dashboard
        response = self.table.scan()
        return response.get('Items', [])
