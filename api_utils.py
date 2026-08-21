import requests
from typing import Dict, Any

def get_geolocation_info(ip_str: str) -> Dict[str, Any]:
    """
    Fetches geolocation, ISP, timezone, and ASN details for a public IP address.
    
    This function calls the free, public endpoint of ip-api.com. Because this
    is an external network request, it handles timeouts, network failures,
    API errors, and rate limits gracefully.
    
    Args:
        ip_str (str): The IP address to query.
        
    Returns:
        Dict[str, Any]: Geolocation data on success, or an error message on failure.
    """
    # ip-api.com JSON endpoint
    url = f"http://ip-api.com/json/{ip_str}"
    
    try:
        # Perform the request with a timeout of 5 seconds to prevent freezing
        response = requests.get(url, timeout=5)
        
        # Check if the API rate limit has been exceeded (HTTP 429)
        if response.status_code == 429:
            return {
                "success": False,
                "error_type": "Rate Limited",
                "message": "Request rate limit exceeded. The free API allows up to 45 requests per minute."
            }
        
        # Raise an exception for HTTP errors (4xx, 5xx)
        response.raise_for_status()
        
        data = response.json()
        
        # The API returns 'status': 'fail' for non-routable IPs (private/reserved ranges)
        if data.get("status") == "fail":
            return {
                "success": False,
                "error_type": "API Failure",
                "message": f"API returned a failure status: {data.get('message', 'unknown reason')}"
            }
        
        # Parse and return the relevant data fields
        return {
            "success": True,
            "country": data.get("country", "N/A"),
            "country_code": data.get("countryCode", ""),
            "region": data.get("regionName", "N/A"),
            "city": data.get("city", "N/A"),
            "isp": data.get("isp", "N/A"),
            "org": data.get("org", "N/A"),
            "asn": data.get("as", "N/A"),
            "timezone": data.get("timezone", "N/A"),
            "zip": data.get("zip", "N/A"),
            "latitude": data.get("lat"),
            "longitude": data.get("lon")
        }
        
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error_type": "Timeout",
            "message": "The connection to the geolocation server timed out. Please check if the API is online."
        }
    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "error_type": "Connection Error",
            "message": "A connection error occurred. Verify your internet connection."
        }
    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "error_type": "HTTP Request Exception",
            "message": f"An error occurred while fetching geolocation data: {e}"
        }
    except Exception as e:
        return {
            "success": False,
            "error_type": "Unexpected Error",
            "message": f"An unexpected error occurred: {str(e)}"
        }
