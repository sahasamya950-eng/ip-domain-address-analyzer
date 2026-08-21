import ipaddress
from typing import Dict, Any

def get_ip_class(ip_obj: ipaddress.IPv4Address) -> str:
    """
    Determines the network class of an IPv4 address (Class A, B, C, D, or E).
    Returns "N/A (IPv6)" for IPv6 addresses.
    """
    if ip_obj.version != 4:
        return "N/A (IPv6)"
        
    # Extract the first octet of the IPv4 address
    first_octet = int(str(ip_obj).split('.')[0])
    
    if 1 <= first_octet <= 127:
        return "Class A"
    elif 128 <= first_octet <= 191:
        return "Class B"
    elif 192 <= first_octet <= 223:
        return "Class C"
    elif 224 <= first_octet <= 239:
        return "Class D (Multicast)"
    elif 240 <= first_octet <= 255:
        return "Class E (Reserved)"
    else:
        return "Special Range"

def analyze_ip(ip_str: str) -> Dict[str, Any]:
    """
    Validates, parses, and classifies an IP address (IPv4 or IPv6).
    
    This function uses Python's built-in 'ipaddress' module to inspect the IP
    address and determine its version, scope, and special properties.
    
    Args:
        ip_str (str): The raw string representation of the IP address.
        
    Returns:
        Dict[str, Any]: A dictionary containing properties of the IP address,
                        or error details if the IP is invalid.
    """
    # Remove leading/trailing whitespaces
    ip_str = ip_str.strip()
    
    if not ip_str:
        return {
            "is_valid": False,
            "error": "IP address input is empty. Please enter an IP address."
        }
    
    try:
        # Try to parse as an IPv4 or IPv6 address.
        # This will raise a ValueError if the IP format is invalid.
        ip_obj = ipaddress.ip_address(ip_str)
        
        # Build the classification dictionary
        analysis = {
            "is_valid": True,
            "ip_address": str(ip_obj),
            "version": f"IPv{ip_obj.version}",
            "is_private": ip_obj.is_private,
            "is_global": ip_obj.is_global,
            "is_loopback": ip_obj.is_loopback,
            "is_link_local": ip_obj.is_link_local,
            "is_multicast": ip_obj.is_multicast,
            "is_reserved": ip_obj.is_reserved,
            "is_unspecified": ip_obj.is_unspecified,
            "ip_class": get_ip_class(ip_obj) if ip_obj.version == 4 else "N/A (IPv6)",
            # Set a human-readable main category
            "category": "Private" if ip_obj.is_private else ("Public" if ip_obj.is_global else "Special Usage")
        }
        return analysis
        
    except ValueError as e:
        # If ValueError is raised, the input is not a valid IPv4/IPv6 address.
        return {
            "is_valid": False,
            "error": f"Invalid IP format. {str(e)}"
        }
