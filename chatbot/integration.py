import requests
import json

class PlatformIntegrator:
    @staticmethod
    def integrate_with_api(endpoint: str, data: Dict, method: str = "POST"):
        """Generic API integration method"""
        headers = {"Content-Type": "application/json"}
        
        try:
            if method.upper() == "POST":
                response = requests.post(endpoint, data=json.dumps(data), headers=headers)
            elif method.upper() == "GET":
                response = requests.get(endpoint, params=data, headers=headers)
            else:
                raise ValueError("Unsupported HTTP method")
            
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API Integration Error: {e}")
            return None
    
    @staticmethod
    def integrate_with_database(query: str, db_config: Dict):
        """Database integration example"""
        # This would be implemented based on your specific database
        # For example, using SQLAlchemy, psycopg2, etc.
        print(f"Executing query: {query} on {db_config['dbname']}")
        # Actual implementation would go here
        return {"status": "success", "rows_affected": 1}

# Example usage
if __name__ == "__main__":
    integrator = PlatformIntegrator()
    
    # API integration example
    api_response = integrator.integrate_with_api(
        endpoint="https://api.example.com/orders",
        data={"order_id": "12345"},
        method="GET"
    )
    print(f"API Response: {api_response}")
    
    # Database integration example
    db_response = integrator.integrate_with_database(
        query="SELECT * FROM orders WHERE id = 12345",
        db_config={"dbname": "ecommerce", "user": "admin", "password": "secret"}
    )
    print(f"DB Response: {db_response}")